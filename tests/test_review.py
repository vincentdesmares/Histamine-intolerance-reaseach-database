"""Contrôles de la chaîne de revue, sur un corpus temporaire sans réseau."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILLS = Path(__file__).resolve().parents[1] / ".claude" / "skills"
REGISTRE = SKILLS / "verification-en-aveugle/scripts/registre.py"
PREUVES = SKILLS / "niveau-de-preuve/scripts/preuves.py"


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write("README.md", "[NCT01234567](https://doi.org/10.0000/foo(99)42)\n")
        self.registry = self.root / "revue/registre.tsv"
        self.assertEqual(self.run_cli(REGISTRE, "--ecrire", self.registry).returncode, 0)
        self.claim = self.registry.read_text(encoding="utf-8").splitlines()[1].split("\t")[0]
        self.study = "id\tdispositif\tgrille\tportee_lue\nE-1\tcohorte\tJBI\trésumé\n"
        self.conclusion = f"id\taffirmations\tetudes\nC-1\t{self.claim}\tE-1\n"
        self.write("revue/etudes.tsv", self.study)
        self.write("revue/conclusions.tsv", self.conclusion)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def run_cli(self, command, *args):
        return subprocess.run(
            [sys.executable, "-I", command, *args], cwd=self.root,
            capture_output=True, text=True, encoding="utf-8",
        )

    def test_only_editorial_sources_and_balanced_doi(self):
        for other in ("site", "templates", ".venv", "revue", "annexes", "synthese-clinique/.local"):
            self.write(f"{other}/index.md", "[site](https://example.org/)\n")
        self.write("methode-de-recherche.md", "[méthode](https://example.org/)\n")
        self.write("dossier-de-recherche/01.md", "[dossier](https://example.org/)\n")
        self.write("synthese-clinique/01.md", "<!-- BEGIN:AUTO_TABLE:etudes -->\n"
                   "[auto](https://example.org/)\n<!-- END:AUTO_TABLE:etudes -->\n"
                   "[synthèse](https://example.org/)\n")
        rows = json.loads(self.run_cli(REGISTRE, "--json").stdout)
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0]["sources"][0]["url"], "https://doi.org/10.0000/foo(99)42")
        self.assertEqual(rows[0]["chiffres"], [])
        self.assertEqual(rows[-1]["ligne"], 4)

    def test_check_reports_missing_or_stale_without_writing(self):
        before = self.registry.read_bytes()
        self.assertEqual(self.run_cli(REGISTRE, "--check", self.registry).returncode, 0)
        self.write("README.md", "Autre [phrase](https://example.org/)\n")
        self.assertEqual(self.run_cli(REGISTRE, "--check", self.registry).returncode, 1)
        self.assertEqual(self.registry.read_bytes(), before)
        self.registry.unlink()
        self.assertEqual(self.run_cli(REGISTRE, "--check", self.registry).returncode, 1)
        self.assertFalse(self.registry.exists())
        self.assertIn("registre.tsv absent", self.run_cli(PREUVES).stderr)

    def test_coverage_separates_historical_and_discordant_reviews(self):
        self.write("revue/verifications.tsv", "id\tdate\tverdict\n"
                   f"{self.claim}\t2026-01-05\tnon soutenu\n"
                   f"{self.claim}\t2026-01-04\tconcordant\n"
                   "A-retiree\t2026-01-04\tconcordant\n")
        result = self.run_cli(REGISTRE, "--couverture", "revue/verifications.tsv")
        self.assertEqual(result.returncode, 0)
        self.assertIn("examinées 1/1 | concordantes 0 | autres verdicts 1", result.stderr)
        self.assertIn("hors registre actuel : 1", result.stderr)

    def test_missing_references(self):
        self.assertEqual(self.run_cli(PREUVES).returncode, 0)
        for old, new, diagnostic in (
            (self.claim, "A-inconnue", "A-inconnue absente"),
            (self.claim, ", ", "sans aucune affirmation"),
            ("E-1", "", "sans aucune étude"),
            ("E-1", "E-2", "E-2, absente"),
        ):
            with self.subTest(diagnostic=diagnostic):
                self.write("revue/conclusions.tsv", self.conclusion.replace(old, new))
                result = self.run_cli(PREUVES)
                self.assertEqual(result.returncode, 1)
                self.assertIn(diagnostic, result.stderr)

    def test_duplicate_ids_and_shifted_fields(self):
        for name, table in (("etudes", self.study), ("conclusions", self.conclusion)):
            path = f"revue/{name}.tsv"
            with self.subTest(table=name):
                self.write(path, table + table.splitlines()[1] + "\n")
                self.assertIn("identifiant en double", self.run_cli(PREUVES).stderr)
                self.write(path, table)
        self.write("revue/etudes.tsv", self.study.replace("JBI\t", ""))
        self.assertIn("colonnes incorrect", self.run_cli(PREUVES).stderr)


if __name__ == "__main__":
    unittest.main()
