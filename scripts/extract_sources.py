#!/usr/bin/env python3
"""Extrait automatiquement toutes les sources citées dans le dépôt Markdown.

Produit trois artefacts synchronisés (100 % bibliothèque standard Python) :
  - data/sources_extraites.csv : table maître dédupliquée des URLs / PMID / PMC / DOI / NCT.
  - data/references.bib        : squelette BibTeX importable dans Zotero / LaTeX / Obsidian.
  - annexes/index-sources.md   : index Markdown navigable par catégorie et nombre de citations.

Usage :
    python3 scripts/extract_sources.py
"""

from __future__ import annotations

import csv
import os
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
EXCLUDED_DIRS = {".git", ".github", "site", "node_modules", "__pycache__", "templates", "annexes", ".venv", "venv"}
EXCLUDED_FILES = {"OUTILLAGE.md", "CONTRIBUTING.md"}

LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
PMID_RE = re.compile(r"pubmed\.ncbi\.nlm\.nih\.gov/(\d+)")
PMC_RE = re.compile(r"pmc\.ncbi\.nlm\.nih\.gov/articles/(PMC\d+)", re.I)
NCT_RE = re.compile(r"\b(NCT\d{8})\b")
ISRCTN_RE = re.compile(r"\b(ISRCTN\d+)\b")
DOI_RE = re.compile(r"(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)")
YEAR_RE = re.compile(r"\b(19[5-9]\d|20[0-2]\d)\b")


def classify_url(url: str) -> tuple[str, str]:
    m = PMID_RE.search(url)
    if m:
        return "pubmed", f"PMID:{m.group(1)}"
    m = PMC_RE.search(url)
    if m:
        return "pmc", m.group(1).upper()
    m = NCT_RE.search(url)
    if m:
        return "clinicaltrials", m.group(1)
    m = ISRCTN_RE.search(url)
    if m:
        return "isrctn", m.group(1)
    host = urlparse(url).netloc.lower()
    if any(k in host for k in ("biorxiv.org", "medrxiv.org", "preprints.org", "ssrn.com")):
        m_doi = DOI_RE.search(url)
        return "preprint", f"DOI:{m_doi.group(1)}" if m_doi else host
    if any(k in host for k in ("awmf.org", "eaaci", "who.int", "has-sante", "efsa.europa.eu")):
        return "guideline", host
    m_doi = DOI_RE.search(url)
    if m_doi:
        return "doi", f"DOI:{m_doi.group(1)}"
    return "web", host


def normalize_url(url: str) -> str:
    return url.rstrip("/") if url.endswith("/") and ("pubmed.ncbi.nlm.nih.gov" in url or "clinicaltrials.gov" in url) else url


def make_bib_key(source_type: str, ident: str, idx: int) -> str:
    clean = re.sub(r"[^A-Za-z0-9]+", "_", ident).strip("_").lower()
    if clean and len(clean) <= 32:
        return f"{source_type}_{clean}"
    return f"{source_type}_{idx:04d}"


