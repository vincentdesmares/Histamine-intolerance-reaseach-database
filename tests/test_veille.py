"""Contrôles de la veille mensuelle, sans accès réseau."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import veille


def europe(total, *ids, cursor=None):
    rows = [{"source": "MED", "id": str(i), "title": f"Étude {i}"} for i in ids]
    return {"hitCount": total, "resultList": {"result": rows}, "nextCursorMark": cursor}


def trials(total, *ids, token=None):
    rows = [{"protocolSection": {
        "identificationModule": {"nctId": f"NCT{i:08d}", "briefTitle": "Essai en cours"},
        "statusModule": {"studyFirstPostDateStruct": {"date": "2023-01-02"}},
    }} for i in ids]
    return {"totalCount": total, "studies": rows, "nextPageToken": token}


class VeilleTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        root = folder / "base"
        (root / "data").mkdir(parents=True)
        (root / "revue").mkdir()
        queries = {k: "question" for k in veille.api.BASES}
        (root / "revue/requetes-veille.json").write_text(json.dumps(queries), encoding="utf-8")
        (root / "data/pubmed.csv").write_text("pmid,pmcid,doi\n1,PMC11,10.1234/AB\n", encoding="utf-8")
        (root / "data/essais-cliniques.csv").write_text("nct_ou_registre\nNCT00000001\n", encoding="utf-8")
        (root / "data/sources_extraites.csv").write_text(
            "identifiant\nDOI:10.1234/PrePrint.1\nPMID:1\n", encoding="utf-8")
        self.saved = root / "data/veille.json"
        previous = dict(date="2025-01-01", requetes=queries,
                        totaux=dict(pubmed=0, europe_pmc=1, clinicaltrials=0),
                        distincts=1, connus=0, candidats=[veille.notice("europe_pmc", "PMID:2", "Ancien")])
        self.saved.write_text(json.dumps(previous), encoding="utf-8")
        self.out, self.report = folder / "releve.json", folder / "bilan.md"
        self.args = ["--collecte", str(self.out), "--rapport", str(self.report)]
        for attr, mocked in [(veille, "ROOT"), (veille.api, "request"), (veille.pubmed, "fetch")]:
            stub = patch.object(attr, mocked, root) if mocked == "ROOT" else patch.object(attr, mocked)
            setattr(self, mocked, stub.start())
            self.addCleanup(stub.stop)

    def cli(self, args):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return veille.main(args)

    def test_check_archive_offline(self):
        self.assertEqual(self.cli([]), 0)
        data = json.loads(self.saved.read_text(encoding="utf-8"))
        data["candidats"][0]["url"] = "https://example.org/"
        self.saved.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(self.cli([]), 1)
        self.request.assert_not_called()
        self.fetch.assert_not_called()

    def test_never_overwrite_versioned_snapshot(self):
        with self.assertRaises(SystemExit):
            self.cli(["--collecte", str(self.saved)])
        self.request.assert_not_called()

    def test_collect_compare_and_preserve_sources(self):
        before = self.saved.read_bytes()
        self.request.side_effect = [
            {"esearchresult": {"retstart": "0", "retmax": "2", "count": "2", "idlist": ["1", "2"]}},
            europe(2, 2, cursor="page2"), europe(2, 3),
            trials(2, 1, token="suite"), trials(2, 2)
        ]
        xml = "".join(
            f"<PubmedArticle><MedlineCitation><PMID>{i}</PMID><Article>"
            f"<ArticleTitle>Étude {i}</ArticleTitle></Article></MedlineCitation></PubmedArticle>"
            for i in (1, 2)
        )
        self.fetch.return_value = [veille.ET.fromstring(f"<PubmedArticleSet>{xml}</PubmedArticleSet>")]
        self.assertEqual(self.cli(self.args), 0)
        self.assertEqual(self.request.call_args_list[2].args[1]["cursorMark"], "page2")
        self.assertEqual(self.request.call_args_list[4].args[1]["pageToken"], "suite")
        data = json.loads(self.out.read_text(encoding="utf-8"))
        self.assertEqual((data["distincts"], data["connus"]), (5, 2))
        by_id = {r["id"]: r for r in data["candidats"]}
        self.assertEqual(set(by_id), {"PMID:2", "PMID:3", "NCT00000002"})
        self.assertEqual(by_id["PMID:2"]["origines"], ["PubMed", "Europe PMC"])
        self.assertEqual(by_id["NCT00000002"]["annee"], "2023")
        report = self.report.read_text(encoding="utf-8")
        self.assertIn("PMID:3", report)
        self.assertNotIn("PMID:2", report)
        self.assertIn("NCT00000002", report)
        self.assertEqual(self.saved.read_bytes(), before)

    def test_shared_ids_and_normalized_doi(self):
        result = veille.deduplicate([
            veille.notice("pubmed", "PMID:1", "Titre", pmcid="PMC11", doi="10.1234/abc"),
            veille.notice("europe_pmc", "PMC11", "Titre"),
            veille.notice("europe_pmc", "PPR10", "Titre", doi="https://doi.org/10.1234/ABC"),
        ])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["id"], "PMID:1")
        self.assertEqual(result[0]["origines"], ["PubMed", "Europe PMC"])
        self.assertTrue({"PMC11", "10.1234/ab"} <= veille.known(self.ROOT))

    def test_preprint_already_cited_outside_pubmed(self):
        cited = veille.notice("europe_pmc", "PPR10", "Essai", doi="10.1234/preprint.1")
        different = veille.notice("europe_pmc", "PPR11", "Essai", doi="10.1234/preprint.2")
        keys = veille.known(self.ROOT)
        self.assertTrue(veille.aliases(cited) & keys)
        self.assertFalse(veille.aliases(different) & keys)

    def test_failed_or_incomplete_run_does_not_create_outputs(self):
        for responses in [
            [TimeoutError()], [europe(2, 1)], [europe(2, 1, cursor="x"), europe(2, 1)],
            [europe(3, 1, cursor="x"), europe(3, 2, cursor="x")],
            [europe(1, 1), trials(2, 1, token="x"), trials(1, 2)],
            [europe(1, 1), trials(1, 1, token="x")],
        ]:
            with self.subTest(responses=responses), patch.object(veille.api, "collect", return_value=set()):
                self.request.side_effect = responses
                self.assertEqual(self.cli(self.args), 1)
                self.assertFalse(self.out.exists())
                self.assertFalse(self.report.exists())

    def test_preprints_remain_separate_from_published_article(self):
        article = veille.notice("pubmed", "PMID:1", "Essai", doi="10.1234/001")
        preprint = veille.notice("europe_pmc", "PPR7", "&lt;i&gt;Essai&lt;/i&gt;", doi="10.1234/002")
        self.assertEqual(preprint["titre"], "Essai")
        self.assertEqual(len(veille.deduplicate([article, preprint])), 2)
        with self.assertRaises(ValueError):
            veille.notice("clinicaltrials", "PMID:1", "Essai")

    def test_missing_pubmed_records(self):
        self.fetch.return_value = []
        with patch.object(veille.api, "collect", return_value={"1"}):
            self.assertEqual(self.cli(self.args), 1)
        self.assertFalse(self.out.exists())

    def test_valid_empty_results(self):
        self.request.side_effect = [
            {"esearchresult": {"retstart": "0", "retmax": "0", "count": "0", "idlist": []}},
            europe(0), trials(0),
        ]
        self.assertEqual(self.cli(self.args), 0)
        self.assertEqual(json.loads(self.out.read_text(encoding="utf-8"))["candidats"], [])
        self.assertIn("0 références", self.report.read_text(encoding="utf-8"))
