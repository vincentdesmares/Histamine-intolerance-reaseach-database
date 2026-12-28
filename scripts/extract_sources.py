#!/usr/bin/env python3
"""Extrait les liens des fiches et rapproche les notices PubMed hors ligne.

Une ligne d'inventaire par URL, une référence par PMID connu ou par URL restante.
Avec --check, compare les trois fichiers produits sans rien écrire.
"""

from __future__ import annotations

import argparse
import csv
import html
import io
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent

# Les DOI peuvent comporter une paire de parenthèses dans leur suffixe.
LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://(?:[^()\s]|\([^()\s]*\))+)\)")
NCT_RE = re.compile(r"\b(NCT\d{8})\b")
ISRCTN_RE = re.compile(r"\b(ISRCTN\d+)\b")
DOI_RE = re.compile(r"(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)")


def classify_url(url: str) -> tuple[str, str]:
    parsed = urlsplit(url)
    host = parsed.hostname or ""
    path = unquote(parsed.path)
    if host == "pubmed.ncbi.nlm.nih.gov":
        m = re.fullmatch(r"/(\d+)/?", path)
        if m:
            return "pubmed", f"PMID:{m.group(1)}"
    if host in {"pmc.ncbi.nlm.nih.gov", "www.ncbi.nlm.nih.gov"}:
        m = re.match(r"/(?:pmc/)?articles/(PMC\d+)(?:/|$)", path, re.I)
        if m:
            return "pmc", m.group(1).upper()
    m = NCT_RE.search(url)
    if m:
        return "clinicaltrials", m.group(1)
    m = ISRCTN_RE.search(url)
    if m:
        return "isrctn", m.group(1)
    if host.endswith("frontiersin.org"):
        path = path.removesuffix("/full")
    m_doi = DOI_RE.search(path.rstrip("/"))
    if any(k in host for k in ("biorxiv.org", "medrxiv.org", "preprints.org", "ssrn.com")):
        return "preprint", f"DOI:{m_doi.group(1)}" if m_doi else host
    if any(k in host for k in ("awmf.org", "eaaci", "who.int", "has-sante", "efsa.europa.eu")):
        return "guideline", host
    if m_doi:
        return "doi", f"DOI:{m_doi.group(1)}"
    return "web", host


def load_pubmed(path: Path) -> dict[str, dict]:
    """Index par PMID, PMCID et DOI. Un identifiant ambigu ne doit pas fusionner deux articles."""
    index = {}
    if not path.exists():
        return index
    with path.open(encoding="utf-8", newline="") as f:
        for record in csv.DictReader(f):
            if not record["pmid"].isdigit() or not record["titre"].strip():
                raise ValueError(f"{path} : notice incomplète. Relancer make pubmed.")
            keys = ["PMID:" + record["pmid"]]
            if record["pmcid"]:
                keys.append(record["pmcid"])
            if record["doi"]:
                keys.append("DOI:" + record["doi"])
            for key in keys:
                if key.casefold() in index:
                    raise ValueError(f"{path} : identifiant en double ({key}).")
                index[key.casefold()] = record
    return index


def collect(root: Path, index: dict[str, dict]) -> list[dict]:
    sources = {}
    paths = [root / "README.md", root / "methode-de-recherche.md"]
    for folder in ("dossier-de-recherche", "synthese-clinique"):
        paths.extend(sorted((root / folder).rglob("*.md")))
    # Les nouvelles synthèses cliniques contiennent aussi des sources primaires.
    # Les historiques de vérification et les résultats de veille restent à part.
    paths.extend(root / "revue" / name for name in (
        "alimentation-v2.md", "allergie-attentes.md", "fiabilite-dao.md", "migraine-hormones.md",
        "referentiels-internationaux.md", "recherche-referentiels.md", "regime-sighi.md", "veille-alimentation.md",
    ))
    for path in paths:
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        for label, url in LINK_RE.findall(path.read_text(encoding="utf-8")):
            if url not in sources:
                stype, ident = classify_url(url)
                sources[url] = {
                    "url": url,
                    "type": stype,
                    "identifiant": ident,
                    "domaine": urlsplit(url).netloc.lower(),
                    "libelle": " ".join(label.split()),
                    "fiches": set(),
                    "occurrences": 0,
                    "notice": index.get(ident.casefold()),
                }
            sources[url]["occurrences"] += 1
            sources[url]["fiches"].add(rel)
    return sorted(
        sources.values(),
        key=lambda x: (-len(x["fiches"]), -x["occurrences"], x["type"], x["url"]),
    )


