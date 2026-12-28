"""Contrôle du tri des référentiels avec des réponses simulées."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import recherche_referentiels as ref


class ReferentielsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        review = self.root / "revue"
        review.mkdir()
        self.manifest = review / "requetes-referentiels.json"
        self.tri = review / "tri-referentiels.tsv"
        self.queries = {
            "PM": dict(base="pubmed", requete="a", n=1),
            "EP": dict(base="europe_pmc", requete="b", n=3, aliases=["PMC2"]),
            "CT": dict(base="clinicaltrials", requete="c", n=1),
            "OA0": dict(base="openalex", requete="d", n=2),
            "OA1": dict(base="openalex", requete="e", n=0),
        }
        self.rows = (
            "id\tpmcid\tdoi\topenalex\torigines\tportee\tdecision\tmotif\ttitre\n"
            "PMID:1\tPMC2\t10.1234/abc\tW3\tPM,EP,OA0\ttexte\tliste\tvu\tarticle\n"
            "PPR4\t\t10.1234/def\t\tEP\ttitre\tincertain\tà lire\tprépublication\n"
            "NCT12345678\t\t\t\tCT\tregistre\tsite\tvu\tessai\n"
            "W5\t\t\tW5\tOA0\ttexte\tliste\tvu\tlivre\n"
        )
        self.save()
        (self.root / "data").mkdir()
        (self.root / "data/referentiels.json").write_text(
            json.dumps([{"url": "https://example.org/doc"}]), encoding="utf-8")
        self.journal = review / "journal-international.tsv"
        self.header = "zone\tbase\tlangue\trequete\turl\tstatut\tbilan\n"
        self.entry = "Asie\tIndex\tja\tétude\thttps://example.org/doc\tretenu\ttexte\n"
        self.journal.write_text(self.header + self.entry, encoding="utf-8")

    def test_journal_et_repertoire(self):
        for old, new in [("retenu", "incorrect"), ("texte", ""), ("https:", "http:"),
                         ("/doc", "/inconnu"), (self.entry, self.entry * 2)]:
            with self.subTest(new=new), self.assertRaises(ValueError):
                self.journal.write_text(self.header + self.entry.replace(old, new), encoding="utf-8")
                ref.journal(self.root)

    def save(self):
        self.manifest.write_text(json.dumps(dict(date="2026-01-02", requetes=self.queries)), encoding="utf-8")
        self.tri.write_text(self.rows, encoding="utf-8")

    def test_archive_hors_ligne(self):
        with patch.object(ref, "ROOT", self.root), patch.object(ref, "collect") as collect, redirect_stdout(io.StringIO()):
            self.assertEqual(ref.main([]), 0)
            collect.assert_not_called()
            _, ids = ref.archive(self.root)
        self.assertEqual(ids["EP"], {"PMID:1", "PMC2", "PPR4"})
        self.assertEqual(ids["OA0"], {"W3", "W5"})
        self.assertEqual(ids["OA1"], set())

    def test_origines_identifiants_et_doublons(self):
        for old, new in [
            ("liste", "autre"), ("registre", "extrait inconnu"),
            ("PM,EP", "PM,EP,PM"), ("PM,EP", "PM,ZZ"), ("PMID:1", "PPR1"),
            ("NCT12345678", "PMID:9"), ("10.1234/def", "10.1234/ABC"),
            ("W5\tOA0", "W3\tOA0"), ("W5", "W3"), ("PPR4\t\t", "PMC2\tPMC2\t"),
        ]:
            with self.subTest(new=new), self.assertRaises(ValueError):
                self.tri.write_text(self.rows.replace(old, new), encoding="utf-8")
                ref.archive(self.root)

    def test_alias_et_effectifs_par_requete(self):
        self.queries["EP"]["aliases"] = ["PMC7"]
        self.save()
        with self.assertRaisesRegex(ValueError, "PMCID"):
            ref.archive(self.root)
        self.queries["EP"]["aliases"] = ["PMC2"]
        self.queries["OA1"]["n"] = 1
        self.save()
        with self.assertRaisesRegex(ValueError, "OA1"):
            ref.archive(self.root)

    def test_ecarts_a_effectif_constant(self):
        output = io.StringIO()
        with patch.object(ref, "ROOT", self.root), redirect_stdout(output), patch.object(
            ref, "collect", side_effect=[{"PMID:8"}, {"PMID:1", "PMC2", "PPR4"},
                                         {"NCT12345678"}, {"W3", "W5"}, set()]
        ):
            self.assertEqual(ref.main(["--compare"]), 0)
        self.assertIn("ajoutés PMID:8 — sortis PMID:1", output.getvalue())
        self.assertEqual(self.tri.read_text(encoding="utf-8"), self.rows)

    def test_quota_epuise(self):
        quota = ref.HTTPError("https://api.openalex.org", 429, "Too Many Requests", {}, None)
        with patch.object(ref, "ROOT", self.root), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            with patch.object(ref, "collect", side_effect=[set(), set(), set(), quota]) as collect:
                self.assertEqual(ref.main(["--compare"]), 1)
                self.assertEqual(collect.call_count, 4)

    def test_pagination_openalex(self):
        def page(number, ids):
            return {"meta": {"count": 201, "page": number},
                    "results": [{"id": f"https://openalex.org/W{i}"} for i in ids]}

        first = page(1, range(1, 201))
        with patch.object(ref.api, "request", side_effect=[first, page(2, [201])]) as request:
            self.assertEqual(len(ref.collect("openalex", "SIGHI")), 201)
            self.assertEqual(request.call_args.args[1]["page"], 2)
        for last in [page(2, [1]), page(2, []), page(1, [201])]:
            with patch.object(ref.api, "request", side_effect=[first, last]), self.assertRaises(ValueError):
                ref.collect("openalex", "SIGHI")