def run(root: Path) -> None:
    sources: dict[str, dict] = {}

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDED_DIRS)
        for fn in sorted(filenames):
            if not fn.endswith(".md") or fn in EXCLUDED_FILES:
                continue
            p = Path(dirpath) / fn
            rel = p.relative_to(root).as_posix()
            text = p.read_text(encoding="utf-8")
            for label, raw_url in LINK_RE.findall(text):
                norm = normalize_url(raw_url.strip())
                stype, ident = classify_url(norm)
                entry = sources.setdefault(
                    norm,
                    {
                        "url": norm,
                        "type": stype,
                        "identifiant": ident,
                        "domaine": urlparse(norm).netloc.lower(),
                        "libelles": [],
                        "fiches": set(),
                        "occurrences": 0,
                    },
                )
                entry["occurrences"] += 1
                entry["fiches"].add(rel)
                clean_label = " ".join(label.split())
                if clean_label and clean_label not in entry["libelles"]:
                    entry["libelles"].append(clean_label)

    rows = sorted(
        sources.values(),
        key=lambda x: (-len(x["fiches"]), -x["occurrences"], x["type"], x["url"]),
    )

    # 1. data/sources_extraites.csv
    csv_path = root / "data" / "sources_extraites.csv"
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "type", "identifiant", "domaine", "nb_fiches", "occurrences",
            "libelle_principal", "fiches_citantes", "url",
        ])
        for r in rows:
            w.writerow([
                r["type"],
                r["identifiant"],
                r["domaine"],
                len(r["fiches"]),
                r["occurrences"],
                r["libelles"][0] if r["libelles"] else "",
                ";".join(sorted(r["fiches"])),
                r["url"],
            ])

    # 2. data/references.bib
    bib_path = root / "data" / "references.bib"
    used_keys: set[str] = set()
    bib_lines = [
        "% Généré automatiquement par scripts/extract_sources.py",
        "% Contient toutes les sources externes extraites des fiches Markdown du dépôt.",
        "",
    ]
    for idx, r in enumerate(rows, start=1):
        key = make_bib_key(r["type"], r["identifiant"], idx)
        while key in used_keys:
            key = f"{key}_{idx}"
        used_keys.add(key)
        title = (r["libelles"][0] if r["libelles"] else r["identifiant"]).replace("{", "").replace("}", "")
        year_m = YEAR_RE.search(title) or YEAR_RE.search(r["url"])
        year = year_m.group(1) if year_m else "n.d."
        entry_type = "article" if r["type"] in ("pubmed", "pmc", "doi", "preprint") else "misc"
        bib_lines.append(f"@{entry_type}{{{key},")
        bib_lines.append(f"  title = {{{title}}},")
        if year != "n.d.":
            bib_lines.append(f"  year = {{{year}}},")
        if r["identifiant"].startswith("DOI:"):
            bib_lines.append(f"  doi = {{{r['identifiant'][4:]}}},")
        bib_lines.append(f"  url = {{{r['url']}}},")
        bib_lines.append(f"  note = {{Cité dans : {', '.join(sorted(r['fiches']))}}}")
        bib_lines.append("}")
        bib_lines.append("")
    bib_path.write_text("\n".join(bib_lines), encoding="utf-8")

    # 3. annexes/index-sources.md
    by_type = Counter(r["type"] for r in rows)
    type_labels = {
        "pubmed": "Articles PubMed (PMID)",
        "pmc": "Articles en texte intégral PubMed Central (PMC)",
        "clinicaltrials": "Essais cliniques ClinicalTrials.gov (NCT)",
        "isrctn": "Essais cliniques ISRCTN",
        "doi": "Articles / revues via DOI",
        "preprint": "Prépublications (bioRxiv / medRxiv / Preprints)",
        "guideline": "Recommandations et agences sanitaires",
        "web": "Autres sources institutionnelles et web",
    }

    md_lines = [
        "# Index des sources extraites",
        "",
        "> Fichier généré automatiquement par `scripts/extract_sources.py` à partir des liens présents dans les fiches Markdown. Ne pas éditer manuellement.",
        "",
        f"**Total : {len(rows)} sources uniques** extraites de l'ensemble du dépôt.",
        "",
        "| Catégorie | Nombre de sources uniques |",
        "| --- | ---: |",
    ]
    for t, label in type_labels.items():
        if by_type[t]:
            md_lines.append(f"| {label} | {by_type[t]} |")
    md_lines.append("")

    md_lines.append("## Sources les plus citées (≥ 2 fiches)")
    md_lines.append("")
    md_lines.append("| Identifiant | Libellé | Fiches citantes |")
    md_lines.append("| --- | --- | --- |")
    multi = [r for r in rows if len(r["fiches"]) >= 2]
    for r in multi:
        lbl = (r["libelles"][0] if r["libelles"] else r["identifiant"]).replace("|", "\\|")
        links = ", ".join(f"[{Path(f).stem}](../{f})" for f in sorted(r["fiches"]))
        md_lines.append(f"| [{r['identifiant']}]({r['url']}) | {lbl} | {links} |")
    md_lines.append("")

    for t, label in type_labels.items():
        group = [r for r in rows if r["type"] == t]
        if not group:
            continue
        md_lines.append(f"## {label} ({len(group)})")
        md_lines.append("")
        md_lines.append("| Identifiant | Libellé principal | Fiches |")
        md_lines.append("| --- | --- | --- |")
        for r in group:
            lbl = (r["libelles"][0] if r["libelles"] else r["domaine"]).replace("|", "\\|")
            links = ", ".join(f"[{Path(f).stem}](../{f})" for f in sorted(r["fiches"]))
            md_lines.append(f"| [{r['identifiant']}]({r['url']}) | {lbl} | {links} |")
        md_lines.append("")

    annex_path = root / "annexes" / "index-sources.md"
    annex_path.parent.mkdir(parents=True, exist_ok=True)
    annex_path.write_text("\n".join(md_lines), encoding="utf-8")

    print(f"Extraction terminée : {len(rows)} sources uniques.")
    print(f"  -> {csv_path.relative_to(root)}")
    print(f"  -> {bib_path.relative_to(root)}")
    print(f"  -> {annex_path.relative_to(root)}")


if __name__ == "__main__":
    run(ROOT)
