"""Requêtes simulées et contrôle hors ligne de la sélection DAO."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from scripts import recherche_dao as dao


def pubmed(total, *ids, start=0):
    return {"esearchresult": {"count": str(total), "retstart": str(start),
                              "retmax": str(len(ids)), "idlist": ids}}


def europe(total, *ids, cursor=None):
    return {"hitCount": total, "resultList": {"result": [{"id": i} for i in ids]},
            "nextCursorMark": cursor}


def trials(total, *ids, token=None):
    return {"totalCount": total, "nextPageToken": token, "studies": [
        {"protocolSection": {"identificationModule": {"nctId": i}}} for i in ids
    ]}


class RechercheDAOTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.review = root / "revue"
        self.review.mkdir()
        (root / "data").mkdir()
        (root / "data/etudes.csv").write_text("id,identifiant\na,PMID:1\nb,PMID:2\n", encoding="utf-8")
        self.queries = self.review / "requetes-dao.json"
        self.queries.write_text(json.dumps({base: f"{base} + DAO" for base in dao.BASES}), encoding="utf-8")
        self.selection = self.review / "selection-dao.tsv"
        self.selection.write_text(
            "id\tpubmed\teurope_pmc\tannee\ttitre\tdoi\tdecision\tmotif\tportee\tetude\n"
            "1\t1\t1\t2021\tEssai\t10.1000/a\tdirecte\tEssai témoin\ttexte intégral\ta\n"
            "PPR2\t0\t1\t2024\tSynthèse\t\texclue\tRevue\trésumé\t\n", encoding="utf-8")
        self.trials = self.review / "registres-dao.tsv"
        self.trials.write_text(
            "id\torigine\tdao_orale\tmotif\n"
            "NCT00000001\trequête\t0\tAutre intervention\n"
            "NCT00000002\tdossier\t1\tDAO\n"
            "ISRCTN00000003\tarticle\t1\tDAO\n", encoding="utf-8")
        network = patch.object(dao, "urlopen")
        self.network = network.start()
        self.addCleanup(network.stop)
        for mock in (patch.object(dao, "ROOT", root), patch("time.sleep")):
            mock.start()
            self.addCleanup(mock.stop)

    def run_cli(self, *args, responses=()):
        self.network.side_effect = [
            item if isinstance(item, Exception) else io.BytesIO(json.dumps(item).encode())
            for item in responses
        ]
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = dao.main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_default_offline_counts(self):
        code, out, err = self.run_cli()
        self.assertEqual(code, 0, err)
        self.network.assert_not_called()
        for text in ("PubMed 1", "Europe PMC 2", "ClinicalTrials.gov 1", "2 notices distinctes",
                     "directe 1", "série 0", "provocation 0", "indirecte 0", "exclue 1", "2 hors requête"):
            self.assertIn(text, out)

    def test_bad_archive_prevents_network_access(self):
        for path, old, new in [
            (self.queries, "pubmed + DAO", " "),
            (self.selection, "PPR2", "1"), (self.selection, "PPR2", ""),
            (self.selection, "PPR2\t0", "PPR2\t1"), (self.selection, "1\t1\t1", "1\t0\t0"),
            (self.selection, "Revue", " "), (self.selection, "directe", "incluse"),
            (self.selection, "\t\texclue", "\t10.1000/A\texclue"),
            (self.selection, "\ta\n", "\tb\n"), (self.selection, "\ta\n", "\t\n"),
            (self.selection, "résumé\t\n", "résumé\ta\n"),
            (self.selection, "titre", "autre"), (self.selection, "\trésumé\t", "\trésumé"),
            (self.trials, "NCT00000002", "NCT00000001"), (self.trials, "article", "requête"),
            (self.trials, "NCT00000001", "NCT1"), (self.trials, "Autre intervention", ""),
            (self.trials, "dossier\t1", "dossier\t2"),
        ]:
            with self.subTest(old=old, new=new):
                text = path.read_text(encoding="utf-8")
                path.write_text(text.replace(old, new), encoding="utf-8")
                try:
                    self.assertEqual(self.run_cli("--compare")[0], 1)
                    self.network.assert_not_called()
                finally:
                    path.write_text(text, encoding="utf-8")

    def test_pagination_comparison_read_only(self):
        before = {p: p.read_bytes() for p in self.review.iterdir()}
        code, out, err = self.run_cli("--compare", responses=[
            pubmed(2, "1"), pubmed(2, "2", start=1),
            europe(2, "1", cursor="x+=/"), europe(2, "IND3"),
            trials(2, "NCT00000001", token="t+"), trials(2, "NCT00000004"),
        ])
        self.assertEqual(code, 0, err)
        params = [parse_qs(urlsplit(call.args[0]).query) for call in self.network.call_args_list]
        self.assertEqual(params[0]["term"], ["pubmed + DAO"])
        self.assertEqual(params[1]["retstart"], ["1"])
        self.assertEqual(params[2]["query"], ["europe_pmc + DAO"])
        self.assertEqual(params[3]["cursorMark"], ["x+=/"])
        self.assertEqual(params[4]["query.term"], ["clinicaltrials + DAO"])
        self.assertEqual(params[5]["pageToken"], ["t+"])
        for change in ("ajoutés 2", "ajoutés IND3", "sortis PPR2", "ajoutés NCT00000004"):
            self.assertIn(change, out)
        self.assertNotIn("NCT00000002", out)
        self.assertNotIn("ISRCTN", out)
        self.assertEqual(before, {p: p.read_bytes() for p in self.review.iterdir()})

    def test_partial_or_malformed_results_are_not_reported_as_removals(self):
        for responses in [
            [pubmed(3, "1"), pubmed(2, "2", start=1)],
            [pubmed(2, "1"), pubmed(2, "2", start=0)],
            [pubmed(2, "1", "1")], [pubmed(10001, "1")],
            [pubmed(1, "NCT123")], [pubmed(1)], [TimeoutError()], [{}],
        ]:
            with self.subTest(responses=responses):
                code, out, err = self.run_cli("--compare", responses=[
                    *responses, europe(2, "1", "PPR2"), trials(1, "NCT00000001")
                ])
                self.assertEqual(code, 1)
                self.assertIn("PubMed", err)
                self.assertNotIn("sortis 1", out)
                self.assertIn("ClinicalTrials.gov — résultats en ligne 1", out)

    def test_explicit_zero_is_valid_but_missing_results_are_not(self):
        code, out, err = self.run_cli("--compare", responses=[pubmed(0), europe(0), trials(0)])
        self.assertEqual(code, 0, err)
        self.assertIn("sortis NCT00000001", out)
        code, out, err = self.run_cli("--compare", responses=[
            {"esearchresult": {"count": "0"}}, {"hitCount": 0, "resultList": {"result": {}}},
            {"totalCount": 0, "studies": ""},
        ])
        self.assertEqual(code, 1)
        self.assertEqual(err.count("[ERREUR]"), 3)
        self.assertNotIn("sortis", out)

    def test_pubmed_warnings_are_visible(self):
        response = pubmed(1, "1")
        response["esearchresult"]["errorlist"] = {"phrasesnotfound": ["DAOfood"]}
        code, _, err = self.run_cli("--compare", responses=[response, europe(0), trials(0)])
        self.assertEqual(code, 0, err)
        self.assertIn("DAOfood", err)

    def test_broken_cursors_duplicates_and_missing_pages(self):
        for base, responses in [
            ("europe_pmc", [europe(2, "1")]),
            ("europe_pmc", [europe(3, "1", cursor="x"), europe(3, "2", cursor="x")]),
            ("europe_pmc", [europe(2, "1", cursor="x"), europe(2, "1")]),
            ("clinicaltrials", [trials(2, "NCT00000001")]),
            ("clinicaltrials", [trials(1, "NCT00000001", token="x")]),
        ]:
            with self.subTest(base=base, responses=responses), patch.object(dao, "request", side_effect=responses):
                with self.assertRaises(ValueError):
                    dao.collect(base, "DAO")


if __name__ == "__main__":
    unittest.main()
