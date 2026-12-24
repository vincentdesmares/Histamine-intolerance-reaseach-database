#!/usr/bin/env python3
"""Compare les fiches NCT du CSV au registre ClinicalTrials.gov (API v2).

`--update` actualise uniquement les champs du registre et la date de consultation,
si et seulement si toutes les fiches NCT ont pu être vérifiées. La recherche de
publications et la consultation des autres registres restent manuelles.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API_TEMPLATE = "https://clinicaltrials.gov/api/v2/studies/{nct}"
TRIAL_STATUSES = frozenset({
    "RECRUITING", "NOT_YET_RECRUITING", "ACTIVE_NOT_RECRUITING", "COMPLETED",
    "TERMINATED", "WITHDRAWN", "SUSPENDED", "UNKNOWN", "ENROLLING_BY_INVITATION",
})
FIELDS = {
    "statut": "statut",
    "effectif": "effectif",
    "type_effectif": "type d’effectif",
    "date_fin": "fin de l’étude",
    "type_fin": "type de date de fin",
    "resultats_registre": "résultats déposés sur ClinicalTrials.gov",
}


def fetch_nct(nct: str, timeout: int = 15) -> dict:
    req = urllib.request.Request(
        API_TEMPLATE.format(nct=nct),
        headers={"User-Agent": "histamine-research-database-watcher/2.0"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def registry_fields(nct: str, data: dict) -> dict[str, str]:
    """Distingue la fin de l'étude de la collecte du critère principal."""
    proto = data["protocolSection"]
    if proto["identificationModule"]["nctId"] != nct:
        raise ValueError("identifiant différent de celui demandé")

    status = proto["statusModule"]
    completion = status["completionDateStruct"]
    enrollment = proto["designModule"]["enrollmentInfo"]
    if status["overallStatus"] not in TRIAL_STATUSES:
        raise ValueError("statut invalide")
    if type(data["hasResults"]) is not bool:
        raise ValueError("indicateur hasResults invalide")
    if type(enrollment["count"]) is not int or enrollment["count"] < 0:
        raise ValueError("effectif invalide")
    for item in (enrollment, completion):
        if item["type"] not in ("ESTIMATED", "ACTUAL"):
            raise ValueError("type d’effectif ou de date inconnu")
    date = completion["date"]
    if not re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", date):
        raise ValueError("date de fin invalide")
    dt.date.fromisoformat(date + "-01" if len(date) == 7 else date)

    return {
        "statut": status["overallStatus"],
        "effectif": str(enrollment["count"]),
        "type_effectif": enrollment["type"],
        "date_fin": date,
        "type_fin": completion["type"],
        "resultats_registre": "Oui" if data["hasResults"] else "Non",
    }


def save_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    # Ne pas tronquer la base si l'écriture échoue.
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        temp = Path(tmp) / path.name
        with temp.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        temp.chmod(path.stat().st_mode)
        temp.replace(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Surveille les essais NCT via ClinicalTrials.gov API v2.")
    parser.add_argument("--csv", type=Path, default=ROOT / "data" / "essais-cliniques.csv")
    parser.add_argument("--update", action="store_true", help="Actualise le CSV si la veille est complète")
    parser.add_argument("--markdown-diff", type=Path, help="Écrit un résumé Markdown des changements détectés")
    args = parser.parse_args(argv)
    if args.markdown_diff and args.markdown_diff.resolve() == args.csv.resolve():
        parser.error("le rapport et le CSV doivent être deux fichiers différents")

    with args.csv.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        rows = list(reader)
    required = {*FIELDS, "nct_ou_registre", "titre_court", "derniere_verification"}
    if not required.issubset(fieldnames):
        parser.error("colonnes absentes du CSV : " + ", ".join(sorted(required.difference(fieldnames))))
    if any(None in row or None in row.values() for row in rows):
        parser.error("ligne CSV avec un nombre de champs incorrect")

    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    changes = []
    errors = []
    checked = 0

    for row in rows:
        nct = row["nct_ou_registre"].strip()
        if re.fullmatch(r"ISRCTN\d{8}", nct):
            continue
        if not re.fullmatch(r"NCT\d{8}", nct):
            errors.append(f"{nct} — identifiant non reconnu")
            continue
        try:
            time.sleep(0.3)
            live = registry_fields(nct, fetch_nct(nct))
        except (OSError, KeyError, TypeError, ValueError) as exc:
            errors.append(f"{nct} — consultation impossible ou réponse invalide ({exc})")
            continue
        checked += 1
        diffs = [
            f"{FIELDS[key]} : `{row[key] or '—'}` → `{value}`"
            for key, value in live.items() if value != row[key]
        ]
        if diffs:
            print(f"[CHANGEMENT] {nct} — " + " / ".join(diffs))
            changes.append(f"- **[{nct}](https://clinicaltrials.gov/study/{nct})** — {row['titre_court']}")
            changes.extend(f"  - {diff}" for diff in diffs)
        else:
            print(f"[OK] {nct} — {live['statut']}")
        if args.update:
            row.update(live, derniere_verification=today)

    if not checked and not errors:
        errors.append("aucune fiche NCT à vérifier")
    for error in errors:
        print(f"[ERREUR] {error}", file=sys.stderr)
    print(f"{checked} fiche(s) NCT vérifiée(s), {len(errors)} erreur(s).")
    if args.markdown_diff:
        report = ""
        if changes:
            report = f"## Changements détectés sur ClinicalTrials.gov ({today})\n\n"
            if errors:
                report += "**Veille incomplète.** Consulter le journal avant toute mise à jour.\n\n"
            report += "\n".join(changes) + "\n"
        args.markdown_diff.write_text(report, encoding="utf-8")

    if errors:
        print("Veille incomplète. Le CSV est inchangé.", file=sys.stderr)
        return 1
    if args.update:
        save_csv(args.csv, fieldnames, rows)
        print(f"Fichier {args.csv} mis à jour ({today}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
