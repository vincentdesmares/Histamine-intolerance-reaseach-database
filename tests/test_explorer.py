"""Contrôles de l’index public, sans dépendance au moteur de rendu MkDocs."""

import tempfile
import unittest
from pathlib import Path

from scripts.explorer import article, build_index, publication_url


class ExplorerTests(unittest.TestCase):
    def test_extract_and_search(self):
        markdown = """# 04 — **Les études**

Synthèse clinique, partie 4 sur 8. [Retour au sommaire](../README.md)

> Avertissement de test.

Une [étude publiée](https://doi.org/10.0000/foo(99)42) sur *AOC1*.

<!-- commentaire privé -->
## Complément

| Mesure | Population |
| --- | --- |
| Activité | Témoins |

```bash
commande
```

Précédent : [Diagnostic](03-diagnostic.md)
"""
        page = article("synthese-clinique/04.md", "synthese-clinique/04/", markdown)
        self.assertEqual(page["group"], "Synthèse clinique")
        self.assertEqual(page["title"], "Les études")
        self.assertEqual(page["excerpt"], "Une étude publiée sur AOC1.")
        self.assertIn("Témoins", page["text"])
        self.assertIn("Complément", page["text"])
        for omitted in ("doi.org", "Avertissement", "Diagnostic", "commande", "privé", "sommaire"):
            self.assertNotIn(omitted, page["text"])

    def test_source_links(self):
        self.assertEqual(publication_url("PMID:1"), "https://pubmed.ncbi.nlm.nih.gov/1/")
        self.assertEqual(publication_url("PMC2"), "https://pmc.ncbi.nlm.nih.gov/articles/PMC2/")
        self.assertEqual(publication_url("DOI:10.0000/foo(99)42"), "https://doi.org/10.0000/foo(99)42")
        with self.assertRaises(ValueError):
            publication_url("inconnu")

    def test_index_joins_claims_sources_and_public_pages(self):
        files = {
            "README.md": "# Accueil\n\nBienvenue",
            "revue/README.md": "# Revue\n\nUne lecture.",
            "revue/prive.md": "# Document non publié",
            "data/etudes.csv": "id,identifiant,fiches_liees\n"
                               "article,PMID:1,README.md; revue/README.md\n",
            "data/essais-cliniques.csv": "nct_ou_registre,fiches_liees,url\n"
                                         "NCT00000001,README.md,https://example.org/1\n",
            "revue/registre.tsv": "id\tfichier:ligne\nA-1\tREADME.md:2\nA-2\tREADME.md:4\n",
            "revue/etudes.tsv": "id\tsource\nE-1\thttps://example.org/2\n",
            "revue/conclusions.tsv": "id\taffirmations\tetudes\tcertitude\nC-1\tA-1 A-2\tE-1\tfaible\n",
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, data in files.items():
                target = root / name
                target.parent.mkdir(exist_ok=True)
                target.write_text(data, encoding="utf-8")
            routes = {"README.md": "guide/", "revue/README.md": "revue/"}
            index = build_index(root, routes)
            self.assertEqual({p["id"]: p["url"] for p in index["articles"]}, routes)
            self.assertEqual(index["studies"][0]["fiches_liees"], list(routes))
            self.assertEqual(index["trials"][0]["id"], "NCT00000001")
            finding, = index["findings"]
            self.assertEqual(finding["fiches_liees"], ["README.md"])
            self.assertEqual(finding["certitude"], "faible")
            self.assertEqual(finding["sources"], [{"id": "E-1", "source": "https://example.org/2"}])
            with self.assertRaisesRegex(ValueError, "revue/README.md"):
                build_index(root, {"README.md": "guide/"})