def inventory(rows: list[dict]) -> str:
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow([
        "type", "identifiant", "domaine", "nb_fiches", "occurrences",
        "libelle_principal", "fiches_citantes", "url", "pmid",
    ])
    for r in rows:
        writer.writerow([
            r["type"], r["identifiant"], r["domaine"], len(r["fiches"]), r["occurrences"],
            r["libelle"], ";".join(sorted(r["fiches"])), r["url"],
            r["notice"]["pmid"] if r["notice"] else "",
        ])
    return out.getvalue()


TEX = str.maketrans({
    **{c: "\\" + c for c in "&%$#_{}"},
    "\\": r"\textbackslash{}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    "<": r"\textless{}", ">": r"\textgreater{}",
})


def bib_value(field: str, text: str) -> str:
    # URL et DOI sont des identifiants littéraux. Protéger les délimiteurs
    # sans introduire de barres obliques inverses dans les liens importés.
    if field in {"url", "doi"}:
        return text.replace("{", "%7B").replace("}", "%7D").replace("\\", "%5C")
    if field == "author":
        # pubmed.py entoure chaque nom de collectif d'accolades, y compris les noms avec « and ».
        return "".join(
            "{" + part[1:-1].translate(TEX) + "}" if i % 2 else part.translate(TEX)
            for i, part in enumerate(re.split(r"(\{[^{}]*\})", text))
        )
    return text.translate(TEX)


