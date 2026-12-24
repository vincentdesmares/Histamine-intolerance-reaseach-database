import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

from scripts import pubmed


class MetadataTests(unittest.TestCase):
    def test_extracts_inline_markup_group_author_and_medline_year(self):
        record = ET.fromstring("""
            <PubmedArticle>
              <MedlineCitation>
                <PMID>1</PMID>
                <Article>
                  <Journal><JournalIssue><PubDate><MedlineDate>2020 Dec-2021 Jan</MedlineDate>
                  </PubDate></JournalIssue><Title>Journal</Title></Journal>
                  <ArticleTitle>Analyse de <i>DAO</i> humaine</ArticleTitle>
                  <AuthorList><Author><LastName>Le Bon</LastName><Initials>J</Initials></Author>
                  <Author><CollectiveName>Food and Health</CollectiveName></Author></AuthorList>
                </Article>
              </MedlineCitation>
              <PubmedData><ArticleIdList><ArticleId IdType="doi">10.1234/abc</ArticleId>
              </ArticleIdList></PubmedData>
            </PubmedArticle>
        """)
        row = pubmed.citation(record)
        self.assertEqual(row["annee"], "2020")
        self.assertEqual(row["titre"], "Analyse de DAO humaine")
        self.assertEqual(row["auteurs"], "Le Bon, J and {Food and Health}")
        self.assertEqual(row["doi"], "10.1234/abc")

    @patch.object(pubmed, "fetch", return_value=[])
    def test_incomplete_response_preserves_previous_cache(self, _fetch):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "data").mkdir()
            path = root / "data/pubmed.csv"
            path.write_text("version précédente")
            for identifier in ("PMID:1", "PMC1"):
                (root / "data/sources_extraites.csv").write_text(f"identifiant\n{identifier}\n")
                with self.assertRaisesRegex(ValueError, "incomplète"):
                    pubmed.refresh(root)
                self.assertEqual(path.read_text(), "version précédente")
