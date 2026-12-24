"""Extraction hors ligne des URL et des notices PubMed."""

import csv
import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from scripts import extract_sources


class SourceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cache = self.write(
            "data/pubmed.csv",
            "pmid,pmcid,doi,annee,revue,titre,auteurs,type_publication\n"
            '42,PMC123,10.1234/abc(2)_X,2024,Santé & Recherche,'
            '"50% de {A} | B < 2","Durand, A and {R&D and Health}",Journal Article\n',
        )
        self.inventory = self.root / "data/sources_extraites.csv"
        self.bib = self.root / "data/references.bib"
        self.index = self.root / "annexes/index-sources.md"

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def extract(self, *args, expected=0):
        log = io.StringIO()
        with redirect_stdout(log), redirect_stderr(log):
            result = extract_sources.main(["--root", str(self.root), *args])
        self.assertEqual(result, expected, log.getvalue())
        return log.getvalue()

    def test_one_article_for_distinct_pubmed_pmc_and_doi_links(self):
        self.write("README.md", "[Un commentaire de 1999](https://pubmed.ncbi.nlm.nih.gov/42/)")
        self.write("methode-de-recherche.md", "[DOI](https://doi.org/10.1234/ABC(2)_x)")
        self.write("synthese-clinique/01-test.md", "[PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC123/)")
        self.write("dossier-de-recherche/01-test.md", "[Ancien](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC123/)")
        self.extract()
        with self.inventory.open(encoding="utf-8", newline="") as f:
            links = list(csv.DictReader(f))
        self.assertEqual(len(links), 4)
        self.assertEqual({r["pmid"] for r in links}, {"42"})
        bib = self.bib.read_text(encoding="utf-8")
        self.assertEqual(bib.count("@article{"), 1)
        self.assertNotIn("@misc{", bib)
        self.assertNotIn("1999", bib)
        for field in (r"author = {Durand, A and {R\&D and Health}}", r"title = {50\% de \{A\} | B \textless{} 2}",
                      r"journal = {Santé \& Recherche}", "year = {2024}", "doi = {10.1234/abc(2)_X}",
                      "pmid = {42}", "pmcid = {PMC123}"):
            self.assertIn(field, bib)
        for r in links:
            self.assertIn(r["fiches_citantes"], bib)
        index = self.index.read_text(encoding="utf-8")
        self.assertIn(r"50% de {A} \| B &lt; 2", index)
        for path in (self.inventory, self.cache, self.bib):
            self.assertIn(f"(../data/{path.name})", index)
        self.extract("--check")

    def test_unmatched_urls_never_supply_article_metadata(self):
        self.write("README.md", "[Résultat de 2001](https://doi.org/10.3333/else.2020)\n"
                                "[Un lien](https://example.org/2025?q=A_B&n=5%20mg)")
        self.extract()
        bib = self.bib.read_text(encoding="utf-8")
        self.assertEqual(bib.count("@misc{"), 2)
        self.assertNotIn("year =", bib)
        self.assertNotIn("title =", bib)
        self.assertIn("doi = {10.3333/else.2020}", bib)
        self.assertIn("url = {https://example.org/2025?q=A_B&n=5%20mg}", bib)

    def test_corpus_excludes_reviews_annexes_and_technical_docs(self):
        self.write("README.md", "[A](https://example.org/) [B](https://example.org/)")
        for name in ("revue/README.md", "annexes/test.md", "OUTILLAGE.md", ".claude/skills/test.md"):
            self.write(name, "[Exclu](https://pubmed.ncbi.nlm.nih.gov/999/)")
        self.extract()
        self.extract("--check")
        with self.inventory.open(encoding="utf-8", newline="") as f:
            row, = csv.DictReader(f)
        self.assertEqual((row["nb_fiches"], row["occurrences"]), ("1", "2"))

    def test_check_reports_all_changes_and_never_rewrites(self):
        self.write("README.md", "[Article](https://pubmed.ncbi.nlm.nih.gov/42/)")
        self.extract()
        self.bib.write_bytes(b"modification")
        self.inventory.unlink()
        self.index.write_bytes(b"ancien index")
        log = self.extract("--check", expected=1)
        for path in (self.bib, self.inventory, self.index):
            self.assertIn(path.name, log)
        self.assertEqual(self.bib.read_bytes(), b"modification")
        self.assertFalse(self.inventory.exists())
        self.assertEqual(self.index.read_bytes(), b"ancien index")

    def test_missing_pmid_fails_even_when_artifacts_are_current(self):
        self.write("README.md", "[Inconnu](https://pubmed.ncbi.nlm.nih.gov/999/?ref=test)")
        self.extract()
        log = self.extract("--check", expected=1)
        self.assertIn("PMID:999", log)
        self.assertIn("make pubmed", log)
        self.assertNotIn("make extract", log)


if __name__ == "__main__":
    unittest.main()