def bibliography(rows: list[dict]) -> str:
    groups = {}
    for r in rows:
        group = r["notice"]["pmid"] if r["notice"] else r["url"]
        groups.setdefault(group, set()).update(r["fiches"])

    lines = [
        "% Généré par scripts/extract_sources.py. Une entrée par PMID reconnu.",
        "% Les autres URL restent des entrées misc sans métadonnées déduites des libellés.",
        "",
    ]
    used_keys = set()
    for i, r in enumerate(rows, start=1):
        record = r["notice"]
        if record:
            pmid = record["pmid"]
            key = f"pubmed_pmid_{pmid}"
            if key in used_keys:
                continue
            entry_type = "article"
            fields = {
                "author": record["auteurs"], "title": record["titre"],
                "journal": record["revue"], "year": record["annee"],
                "doi": record["doi"], "pmid": pmid, "pmcid": record["pmcid"],
                "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            }
            files = groups[pmid]
            note = ""
        else:
            entry_type = "misc"
            clean = re.sub(r"[^A-Za-z0-9]+", "_", r["identifiant"]).strip("_").lower()
            key = f"{r['type']}_{clean}" if 0 < len(clean) <= 32 else f"{r['type']}_{i:04d}"
            while key in used_keys:
                key = f"{key}_{i}"
            fields = {"key": r["identifiant"], "url": r["url"]}
            if r["identifiant"].startswith("DOI:"):
                fields["doi"] = r["identifiant"][4:]
            files = groups[r["url"]]
            note = f"Libellé du lien : {r['libelle']}. "
        used_keys.add(key)
        fields["note"] = note + "Cité dans : " + ", ".join(sorted(files))
        lines.append(f"@{entry_type}{{{key},")
        lines.append(",\n".join(f"  {k} = {{{bib_value(k, v)}}}" for k, v in fields.items() if v))
        lines.extend(["}", ""])
    return "\n".join(lines)


def source_table(rows: list[dict]) -> list[str]:
    lines = ["| Identifiant | Titre PubMed ou libellé du lien | Fichiers citants |", "| --- | --- | --- |"]
    for r in rows:
        title = r["notice"]["titre"] if r["notice"] else r["libelle"]
        title = html.escape(title, quote=False).replace("|", r"\|")
        links = ", ".join(f"[{Path(f).stem}](../{f})" for f in sorted(r["fiches"]))
        lines.append(f"| [{r['identifiant']}]({r['url']}) | {title} | {links} |")
    return lines + [""]


def source_index(rows: list[dict]) -> str:
    by_type = Counter(r["type"] for r in rows)
    labels = {
        "pubmed": "PubMed (PMID)",
        "pmc": "PubMed Central (PMC)",
        "clinicaltrials": "ClinicalTrials.gov (NCT)",
        "isrctn": "ISRCTN",
        "doi": "Liens avec DOI",
        "preprint": "Prépublications",
        "guideline": "Recommandations et agences sanitaires",
        "web": "Autres sources institutionnelles et web",
    }
    matched = [r for r in rows if r["notice"]]
    pmids = {r["notice"]["pmid"] for r in matched}
    lines = [
        "# Index des sources extraites",
        "",
        "> Index généré par `scripts/extract_sources.py` à partir de l’accueil, de la synthèse clinique, "
        "du dossier de recherche, de la méthode et des fiches de questions cliniques. "
        "Les annexes, les historiques de relecture et les listes automatiques de veille sont exclus.",
        "",
        f"**{len(rows)} URL distinctes** pour {sum(r['occurrences'] for r in rows)} liens dans les textes. "
        f"Parmi ces URL, {len(matched)} correspondent à **{len(pmids)} notices PubMed distinctes** "
        "par PMID, PMCID ou DOI. Une étude peut donner lieu à plusieurs publications.",
        "",
        "Télécharger l’[inventaire des liens](../data/sources_extraites.csv), les [notices PubMed](../data/pubmed.csv) "
        "ou la [bibliographie BibTeX](../data/references.bib). Dans la bibliographie, chaque PMID reconnu "
        "a une seule entrée. Chaque autre URL conserve son libellé en note, sans titre ni année attribués.",
        "",
        "| Catégorie | URL distinctes |",
        "| --- | ---: |",
    ]
    for t, label in labels.items():
        if by_type[t]:
            lines.append(f"| {label} | {by_type[t]} |")
    lines.extend(["", "## URL citées dans au moins deux fichiers", ""])
    lines.extend(source_table([r for r in rows if len(r["fiches"]) >= 2]))
    for t, label in labels.items():
        if by_type[t]:
            lines.extend([f"## {label} ({by_type[t]})", ""])
            lines.extend(source_table([r for r in rows if r["type"] == t]))
    return "\n".join(lines)


def run(root: Path, check: bool = False) -> int:
    index = load_pubmed(root / "data/pubmed.csv")
    rows = collect(root, index)
    missing = sorted({r["identifiant"] for r in rows if r["type"] == "pubmed" and not r["notice"]})
    if missing:
        print("Notices manquantes : " + ", ".join(missing) + ". Relancer make pubmed.", file=sys.stderr)
    outputs = {
        "data/sources_extraites.csv": inventory(rows),
        "data/references.bib": bibliography(rows),
        "annexes/index-sources.md": source_index(rows),
    }
    stale = []
    for name, content in outputs.items():
        path = root / name
        if check:
            if not path.is_file() or path.read_bytes() != content.encode("utf-8"):
                stale.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content.encode("utf-8"))
    if stale:
        print("Fichiers à régénérer avec make extract : " + ", ".join(stale), file=sys.stderr)
    if check and (missing or stale):
        return 1
    print(f"{len(rows)} URL distinctes. " + ("Fichiers à jour." if check else "Extraction terminée."))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--check", action="store_true", help="Vérifie les fichiers sans les modifier")
    args = parser.parse_args(argv)
    return run(args.root, args.check)


if __name__ == "__main__":
    sys.exit(main())
