#!/usr/bin/env python3
"""Vérifie la sélection DAO orale. Seul --compare interroge les trois bases."""

import argparse
import csv
import json
import re
import sys
import time
from collections import Counter
from http.client import HTTPException
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
BASES = {"pubmed": "PubMed", "europe_pmc": "Europe PMC", "clinicaltrials": "ClinicalTrials.gov"}
FORMATS = {"pubmed": r"[1-9][0-9]*", "europe_pmc": r"[A-Z]*[1-9][0-9]*", "clinicaltrials": r"NCT[0-9]{8}"}
DECISIONS = ("directe", "série", "provocation", "indirecte", "exclue")


def read_table(path, columns):
    """Indexe les lignes par identifiant unique sans masquer les erreurs de saisie."""
    rows = {}
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t" if path.suffix == ".tsv" else ",", strict=True)
        header = reader.fieldnames or []
        if len(set(header)) != len(header) or not set(columns.split()).issubset(header):
            raise ValueError(f"{path.name} — colonnes manquantes ou en double")
        for row in reader:
            where = f"{path.name} ligne {reader.line_num}"
            if None in row or None in row.values():
                raise ValueError(f"{where} — nombre de champs incorrect")
            key = row["id"]
            if not key.strip() or key in rows:
                raise ValueError(f"{where} — identifiant vide ou en double {key!r}")
            if "motif" in row and not row["motif"].strip():
                raise ValueError(f"{where} — motif vide")
            rows[key] = row
    if not rows:
        raise ValueError(f"{path.name} — aucune ligne")
    return rows


def archive(root):
    review = root / "revue"
    queries = json.loads((review / "requetes-dao.json").read_text(encoding="utf-8"))
    if not isinstance(queries, dict) or queries.keys() != BASES.keys() or not all(
        isinstance(q, str) and q.strip() for q in queries.values()
    ):
        raise ValueError("requetes-dao.json — une requête non vide par base est attendue")
    studies = read_table(root / "data/etudes.csv", "id identifiant")
    selection = read_table(review / "selection-dao.tsv",
                           "id pubmed europe_pmc annee titre doi decision motif portee etude")
    trials = read_table(review / "registres-dao.tsv", "id origine dao_orale motif")
    ids = {base: set() for base in BASES}
    dois = set()
    counts = Counter()
    for key, row in selection.items():
        if (row["pubmed"], row["europe_pmc"]) not in {("1", "0"), ("0", "1"), ("1", "1")}:
            raise ValueError(f"{key} — indicateurs de provenance invalides")
        for base in ("pubmed", "europe_pmc"):
            if row[base] == "1":
                if not re.fullmatch(FORMATS[base], key):
                    raise ValueError(f"{key} — identifiant {BASES[base]} invalide")
                ids[base].add(key)
        if not re.fullmatch(r"[0-9]{4}", row["annee"]) or not row["titre"].strip() or not row["portee"].strip():
            raise ValueError(f"{key} — année, titre ou portée de lecture manquants ou invalides")
        doi = row["doi"].lower()
        if doi:
            if not re.fullmatch(r"10\.[0-9]{4,9}/\S+", doi) or doi in dois:
                raise ValueError(f"{key} — DOI invalide ou en double {doi!r}")
            dois.add(doi)
        decision = row["decision"]
        if decision not in DECISIONS:
            raise ValueError(f"{key} — décision inconnue {decision!r}")
        if decision != "exclue":
            study = studies.get(row["etude"])
            if not study or not re.fullmatch(FORMATS["pubmed"], key) or study["identifiant"] != f"PMID:{key}":
                raise ValueError(f"{key} — étude absente ou PMID discordant dans etudes.csv ({row['etude']})")
        elif row["etude"].strip():
            raise ValueError(f"{key} — étude associée à une notice exclue")
        counts[decision] += 1

    for key, row in trials.items():
        if not re.fullmatch(r"(?:NCT|ISRCTN)[0-9]{8}", key) or row["dao_orale"] not in ("0", "1"):
            raise ValueError(f"{key} — identifiant de registre ou indicateur dao_orale invalide")
        if row["origine"] == "requête":
            if not key.startswith("NCT"):
                raise ValueError(f"{key} — identifiant incompatible avec ClinicalTrials.gov")
            ids["clinicaltrials"].add(key)
        elif row["origine"] not in ("article", "dossier"):
            raise ValueError(f"{key} — origine de registre inconnue")

    print("Résultats archivés — " + ", ".join(f"{name} {len(ids[k])}" for k, name in BASES.items()))
    print(f"{len(selection)} notices distinctes — " + ", ".join(f"{k} {counts[k]}" for k in DECISIONS))
    oral = sum(row["dao_orale"] == "1" for row in trials.values())
    print(f"{len(trials)} registres dont {len(trials) - len(ids['clinicaltrials'])} hors requête — DAO orale {oral}")
    return queries, ids


