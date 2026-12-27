"""Compilation des parcours à partir de données temporaires, sans réseau ni MkDocs."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

from scripts.parcours import build_tools, foods


class ParcoursTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.data = self.root / "data"
        self.data.mkdir()
        (self.root / "fiche.md").write_text("# Fiche", encoding="utf-8")
        self.routes = {"fiche.md": "fiche/"}
        self.paths = dict(
            noeuds=[dict(id=f"n-{i}", nom="Nœud", role="Rôle", limite="Limite",
                         hypothese="a", fiches=["fiche.md"]) for i in range(9)],
            liens=[dict(de="n-0", vers="n-1", type="source", legende="Source")],
            hypotheses=[dict(id="a", nom="Cause", soutien="Étude", limite="Limite",
                             manque="Comparaison", fiches=["fiche.md"]),
                        dict(id="c", nom="Autre piste", soutien="Étude", limite="Limite",
                             manque="Comparaison", fiches=["fiche.md"])],
            symptomes=[dict(id="b", nom="Symptôme", repere="Repère", noter="À noter",
                            hypotheses=["a"], fiches=["fiche.md"])],
        )
        bases = ["pubmed", "europe_pmc", "clinicaltrials"]
        self.watch = dict(date="2026-01-01", requetes=dict.fromkeys(bases, "histamine"),
                          totaux=dict.fromkeys(bases, 0), distincts=0, connus=0, candidats=[])
        self.food = dict(id="a", aliment="Produit", categorie="Fruits", n="20", unite="mg/kg",
                         statut="mesure", minimum="ND", moyenne="1.50", maximum="2.95",
                         conservation="Inconnue", preparation="Cru", limites="Peu de données",
                         provenance="Étude", source="https://example.org/article#table")
        self.csv = self.data / "aliments.csv"
        self.write_foods(self.food)
        (self.root / "revue").mkdir()
        self.journal = self.root / "revue/tri-veille.tsv"
        self.journal.write_text("id\tdate\tdecision\tlecture\tmotif\n", encoding="utf-8")
        self.diet = dict(id="sighi", nom="SIGHI", nature="Guide", principe="Tolérance",
                         repere="Liste", limite="Portée", fiches=["fiche.md"],
                         exemples=[dict(aliment="a", page=2, lecture="Commentaire")])
        self.regimes = self.data / "regimes.json"
        self.regimes.write_text(json.dumps([self.diet]), encoding="utf-8")
        self.guide = dict(id="ascia", nom="ASCIA", pays=["Australie", "Nouvelle-Zélande"],
                          annee=2024, type="Fiche", sujet="Amines", sighi="Non citée",
                          apport="Éviction temporaire", limite="Portée", repere="Q. 6",
                          url="https://example.org/faq(2024).pdf#page=3")
        self.guides = [self.guide]
        review = "revue/referentiels-internationaux.md"
        self.routes[review] = "revue/referentiels-internationaux/"
        self.review = self.root / review
        self.review.write_text(f"[Fiche]({self.guide['url']})", encoding="utf-8")

    def write_foods(self, *items):
        with self.csv.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=self.food.keys())
            writer.writeheader()
            writer.writerows(items)

    def build(self, standalone=False):
        for name, value in [("parcours", self.paths), ("veille", self.watch),
                            ("referentiels", self.guides)]:
            (self.data / f"{name}.json").write_text(json.dumps(value), encoding="utf-8")
        return build_tools(self.root, None if standalone else self.routes)

    def test_public_data_preserves_order_and_hides_unusable_values(self):
        self.write_foods(self.food, dict(self.food, id="b", minimum="1.10"),
                         dict(self.food, id="c", statut="non_detecte", minimum="", moyenne="ND", maximum=""),
                         dict(self.food, id="d", statut="incoherent", maximum="100"))
        result = self.build()
        self.assertEqual(result["parcours"], self.paths)
        self.assertEqual(result["veille"], self.watch)
        first, second, *hidden = result["aliments"]
        self.assertEqual(first, dict(self.food, n=20, minimum=None, moyenne=1.5, maximum=2.95))
        self.assertEqual(second["minimum"], 1.1)
        self.assertEqual([x["statut"] for x in hidden], ["non_detecte", "incoherent"])
        for item in hidden:
            for field in ("minimum", "moyenne", "maximum"):
                self.assertIsNone(item[field])
        self.assertEqual(result, self.build(standalone=True))

    def test_invalid_foods(self):
        for change in [dict(n="0"), dict(n="1.2"), dict(unite="g"), dict(minimum="2"),
                       dict(maximum="1.2"), dict(maximum="35"), dict(moyenne="NaN"),
                       dict(moyenne="-1"), dict(maximum="inf"), dict(statut="autre"),
                       dict(statut="non_detecte"), dict(source="javascript:void(0)"),
                       dict(source="https:///fiche"), dict(limites=" "), dict(id="A B")]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.write_foods(dict(self.food, **change))
                foods(self.csv)
        self.write_foods(self.food, self.food)
        with self.assertRaises(ValueError):
            foods(self.csv)

    def test_references_and_required_fields(self):
        for group, change in [
            ("noeuds", dict(id="n-1")), ("noeuds", dict(hypothese="inconnue")),
            ("hypotheses", dict(manque=None)), ("hypotheses", dict(fiches=[])),
            ("symptomes", dict(hypotheses=["a", "a"])), ("symptomes", dict(hypotheses=["b"])),
            ("symptomes", dict(id="B")), ("liens", dict(vers="inconnu")),
            ("liens", dict(de="n-1")), ("liens", dict(type="autre")), ("liens", dict(legende="")),
        ]:
            with self.subTest(group=group, change=change):
                original = self.paths[group][0]
                self.paths[group][0] = dict(original, **change)
                with self.assertRaises(ValueError):
                    self.build()
                self.paths[group][0] = original
        self.paths["noeuds"].pop()
        with self.assertRaises(ValueError):
            self.build()

    def test_missing_and_unpublished_files(self):
        self.routes.clear()
        with self.assertRaisesRegex(ValueError, "fiche.md"):
            self.build()
        self.assertTrue(self.build(standalone=True))
        for name in ["absente.md", "data/veille.json", "data/../fiche.md", str(self.root / "fiche.md")]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.paths["noeuds"][0]["fiches"] = [name]
                self.build(standalone=True)

    def test_two_choices_required(self):
        self.paths["hypotheses"].pop()
        with self.assertRaisesRegex(ValueError, "comparateur"):
            self.build()

    def test_diet_cross_references(self):
        self.assertEqual(self.build()["regimes"], [self.diet])
        for extra in [dict(exemples=[dict(aliment="b", page=1, lecture="Inconnu")]),
                      dict(fiches=["absente.md"]),
                      dict(documents=[dict(nom="Source", version="1", url="javascript:invalid")])]:
            self.regimes.write_text(json.dumps([{**self.diet, **extra}]), encoding="utf-8")
            with self.assertRaises(ValueError):
                self.build()

    def test_guidelines_require_published_citations(self):
        self.assertEqual(self.build()["referentiels"], self.guides)
        del self.routes["revue/referentiels-internationaux.md"]
        with self.assertRaisesRegex(ValueError, "non publiée"):
            self.build()
        self.assertEqual(self.build(standalone=True)["referentiels"], self.guides)
        url = self.guide["url"]
        for text in [url, f"[Autre page]({url.replace('page=3', 'page=2')})"]:
            self.review.write_text(text, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "non citée"):
                self.build(standalone=True)

    def test_invalid_guidelines(self):
        for change in [dict(pays=[]), dict(pays="Chine"), dict(pays=["  "]),
                       dict(pays=["Chine", "Chine"]), dict(pays=[None]),
                       dict(annee="2024"), dict(annee=2024.0), dict(annee=999), dict(annee=10000),
                       dict(sighi="Validée"), dict(repere=" "), dict(limite=None)]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.guides = [dict(self.guide, **change)]
                self.build()
        self.guides = [self.guide, dict(self.guide, id="doublon")]
        with self.assertRaisesRegex(ValueError, "URL répétée"):
            self.build()
        for url in ["http://example.org", "https:///fiche", "https://nom:secret@example.org",
                    "https://example.org:abc/guide", "https://example.org:99999/guide"]:
            self.guides = [dict(self.guide, url=url)]
            self.review.write_text(f"[Lien]({url})", encoding="utf-8")
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, "URL source invalide"):
                self.build()

    def test_screening_is_independent_of_collection(self):
        header = self.journal.read_text()
        line = "PMID:1\t2026-12-25\tcontexte\ttitre\tPopulation différente\n"
        self.journal.write_text(header + line)
        self.watch.update(distincts=2, candidats=[dict(id=f"PMID:{i}", titre="Article",
                          url=f"https://pubmed.ncbi.nlm.nih.gov/{i}/", annee="2026",
                          origines=["PubMed"]) for i in [1, 2]])
        self.watch["totaux"]["pubmed"] = 2
        a, b = self.build()["veille"]["candidats"]
        self.assertEqual(a["tri"]["decision"], "contexte")
        self.assertIsNone(b["tri"])
        for bad in [line + line, line.replace("contexte", "registre"), line.replace("contexte", "oui")]:
            self.journal.write_text(header + bad)
            with self.assertRaises(ValueError):
                self.build()

    def test_invalid_snapshot(self):
        self.watch["connus"] = 1
        with self.assertRaisesRegex(ValueError, "veille"):
            self.build()
