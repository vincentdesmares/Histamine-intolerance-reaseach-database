"""Tests hors ligne de la veille ClinicalTrials.gov."""

import csv
import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import check_trials


NCT = "NCT01234567"


def study(identifier=NCT):
    return {
        "protocolSection": {
            "identificationModule": {"nctId": identifier},
            "statusModule": {
                "overallStatus": "COMPLETED",
                "primaryCompletionDateStruct": {"date": "2023-10", "type": "ACTUAL"},
                "completionDateStruct": {"date": "2024-01-02", "type": "ACTUAL"},
            },
            "designModule": {"enrollmentInfo": {"count": 28, "type": "ACTUAL"}},
        },
        "hasResults": False,
    }


class TrialTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.csv = Path(tmp.name) / "trials.csv"
        self.report = Path(tmp.name) / "diff.md"
        self.header = (
            "nct_ou_registre,titre_court,statut,effectif,type_effectif,date_fin,"
            "type_fin,resultats_registre,publication,derniere_verification\n"
        )
        self.row = (
            "Essai,RECRUITING,30,ESTIMATED,2024-01,ESTIMATED,Oui,"
            "https://example.org/article,2023-01-01\n"
        )
        self.write_rows(NCT, "ISRCTN00000001")

    def write_rows(self, *ids):
        self.csv.write_text(self.header + "".join(f"{i},{self.row}" for i in ids), encoding="utf-8")

    def run_watch(self, results, *args):
        argv = ["--csv", str(self.csv), "--markdown-diff", str(self.report), *args]
        with patch.object(check_trials, "fetch_nct", side_effect=results) as fetch, \
                patch("time.sleep"), redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            code = check_trials.main(argv)
        return code, fetch

    def test_update_uses_study_completion_and_preserves_article_and_isrctn(self):
        code, fetch = self.run_watch([study()], "--update")
        self.assertEqual(code, 0)
        fetch.assert_called_once_with(NCT)
        with self.csv.open(encoding="utf-8", newline="") as f:
            updated, manual = list(csv.DictReader(f))
        self.assertEqual(updated["date_fin"], "2024-01-02")
        self.assertEqual(updated["type_fin"], "ACTUAL")
        self.assertEqual(updated["statut"], "COMPLETED")
        self.assertEqual(updated["effectif"], "28")
        self.assertEqual(updated["type_effectif"], "ACTUAL")
        self.assertEqual(updated["publication"], "https://example.org/article")
        self.assertEqual(updated["resultats_registre"], "Non")
        self.assertNotEqual(updated["derniere_verification"], "2023-01-01")
        self.assertEqual(manual["derniere_verification"], "2023-01-01")
        self.assertIn("ISRCTN00000001," + self.row, self.csv.read_text(encoding="utf-8"))

    def test_read_only_and_result_posting_independent_of_existing_paper(self):
        before = self.csv.read_bytes()
        code, _ = self.run_watch([study()])
        self.assertEqual(code, 0)
        self.assertEqual(before, self.csv.read_bytes())
        self.assertIn("`Oui` → `Non`", self.report.read_text(encoding="utf-8"))
        self.run_watch([study()], "--update")
        self.run_watch([study()])
        self.assertEqual(self.report.read_bytes(), b"")
        self.run_watch([dict(study(), hasResults=True)])
        self.assertIn("`Non` → `Oui`", self.report.read_text(encoding="utf-8"))

    def test_incomplete_check_never_writes_partial_update(self):
        self.write_rows(NCT, "NCT76543210")
        before = self.csv.read_bytes()
        code, _ = self.run_watch([study(), TimeoutError("timeout")], "--update")
        self.assertNotEqual(code, 0)
        self.assertEqual(self.csv.read_bytes(), before)
        self.assertIn("incomplète", self.report.read_text(encoding="utf-8"))

    def test_missing_fields_or_wrong_study_do_not_mutate_csv(self):
        missing_date = study()
        del missing_date["protocolSection"]["statusModule"]["completionDateStruct"]
        missing_results = study()
        del missing_results["hasResults"]
        before = self.csv.read_bytes()
        for response in (missing_date, missing_results, study("NCT76543210"),
                         dict(study(), hasResults="false"), {}, None, OSError()):
            with self.subTest(response=response):
                code, _ = self.run_watch([response], "--update")
                self.assertNotEqual(code, 0)
                self.assertEqual(self.csv.read_bytes(), before)

    def test_unrecognized_status_does_not_mutate_csv(self):
        response = study()
        response["protocolSection"]["statusModule"]["overallStatus"] = "INVALID"
        before = self.csv.read_bytes()
        code, _ = self.run_watch([response], "--update")
        self.assertNotEqual(code, 0)
        self.assertEqual(self.csv.read_bytes(), before)

    def test_unrecognized_identifier_does_not_trigger_a_request(self):
        self.write_rows("NCT123")
        code, fetch = self.run_watch([study()], "--update")
        self.assertNotEqual(code, 0)
        fetch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
