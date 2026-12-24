#!/usr/bin/env python3
"""Synchronise les fichiers data/*.csv vers des tableaux Markdown.

Fonctions :
  1. Génère annexes/tableaux-donnees.md avec statistiques et tableaux complets.
  2. Met à jour automatiquement tout bloc encadré par :
       <!-- BEGIN:AUTO_TABLE:essais-cliniques -->
       ...
       <!-- END:AUTO_TABLE:essais-cliniques -->
     (noms supportés : essais-cliniques, etudes, medicaments) dans n'importe quel .md du dépôt.

Usage :
    python3 scripts/sync_tables.py
    python3 scripts/sync_tables.py --check   # Mode CI : échoue si un fichier n'est pas à jour
"""

from __future__ import annotations

import argparse
import csv
import os
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDED_DIRS = {".git", ".github", "site", "node_modules", "__pycache__", ".venv", "venv"}


def esc(val: str) -> str:
    return (val or "").strip().replace("|", "\\|").replace("\n", " ")


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def link_fiches(fiches_str: str, prefix: str = "../") -> str:
    items = [x.strip() for x in (fiches_str or "").split(";") if x.strip()]
    return ", ".join(f"[{Path(i).stem}]({prefix}{i})" for i in items)


def render_essais(rows: list[dict[str, str]], link_prefix: str = "../") -> str:
    lines = [
        "| Registre | Étude | Pays | Statut | Promoteur | n | Fin estimée | Résultats | Fiches |",
        "| --- | --- | --- | --- | --- | ---: | --- | --- | --- |",
    ]
    for r in rows:
        reg = esc(r["nct_ou_registre"])
        url = (r.get("url") or "").strip()
        reg_cell = f"[{reg}]({url})" if url else reg
        lines.append(
            f"| {reg_cell} | {esc(r['titre_court'])} | {esc(r['pays'])} | "
            f"`{esc(r['statut'])}` | {esc(r['promoteur'])} | {esc(r['effectif_cible']) or '—'} | "
            f"{esc(r['date_fin_estimee']) or '—'} | {esc(r['resultats_publies'])} | "
            f"{link_fiches(r['fiches_liees'], link_prefix)} |"
        )
    return "\n".join(lines)


