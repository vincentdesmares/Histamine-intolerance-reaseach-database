#!/usr/bin/env python3
"""Vérifie hors ligne le site GitHub Pages et, en option, sa copie publiée."""

from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://vincentdesmares.github.io/Histamine-intolerance-reaseach-database/"
REQUIRED = {Path(name) for name in (".nojekyll", "index.html", "404.html")}


def css_links(css: str) -> list[str]:
    return [url for url in re.findall(r"""url\(\s*['"]?([^'"\s)]+)""", css)
            if not url.startswith(("data:", "#"))]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang = self.canonical = None
        self.ids = set()
        self.links = []
        self.in_style = False

    def handle_data(self, data):
        if self.in_style:
            self.links.extend(css_links(data))

    def handle_endtag(self, tag):
        if tag == "style":
            self.in_style = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "style":
            self.in_style = True
        if tag == "meta" and attrs.get("property") == "og:image" and attrs.get("content"):
            self.links.append(attrs["content"])
        if tag == "html":
            self.lang = attrs.get("lang")
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs.get("href")
        if "id" in attrs:
            self.ids.add(attrs["id"])
        for attr in ("href", "src", "poster"):
            if attrs.get(attr):
                self.links.append(attrs[attr])
        if attrs.get("srcset") and "data:" not in attrs["srcset"]:
            self.links.extend(s.split()[0] for s in attrs["srcset"].split(",") if s.strip())
        if attrs.get("style"):
            self.links.extend(css_links(attrs["style"]))


def files(root: Path) -> set[Path]:
    return {path.relative_to(root) for path in root.rglob("*") if path.is_file()}


def compare(root: Path, other: Path) -> list[str]:
    generated, published = files(root), files(other)
    errors = [f"Absent de {other} — {p}" for p in sorted(generated - published)]
    errors.extend(f"En trop dans {other} — {p}" for p in sorted(published - generated))
    errors.extend(f"Contenu différent — {p}" for p in sorted(generated & published)
                  if (root / p).read_bytes() != (other / p).read_bytes())
    return errors


def check_site(root: Path, repo: Path = ROOT) -> list[str]:
    paths = files(root)
    errors = [f"Fichier manquant — {p}" for p in sorted(REQUIRED - paths)]
    pages, links = {}, {}
    for path in sorted(paths):
        file = root / path
        if path.name in ("sitemap.xml", "sitemap.xml.gz"):
            errors.append(f"Plan du site inattendu — {path}")
        if path.parts[0] in ("data", "revue") and path.suffix in (".csv", ".tsv", ".bib", ".json"):
            original = repo / path
            if not original.is_file() or file.read_bytes() != original.read_bytes():
                errors.append(f"Téléchargement sans source identique — {path}")
        if path.suffix == ".css":
            links[path] = css_links(file.read_text(encoding="utf-8"))
        if path.suffix == ".html":
            page = pages[path] = Page()
            page.feed(file.read_text(encoding="utf-8"))
            page.close()
            links[path] = page.links
            if page.lang != "fr":
                errors.append(f"Langue HTML différente de fr — {path}")
            if page.canonical and page.canonical != SITE + path.as_posix().removesuffix("index.html"):
                errors.append(f"Adresse canonique incorrecte — {path} → {page.canonical}")

    site = urlsplit(SITE)
    for path, urls in links.items():
        base = SITE + path.as_posix()
        for url in urls:
            target = urlsplit(urljoin(base, url))
            if target.hostname != site.hostname:
                continue  # Les liens externes ne sont pas consultés.
            if not target.geturl().startswith(SITE):
                errors.append(f"Lien hors du site — {path} → {url}")
                continue
            dest = Path(unquote(target.path.removeprefix(site.path)))
            if dest not in paths:
                dest /= "index.html"
            if dest not in paths:
                errors.append(f"Cible absente — {path} → {url}")
            # Les fragments de l’accueil sont gérés par le routeur JavaScript.
            elif dest in pages and dest != Path("index.html") and target.fragment:
                if unquote(target.fragment) not in pages[dest].ids:
                    errors.append(f"Ancre absente — {path} → {url}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="Répertoire du site construit")
    parser.add_argument("--compare", type=Path, help="Répertoire à comparer octet par octet")
    args = parser.parse_args()
    errors = check_site(args.site)
    if args.compare:
        errors.extend(compare(args.site, args.compare))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Site vérifié — {args.site}" + (f" identique à {args.compare}" if args.compare else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
