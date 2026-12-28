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
EXCLUDED_DIRS = {".git", ".github", "site", "_site", "docs", "node_modules", "__pycache__", ".venv", "venv"}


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
        "| Registre | Étude | Statut | Effectif | Fin de l’étude | Résultats au registre | Publication | Vérifié le | Fiches |",
        "| --- | --- | --- | ---: | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        number = esc(r["effectif"]) + (" prévus" if r["type_effectif"] == "ESTIMATED" else " inclus")
        if r["type_effectif"] == "NON_RENSEIGNE":
            number = "Non indiqué"
        end = esc(r["date_fin"]) + (" (prévue)" if r["type_fin"] == "ESTIMATED" else "")
        article = ", ".join(
            f"[{label}]({r[key]})"
            for key, label in (("publication", "Article"), ("prepublication", "Prépublication"))
            if r.get(key)
        ) or "—"
        lines.append(
            f"| [{r['nct_ou_registre']}]({r['url']}) | {esc(r['titre_court'])} ({esc(r['pays'])}) | "
            f"`{esc(r['statut'])}` | {number} | {end} | {esc(r['resultats_registre'])} | "
            f"{article} | {r['derniere_verification']} | {link_fiches(r['fiches_liees'], link_prefix)} |"
        )
    return "\n".join(lines)


def source(identifier: str) -> str:
    if identifier.startswith("PMID:"):
        url = f"https://pubmed.ncbi.nlm.nih.gov/{identifier[5:]}/"
    elif identifier.startswith("PMC"):
        url = f"https://pmc.ncbi.nlm.nih.gov/articles/{identifier}/"
    elif identifier.startswith("DOI:"):
        url = f"https://doi.org/{identifier[4:]}"
    else:
        return esc(identifier)
    return f"[{identifier}]({url})"


def render_etudes(rows: list[dict[str, str]], link_prefix: str = "../") -> str:
    lines = [
        "| Publication | Population | Plan et effectif | Résultat clé | Limites | Fiches |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for r in sorted(rows, key=lambda x: x["annee"], reverse=True):
        lines.append(
            f"| {esc(r['premier_auteur'])} ({r['annee']}), {source(r['identifiant'])} | "
            f"{esc(r['population'])} | {esc(r['type_etude'])}, {esc(r['taille_cohorte'])} | "
            f"{esc(r['resultat_cle'])} | {esc(r['limites_majeures'])} | "
            f"{link_fiches(r['fiches_liees'], link_prefix)} |"
        )
    return "\n".join(lines)


def render_medicaments(rows: list[dict[str, str]]) -> str:
    lines = [
        "| Substance | Modèle ou population | Observation | Limite | Sources |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        links = ", ".join(source(ref) for ref in r["sources"].split(";"))
        lines.append(
            f"| **{esc(r['molecule'])}** | {esc(r['modele_source'])} | {esc(r['observation'])} | "
            f"{esc(r['limite'])} | {links} |"
        )
    return "\n".join(lines)


def build_dashboard(root: Path) -> str:
    essais = read_csv(root / "data" / "essais-cliniques.csv")
    etudes = read_csv(root / "data" / "etudes.csv")
    meds = read_csv(root / "data" / "medicaments.csv")

    statut_counts = Counter(r["statut"] for r in essais)
    linked = sum(bool(r["publication"]) for r in essais)
    preprints = sum(bool(r["prepublication"]) for r in essais)
    lines = [
        "# Études, registres et données pharmacologiques",
        "",
        "> Cette sélection documentaire ne remplace pas un avis médical. Ne modifiez aucun traitement sur cette base.",
        "",
        f"- [Études clés](../data/etudes.csv) — {len(etudes)} publications avec résultats et limites.",
        f"- [Registres](../data/essais-cliniques.csv) — {len(essais)} études suivies, dont {linked} avec un article de résultats. Le tableau distingue aussi {preprints} prépublication{'s' if preprints != 1 else ''}.",
        f"- [Pharmacologie](../data/medicaments.csv) — {len(meds)} observations avec leurs sources.",
        "",
        "Ces ensembles se recoupent. Pour les actualiser, modifier les CSV puis lancer `make sync`.",
        "",
        "On peut aussi télécharger les [teneurs en histamine](../data/aliments.csv) et lire les "
        "[limites des données alimentaires](../revue/alimentation-v2.md). Le [régime SIGHI](../revue/regime-sighi.md) "
        "illustre la différence entre compatibilité et teneur mesurée. Les [référentiels par pays](../data/referentiels.json) "
        "renvoient aux documents de la [synthèse internationale](../revue/referentiels-internationaux.md). "
        "La [méthode de recherche sur la SIGHI](../revue/recherche-referentiels.md) "
        "donne accès aux requêtes et aux décisions par notice. "
        "Le [journal de tri](../revue/tri-veille.tsv) "
        "documente les décisions sur les [références de veille](../data/veille.json).",
        "",
        "## 1. Études clés",
        "",
        "Les expériences animales, les études sur d’autres maladies et les essais chez les patients répondent "
        "à des questions différentes. Le plan de l’étude ne suffit pas à fixer la certitude d’une conclusion. "
        "Voir les [motifs de la revue](../revue/conclusions.tsv).",
        "",
        render_etudes(etudes),
        "",
        "## 2. Registres et publications",
        "",
        "L’effectif et la date de fin sont ceux du registre. Pour ISRCTN, « Article lié » signale un renvoi bibliographique. Un tiret signifie qu’aucun rapport "
        "de résultats n’a été identifié ici. L’absence de résultats déposés au registre n’exclut pas une publication. "
        "Les rapprochements avec les articles sont manuels. [Méthode](../synthese-clinique/07-essais-en-cours.md)",
        "",
        " · ".join(f"`{k}` {v}" for k, v in statut_counts.most_common()),
        "",
        render_essais(essais),
        "",
        "## 3. Données pharmacologiques",
        "",
        "Une inhibition mesurée en laboratoire ne prédit pas la survenue d’une réaction. L’EC50 désigne la "
        "concentration qui produit la moitié de l’effet maximal dans le modèle étudié. Les unités dépendent de la source.",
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
