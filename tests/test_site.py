"""Contrôles du site public sur une arborescence temporaire."""

import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.check_site import SITE, check_site, compare


class SiteTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.site = self.repo / "docs"
        self.write(".nojekyll", "")
        self.write("index.html", f'''<html lang="fr"><link rel="canonical" href="{SITE}">
            <a href="#etudes">Recherche</a><a href="guide/#r%C3%A9sum%C3%A9">Lire</a>
            <script src="app.js?v=3"></script><link href="theme/style.css" rel="stylesheet">
            <a href="https://pubmed.ncbi.nlm.nih.gov/">PubMed</a></html>''')
        self.write("404.html", f'<html lang="fr"><a href="{SITE}">Retour</a></html>')
        self.write("guide/index.html", '''<html lang="fr"><h1 id="résumé">Résumé</h1>
            <a href="../#favoris">Favoris</a><a href="../data/doc.csv">Données</a></html>''')
        self.write("app.js", "")
        self.write("theme/style.css", "body {background-image: url('../tomate.webp')}")
        self.write("tomate.webp", "illustration")
        self.write("data/doc.csv", "étude")
        (self.repo / "data").mkdir()
        (self.repo / "data/doc.csv").write_text("étude", encoding="utf-8")

    def write(self, name, content):
        path = self.site / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(content, encoding="utf-8")

    def test_links_and_assets(self):
        self.assertEqual(check_site(self.site, self.repo), [])
        self.write("guide/index.html", '<html lang="en"><img src="/hors-projet.png"></html>')
        self.write("theme/style.css", "body {background: url(absente.webp)}")
        self.write("data/doc.csv", "autre")
        (self.site / "app.js").unlink()
        errors = "\n".join(check_site(self.site, self.repo))
        for expected in ("Ancre absente", "Langue HTML", "hors du site", "absente.webp", "doc.csv", "app.js"):
            self.assertIn(expected, errors)

    def test_compare_files_and_required_pages(self):
        other = self.repo / "_site"
        shutil.copytree(self.site, other)
        self.assertEqual(compare(self.site, other), [])
        (self.site / ".nojekyll").unlink()
        (self.site / "404.html").unlink()
        self.write("theme/style.css", "/* autre contenu */")
        self.write("sitemap.xml", "")
        errors = "\n".join(check_site(self.site, self.repo))
        for name in (".nojekyll", "404.html", "sitemap.xml"):
            self.assertIn(name, errors)
        differences = compare(self.site, other)
        self.assertEqual(len(differences), 4)
        self.assertIn("Contenu différent — theme/style.css", differences)
