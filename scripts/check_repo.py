#!/usr/bin/env python3
"""Audit structurel complet du dépôt histamine-intolerance-research-database.

Vérifie (100 % bibliothèque standard Python) :
  1. Liens Markdown internes (chemins relatifs + ancres #titre).
  2. Continuité des chaînes Précédent / Suivant et numérotation (partie X sur N).
  3. Fichiers Markdown orphelins (non référencés depuis un autre fichier).
  4. Présence de l'avertissement médical sur toutes les fiches cliniques/recherche.
  5. Hygiène des URLs externes (http non chiffré, ponctuation traînante, espaces).
  6. Intégrité des fichiers CSV dans data/ (colonnes requises, enums, doublons, fiches liées).

Usage :
    python3 scripts/check_repo.py
    python3 scripts/check_repo.py --strict --json rapport-audit.json
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import unicodedata
from pathlib import Path
from typing import Dict, List, Set, Tuple

if __package__:
    from .check_trials import TRIAL_STATUSES
else:
    from check_trials import TRIAL_STATUSES

ROOT = Path(__file__).resolve().parent.parent

LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)
PARTIE_RE = re.compile(r"partie\s+(\d+)\s+sur\s+(\d+)", re.IGNORECASE)

EXCLUDED_DIRS = {".git", ".github", "site", "_site", "docs", "node_modules", "__pycache__", "templates", ".venv", "venv"}

CSV_SCHEMAS: Dict[str, dict] = {
    "data/essais-cliniques.csv": {
        "required": [
            "nct_ou_registre", "titre_court", "pays", "phase", "statut",
            "intervention", "comparateur", "promoteur", "effectif", "type_effectif",
            "date_fin", "type_fin", "resultats_registre", "publication", "prepublication", "fiches_liees",
            "derniere_verification", "url",
        ],
        "pk": "nct_ou_registre",
        "enums": {
            "type_effectif": {"ACTUAL", "ESTIMATED", "NON_RENSEIGNE"},
            "type_fin": {"ACTUAL", "ESTIMATED"},
            "resultats_registre": {"Oui", "Non", "Article lié"},
            "statut": TRIAL_STATUSES,
        },
        "file_ref_col": "fiches_liees",
    },
    "data/etudes.csv": {
        "required": [
            "id", "annee", "premier_auteur", "pays", "identifiant",
            "type_etude", "taille_cohorte", "population", "voie_etudiee",
            "biomarqueur_principal", "resultat_cle", "niveau_preuve",
            "limites_majeures", "fiches_liees",
        ],
        "pk": "id",
        "enums": {
            "niveau_preuve": {
                "A-RCT-humain", "B-cohorte-humain", "C-cas-temoin-ou-serie",
                "D-ex-vivo-humain", "E-animal-ou-in-vitro", "F-revue-ou-opinion",
            }
        },
        "file_ref_col": "fiches_liees",
    },
    "data/medicaments.csv": {
        "required": ["molecule", "modele_source", "observation", "limite", "sources"],
        "pk": "molecule",
    },
    "data/pubmed.csv": {
        "required": ["pmid", "pmcid", "doi", "annee", "revue", "titre", "auteurs", "type_publication"],
        "pk": "pmid",
    },
}


def github_slug(heading: str) -> str:
    """Reproduit approximativement la génération d'ancre GitHub / MkDocs."""
    text = re.sub(r"`([^`]*)`", r"\1", heading)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.strip().lower()
    out = []
    for ch in text:
        if ch.isalnum() or ch in (" ", "-", "_"):
            out.append(ch)
        elif unicodedata.category(ch).startswith("L"):
            out.append(ch)
    slug = "".join(out).replace(" ", "-")
    slug = re.sub(r"-{2,}", "-", slug).strip("-")
    return slug


def ascii_slug(heading: str) -> str:
    norm = unicodedata.normalize("NFKD", heading)
    stripped = "".join(c for c in norm if not unicodedata.combining(c))
    return github_slug(stripped)


def collect_md_files(root: Path) -> List[Path]:
    files: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDED_DIRS)
        for fn in sorted(filenames):
            if fn.endswith(".md"):
                files.append(Path(dirpath) / fn)
    return files


def extract_anchors(text: str) -> Set[str]:
    anchors: Set[str] = set()
    counts: Dict[str, int] = {}
    for _, title in HEADING_RE.findall(text):
        for fn in (github_slug, ascii_slug):
            base = fn(title)
            if not base:
                continue
            n = counts.get(base, 0)
            anchors.add(base if n == 0 else f"{base}-{n}")
            counts[base] = n + 1
    return anchors