def request(url, params):
    with urlopen(url + "?" + urlencode(params), timeout=45) as response:
        data = json.load(response)
    if not isinstance(data, dict) or "error" in data:
        raise ValueError("réponse API invalide")
    return data


def records(value):
    if not isinstance(value, list):
        raise ValueError("liste de résultats invalide")
    return value


def page(base, query, cursor):
    """Traduit chaque réponse en total annoncé, identifiants et curseur suivant."""
    if base == "pubmed":
        params = dict(term=query, db="pubmed", retmode="json", retmax=1000)
        if cursor:
            params["retstart"] = cursor
            time.sleep(0.4)  # Au plus trois requêtes par seconde sans clé NCBI.
        data = request("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi", params)["esearchresult"]
        if "ERROR" in data or "error" in data or data.get("errorlist", {}).get("fieldsnotfound"):
            raise ValueError("requête PubMed invalide")
        if not cursor:
            for group in ("errorlist", "warninglist"):
                for label, warnings in data.get(group, {}).items():
                    if warnings:
                        print(f"PubMed — {label} — {', '.join(warnings)}", file=sys.stderr)
        if not all(re.fullmatch(r"[0-9]+", str(data[k])) for k in ("count", "retstart", "retmax")):
            raise ValueError("compteurs PubMed invalides")
        total, items = int(data["count"]), records(data["idlist"])
        if total > 10000:
            raise ValueError("limite PubMed ESearch dépassée (10 000 résultats)")
        if int(data["retstart"]) != int(cursor or 0) or int(data["retmax"]) != len(items):
            raise ValueError("pagination PubMed incohérente")
        end = int(data["retstart"]) + len(items)
        return total, items, str(end) if end < total else None
    if base == "europe_pmc":
        params = dict(query=query, format="json", pageSize=1000, resultType="lite")
        if cursor:
            params["cursorMark"] = cursor
        data = request("https://www.ebi.ac.uk/europepmc/webservices/rest/search", params)
        items = [r["id"] for r in records(data["resultList"]["result"])]
        return data["hitCount"], items, data.get("nextCursorMark")
    params = {"query.term": query, "pageSize": 100, "countTotal": "true"}
    if cursor:
        params["pageToken"] = cursor
    data = request("https://clinicaltrials.gov/api/v2/studies", params)
    items = [r["protocolSection"]["identificationModule"]["nctId"] for r in records(data["studies"])]
    return data["totalCount"], items, data.get("nextPageToken")


def collect(base, query):
    ids, cursors = set(), set()
    cursor = expected = None
    while True:
        total, items, cursor = page(base, query, cursor)
        if type(total) is not int or total < 0 or (expected is not None and total != expected):
            raise ValueError("total invalide ou variable entre les pages")
        expected = total
        if not all(isinstance(key, str) and re.fullmatch(FORMATS[base], key) for key in items):
            raise ValueError("identifiants invalides")
        if len(set(items)) != len(items) or ids.intersection(items):
            raise ValueError("identifiants en double")
        ids.update(items)
        if len(ids) == total and not (base == "clinicaltrials" and cursor):
            return ids
        if len(ids) >= total or not items or not isinstance(cursor, str) or not cursor or cursor in cursors:
            raise ValueError(f"pagination incohérente ou incomplète ({len(ids)} sur {total})")
        cursors.add(cursor)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--compare", action="store_true", help="Relancer les requêtes et afficher les écarts")
    args = parser.parse_args(argv)
    try:
        queries, saved = archive(ROOT)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"[ERREUR] {exc}", file=sys.stderr)
        return 1
    if not args.compare:
        return 0

    code = 0
    for base, name in BASES.items():
        try:
            current = collect(base, queries[base])
        except (OSError, HTTPException, KeyError, TypeError, ValueError, AttributeError) as exc:
            print(f"[ERREUR] {name} — comparaison impossible ({exc})", file=sys.stderr)
            code = 1
            continue
        added = ", ".join(sorted(current - saved[base])) or "aucun"
        removed = ", ".join(sorted(saved[base] - current)) or "aucun"
        print(f"{name} — résultats en ligne {len(current)} — ajoutés {added} — sortis {removed}")
    return code


if __name__ == "__main__":
    sys.exit(main())