def render_etudes(rows: list[dict[str, str]], link_prefix: str = "../") -> str:
    lines = [
        "| Année | Étude | Identifiant | Voie | Cohorte | Résultat clé | Niveau de preuve | Fiches |",
        "| ---: | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in sorted(rows, key=lambda x: x.get("annee", ""), reverse=True):
        ident = esc(r["identifiant"])
        if ident.startswith("PMID:"):
            ident_cell = f"[{ident}](https://pubmed.ncbi.nlm.nih.gov/{ident[5:]}/)"
        elif ident.startswith("PMC"):
            ident_cell = f"[{ident}](https://pmc.ncbi.nlm.nih.gov/articles/{ident}/)"
        elif ident.startswith("DOI:"):
            ident_cell = f"[{ident}](https://doi.org/{ident[4:]})"
        else:
            ident_cell = ident
        lines.append(
            f"| {esc(r['annee'])} | {esc(r['premier_auteur'])} ({esc(r['pays'])}) | {ident_cell} | "
            f"{esc(r['voie_etudiee'])} | {esc(r['taille_cohorte'])} | {esc(r['resultat_cle'])} | "
            f"`{esc(r['niveau_preuve'])}` | {link_fiches(r['fiches_liees'], link_prefix)} |"
        )
    return "\n".join(lines)


def render_medicaments(rows: list[dict[str, str]]) -> str:
    lines = [
        "| Molécule | Classe | Mécanisme | Cible | IC50/Ki (µM) | Conc. plasma (µM) | Conc. luminale est. (µM) | Clinique humaine | Verdict |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        lines.append(
            f"| **{esc(r['molecule'])}** | {esc(r['classe'])} | {esc(r['mecanisme_suppose'])} | "
            f"{esc(r['cible'])} | {esc(r['ic50_ou_ki_uM'])} | {esc(r['conc_plasmatique_libre_uM'])} | "
            f"{esc(r['conc_luminale_estimee_uM'])} | {esc(r['cas_cliniques_humains'])} | "
            f"`{esc(r['verdict_preuve'])}` |"
        )
    return "\n".join(lines)


def build_dashboard(root: Path) -> str:
    essais = read_csv(root / "data" / "essais-cliniques.csv")
    etudes = read_csv(root / "data" / "etudes.csv")
    meds = read_csv(root / "data" / "medicaments.csv")

    statut_counts = Counter(r["statut"] for r in essais)
    preuve_counts = Counter(r["niveau_preuve"] for r in etudes)

    lines = [
        "# Tableaux de données structurées",
        "",
        "> Généré automatiquement depuis `data/*.csv` par `scripts/sync_tables.py`. Pour modifier une ligne, éditer le fichier CSV correspondant puis relancer `make sync`.",
        "",
        "## Vue synthétique",
        "",
        f"- **Essais cliniques suivis (`data/essais-cliniques.csv`)** : {len(essais)} essais "
        f"({', '.join(f'`{k}` : {v}' for k, v in statut_counts.most_common())})",
        f"- **Études clés structurées (`data/etudes.csv`)** : {len(etudes)} études "
        f"({', '.join(f'`{k}` : {v}' for k, v in sorted(preuve_counts.items()))})",
        f"- **Audit pharmacologique (`data/medicaments.csv`)** : {len(meds)} molécules/classes",
        "",
        "---",
        "",
        "## 1. Essais cliniques suivis",
        "",
        render_essais(essais, link_prefix="../"),
        "",
        "---",
        "",
        "## 2. Études clés par niveau de preuve",
        "",
        render_etudes(etudes, link_prefix="../"),
        "",
        "---",
        "",
        "## 3. Audit pharmacologique (DAO, HNMT, MRGPRX2, barrière)",
        "",
        render_medicaments(meds),
        "",
    ]
    return "\n".join(lines)


def sync_markers_in_file(path: Path, root: Path, tables: dict[str, list[dict[str, str]]]) -> tuple[bool, str]:
    orig = path.read_text(encoding="utf-8")
    depth = len(path.relative_to(root).parts) - 1
    prefix = "../" * depth

    # Protège les blocs de code clôturés (``` ... ```) pour ne pas modifier les exemples
    fences: list[str] = []
    def hide_fence(m: re.Match[str]) -> str:
        fences.append(m.group(0))
        return f"@@FENCE_{len(fences) - 1}@@"

    masked = re.sub(r"```.*?```", hide_fence, orig, flags=re.DOTALL)

    def repl(match: re.Match[str]) -> str:
        name = match.group(1)
        if name == "essais-cliniques":
            body = render_essais(tables["essais-cliniques"], link_prefix=prefix)
        elif name == "etudes":
            body = render_etudes(tables["etudes"], link_prefix=prefix)
        elif name == "medicaments":
            body = render_medicaments(tables["medicaments"])
        else:
            return match.group(0)
        return f"<!-- BEGIN:AUTO_TABLE:{name} -->\n{body}\n<!-- END:AUTO_TABLE:{name} -->"

    pattern = re.compile(
        r"<!-- BEGIN:AUTO_TABLE:([a-z0-9_-]+) -->.*?<!-- END:AUTO_TABLE:\1 -->",
        re.DOTALL,
    )
    updated = pattern.sub(repl, masked)
    for idx, fence in enumerate(fences):
        updated = updated.replace(f"@@FENCE_{idx}@@", fence)
    return updated != orig, updated


def main() -> int:
    parser = argparse.ArgumentParser(description="Synchronise data/*.csv vers Markdown.")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--check", action="store_true", help="Vérifie sans écrire (code 1 si désynchronisé)")
    args = parser.parse_args()

    tables = {
        "essais-cliniques": read_csv(args.root / "data" / "essais-cliniques.csv"),
        "etudes": read_csv(args.root / "data" / "etudes.csv"),
        "medicaments": read_csv(args.root / "data" / "medicaments.csv"),
    }

    dirty: list[str] = []

    # 1. Dashboard annexes/tableaux-donnees.md
    dash_path = args.root / "annexes" / "tableaux-donnees.md"
    dash_content = build_dashboard(args.root)
    old_dash = dash_path.read_text(encoding="utf-8") if dash_path.exists() else ""
    if old_dash != dash_content:
        dirty.append(dash_path.relative_to(args.root).as_posix())
        if not args.check:
            dash_path.parent.mkdir(parents=True, exist_ok=True)
            dash_path.write_text(dash_content, encoding="utf-8")

    # 2. Marqueurs AUTO_TABLE dans tout le dépôt
    for dirpath, dirnames, filenames in os.walk(args.root):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDED_DIRS)
        for fn in sorted(filenames):
            if not fn.endswith(".md"):
                continue
            p = Path(dirpath) / fn
            changed, new_txt = sync_markers_in_file(p, args.root, tables)
            if changed:
                dirty.append(p.relative_to(args.root).as_posix())
                if not args.check:
                    p.write_text(new_txt, encoding="utf-8")

    if args.check:
        if dirty:
            print("Tableaux Markdown désynchronisés par rapport à data/*.csv :")
            for d in dirty:
                print(f"  - {d}")
            print("Exécutez `python3 scripts/sync_tables.py` pour mettre à jour.")
            return 1
        print("Tous les tableaux Markdown sont synchronisés avec data/*.csv.")
        return 0

    if dirty:
        print("Fichiers mis à jour :")
        for d in dirty:
            print(f"  - {d}")
    else:
        print("Aucun changement nécessaire (déjà synchronisé).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
