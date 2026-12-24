#!/usr/bin/env python3
"""Interroge l'API officielle ClinicalTrials.gov v2 pour surveiller les essais NCT suivis.

Compare en direct le statut, la date de fin estimée et la publication des résultats
de chaque NCT présent dans data/essais-cliniques.csv.

Usage :
    python3 scripts/check_trials.py
    python3 scripts/check_trials.py --update
    python3 scripts/check_trials.py --markdown-diff diff-essais.md
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API_TEMPLATE = "https://clinicaltrials.gov/api/v2/studies/{nct}"


def fetch_nct(nct: str, timeout: int = 15) -> dict | None:
    req = urllib.request.Request(
        API_TEMPLATE.format(nct=nct),
        headers={"User-Agent": "histamine-research-database-watcher/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(f"  [WARN] {nct} : HTTP {e.code}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"  [WARN] {nct} : erreur réseau ({e})", file=sys.stderr)
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Surveille les essais NCT via ClinicalTrials.gov API v2.")
    parser.add_argument("--csv", type=Path, default=ROOT / "data" / "essais-cliniques.csv")
    parser.add_argument("--update", action="store_true", help="Met à jour data/essais-cliniques.csv sur place")
    parser.add_argument("--markdown-diff", type=Path, help="Écrit un résumé Markdown des changements détectés")
    args = parser.parse_args()

    with args.csv.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        rows = list(reader)

    today = dt.date.today().isoformat()
    changes: list[dict] = []

    for row in rows:
        reg = row["nct_ou_registre"].strip()
        if not reg.startswith("NCT"):
            continue
        data = fetch_nct(reg)
        time.sleep(0.3)
        if not data:
            continue

        proto = data.get("protocolSection", {})
        status_mod = proto.get("statusModule", {})
        live_status = status_mod.get("overallStatus", "")
        live_comp = (
            status_mod.get("primaryCompletionDateStruct", {}).get("date")
            or status_mod.get("completionDateStruct", {}).get("date")
            or ""
        )
        has_results = bool(data.get("hasResults"))
        last_posted = status_mod.get("lastUpdatePostDateStruct", {}).get("date", "")

        diffs = []
        if live_status and live_status != row["statut"]:
            diffs.append(f"statut : `{row['statut']}` → `{live_status}`")
            if args.update:
                row["statut"] = live_status
        if live_comp and live_comp != row["date_fin_estimee"]:
            diffs.append(f"fin estimée : `{row['date_fin_estimee'] or '—'}` → `{live_comp}`")
            if args.update:
                row["date_fin_estimee"] = live_comp
        if has_results and not row["resultats_publies"].lower().startswith("oui"):
            diffs.append("résultats postés sur ClinicalTrials.gov (`hasResults = true`)")
            if args.update:
                row["resultats_publies"] = "Oui (postés sur ClinicalTrials.gov)"

        if args.update:
            row["derniere_verification"] = today

        if diffs:
            changes.append({
                "nct": reg,
                "titre": row["titre_court"],
                "last_posted": last_posted,
                "diffs": diffs,
            })
            print(f"[CHANGEMENT] {reg} ({row['titre_court']}) : " + " ; ".join(diffs))
        else:
            print(f"[OK] {reg} : {live_status} (maj registre : {last_posted})")

    if args.update:
        with args.csv.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(rows)
        print(f"\nFichier {args.csv} mis à jour ({today}).")

    if args.markdown_diff:
        if changes:
            md = [
                f"## Changements détectés sur ClinicalTrials.gov ({today})",
                "",
            ]
            for c in changes:
                md.append(f"- **[{c['nct']}](https://clinicaltrials.gov/study/{c['nct']})** — {c['titre']} (maj registre {c['last_posted']})")
                for d in c["diffs"]:
                    md.append(f"  - {d}")
            args.markdown_diff.write_text("\n".join(md) + "\n", encoding="utf-8")
        else:
            args.markdown_diff.write_text("", encoding="utf-8")

    return 0


if __name__ == "__main__":
    sys.exit(main())