def run_audit(root: Path) -> dict:
    errors: List[str] = []
    warnings: List[str] = []

    md_files = collect_md_files(root)
    rel_set = {p.relative_to(root).as_posix() for p in md_files}
    texts: Dict[str, str] = {}
    anchors_by_file: Dict[str, Set[str]] = {}
    referenced: Set[str] = set()

    for p in md_files:
        rel = p.relative_to(root).as_posix()
        txt = p.read_text(encoding="utf-8")
        texts[rel] = txt
        anchors_by_file[rel] = extract_anchors(txt)

    # 1. Liens internes + hygiène URLs externes
    ext_url_count = 0
    for rel, txt in texts.items():
        base_dir = (root / rel).parent
        for is_img, label, raw_target in LINK_RE.findall(txt):
            target = raw_target.strip()
            if not target or target.startswith(("mailto:", "tel:")):
                continue
            if target.startswith(("http://", "https://")):
                ext_url_count += 1
                if target.startswith("http://"):
                    warnings.append(f"[HTTP non chiffré] {rel} -> {target}")
                if target.endswith((".", ",", ";", ")")) or " " in target:
                    errors.append(f"[URL malformée] {rel} -> {target}")
                continue

            # Lien interne ou ancre
            if target.startswith("#"):
                target_rel = rel
                anchor = target[1:]
            else:
                path_part, _, anchor = target.partition("#")
                resolved = (base_dir / path_part).resolve()
                try:
                    target_rel = resolved.relative_to(root.resolve()).as_posix()
                except ValueError:
                    errors.append(f"[Lien hors dépôt] {rel} -> {target}")
                    continue
                if not resolved.exists():
                    errors.append(f"[Lien interne cassé] {rel} -> {target}")
                    continue
                referenced.add(target_rel)

            if anchor and target_rel in anchors_by_file:
                if anchor not in anchors_by_file[target_rel]:
                    warnings.append(
                        f"[Ancre introuvable] {rel} -> {target} (dans {target_rel})"
                    )

    # 2. Continuité des séries numérotées
    for section_dir in ("dossier-de-recherche", "synthese-clinique"):
        section_files = sorted(
            r for r in rel_set
            if r.startswith(f"{section_dir}/") and re.match(r"^\d{2}-", Path(r).name)
        )
        total = len(section_files)
        for idx, rel in enumerate(section_files, start=1):
            fname = Path(rel).name
            expected_prefix = f"{idx:02d}-"
            if not fname.startswith(expected_prefix):
                errors.append(
                    f"[Numérotation discontinue] {rel} (attendu préfixe {expected_prefix})"
                )
            txt = texts[rel]
            m = PARTIE_RE.search(txt)
            if m:
                got_idx, got_total = int(m.group(1)), int(m.group(2))
                if got_idx != idx or got_total != total:
                    warnings.append(
                        f"[En-tête partie X/N] {rel} indique 'partie {got_idx} sur {got_total}' "
                        f"au lieu de '{idx} sur {total}'"
                    )
            else:
                warnings.append(f"[En-tête manquant] {rel} n'indique pas 'partie X sur N'")

            # Vérifie lien vers suivant si pas le dernier
            if idx < total:
                next_name = Path(section_files[idx]).name
                if next_name not in txt:
                    warnings.append(f"[Navigation Suivant] {rel} ne pointe pas vers {next_name}")
            if idx > 1:
                prev_name = Path(section_files[idx - 2]).name
                if prev_name not in txt:
                    warnings.append(f"[Navigation Précédent] {rel} ne pointe pas vers {prev_name}")

            # 4. Avertissement médical
            if "avis médical" not in txt.lower():
                errors.append(f"[Avertissement médical absent] {rel}")

    # 3. Fichiers orphelins (hors racine/annexes générées)
    ignore_orphans = {"README.md", "CONTRIBUTING.md", "OUTILLAGE.md", "annexes/index-sources.md", "annexes/tableaux-donnees.md"}
    for rel in sorted(rel_set):
        if rel not in referenced and rel not in ignore_orphans:
            warnings.append(f"[Fichier orphelin] {rel} n'est lié par aucune autre fiche")

    # 6. Validation des CSV dans data/
    csv_stats: Dict[str, int] = {}
    sources = {}
    inventory = root / "data/sources_extraites.csv"
    if inventory.is_file():
        with inventory.open(encoding="utf-8", newline="") as stream:
            for entry in csv.DictReader(stream):
                for key in (entry["identifiant"], "PMID:" + entry["pmid"] if entry["pmid"] else ""):
                    if key:
                        sources.setdefault(key, set()).update(entry["fiches_citantes"].split(";"))
    for csv_rel, schema in CSV_SCHEMAS.items():
        csv_path = root / csv_rel
        if not csv_path.exists():
            errors.append(f"[CSV absent] {csv_rel}")
            continue
        with csv_path.open(encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames or []
            missing = [c for c in schema["required"] if c not in headers]
            if missing:
                errors.append(f"[CSV colonnes manquantes] {csv_rel} : {', '.join(missing)}")
                continue
            seen_pks: Set[str] = set()
            row_count = 0
            for line_no, row in enumerate(reader, start=2):
                row_count += 1
                if None in row or None in row.values():
                    errors.append(f"[CSV nombre de champs] {csv_rel}:{line_no}")
                    continue
                required = set(schema["required"]) - {"publication", "prepublication", "doi", "pmcid", "auteurs", "type_publication"}
                if csv_rel == "data/essais-cliniques.csv" and row["type_effectif"] == "NON_RENSEIGNE":
                    required.remove("effectif")
                    if row["effectif"] or not row["nct_ou_registre"].startswith("ISRCTN"):
                        errors.append(f"[Effectif incohérent] {csv_rel}:{line_no}")
                if blanks := sorted(k for k in required if not row[k].strip()):
                    errors.append(f"[CSV champs vides] {csv_rel}:{line_no} : {blanks}")
                pk_val = (row.get(schema["pk"]) or "").strip()
                if not pk_val:
                    errors.append(f"[CSV clé vide] {csv_rel}:{line_no} ({schema['pk']})")
                elif pk_val in seen_pks:
                    errors.append(f"[CSV doublon] {csv_rel}:{line_no} clé '{pk_val}'")
                else:
                    seen_pks.add(pk_val)

                for col, allowed in schema.get("enums", {}).items():
                    val = (row.get(col) or "").strip()
                    if val and val not in allowed:
                        errors.append(
                            f"[CSV valeur invalide] {csv_rel}:{line_no} {col}='{val}' "
                            f"(autorisés: {sorted(allowed)})"
                        )

                if csv_rel == "data/medicaments.csv":
                    for identifier in row["sources"].split(";"):
                        if identifier not in sources:
                            errors.append(f"[Source non citée] {pk_val} : {identifier}")
                if csv_rel == "data/essais-cliniques.csv":
                    if not re.fullmatch(r"(?:NCT|ISRCTN)\d{8}", pk_val) or not row["url"].endswith("/" + pk_val):
                        errors.append(f"[Registre incohérent] {csv_rel}:{line_no} : {pk_val}")
                    if row["type_effectif"] != "NON_RENSEIGNE" and not row["effectif"].isdigit():
                        errors.append(f"[Effectif invalide] {pk_val}")
                    if row["resultats_registre"] == "Article lié" and (
                        not pk_val.startswith("ISRCTN") or not row["publication"]
                    ):
                        errors.append(f"[Lien de résultats incohérent] {pk_val}")
                    if row["publication"] and row["publication"] == row["prepublication"]:
                        errors.append(f"[Article et prépublication identiques] {pk_val}")
                    for field in ("publication", "prepublication"):
                        if row[field] and not row[field].startswith("https://"):
                            errors.append(f"[Lien invalide] {pk_val} : {field}")
                ref_col = schema.get("file_ref_col")
                if ref_col:
                    refs = [r.strip() for r in (row.get(ref_col) or "").split(";") if r.strip()]
                    identifier = row.get("identifiant") or row.get("nct_ou_registre")
                    if not sources.get(identifier, set()).intersection(refs):
                        errors.append(f"[Référence absente des fiches liées] {pk_val} : {identifier}")
                    for r in refs:
                        if r not in rel_set:
                            errors.append(
                                f"[CSV fiche liée introuvable] {csv_rel}:{line_no} -> {r}"
                            )
            csv_stats[csv_rel] = row_count

    return {
        "stats": {
            "markdown_files": len(md_files),
            "external_links_occurrences": ext_url_count,
            "csv_rows": csv_stats,
        },
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit d'intégrité du dépôt de recherche.")
    parser.add_argument("--root", type=Path, default=ROOT, help="Racine du dépôt")
    parser.add_argument("--strict", action="store_true", help="Retourne un code erreur 1 si des erreurs existent")
    parser.add_argument("--json", type=Path, help="Exporte le rapport au format JSON")
    args = parser.parse_args()

    report = run_audit(args.root)
    s = report["stats"]
    print("=== Audit du dépôt ===")
    print(f"Fiches Markdown analysées : {s['markdown_files']}")
    print(f"Occurrences de liens externes : {s['external_links_occurrences']}")
    for k, v in s["csv_rows"].items():
        print(f"Lignes CSV ({k}) : {v}")
    print(f"Erreurs bloquantes : {len(report['errors'])}")
    print(f"Avertissements     : {len(report['warnings'])}")

    if report["errors"]:
        print("\n--- ERREURS ---")
        for e in report["errors"]:
            print(f"  [ERR]  {e}")
    if report["warnings"]:
        print("\n--- AVERTISSEMENTS ---")
        for w in report["warnings"]:
            print(f"  [WARN] {w}")

    if args.json:
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nRapport JSON écrit dans {args.json}")

    if args.strict and report["errors"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
