#!/usr/bin/env python3
"""Vérifie le tri des référentiels. Seul --compare relance les requêtes, sans écriture."""

import argparse
import csv
import json
import re
import sys
from datetime import date
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError

if __package__:
    from . import parcours, recherche_dao as api, veille
else:
    import parcours
    import recherche_dao as api
    import veille

ROOT = Path(__file__).resolve().parents[1]
PORTEES = {"BioC", "PMC HTML", "registre", "résumé", "texte", "titre", "extrait", "références"}
DECISIONS = {"fiche", "homonyme", "hors-champ", "incertain", "liste", "non-repéré",
             "retrait", "site", "traduction", "technique", "mention"}
FORMATS = {
    "pubmed": r"PMID:[1-9][0-9]*",
    "europe_pmc": r"(?:PMID:|PMC|PPR)[1-9][0-9]*",
    "clinicaltrials": api.FORMATS["clinicaltrials"],
    "openalex": r"W[1-9][0-9]*",
}


def archive(root):
    review = root / "revue"
    manifest = json.loads((review / "requetes-referentiels.json").read_text(encoding="utf-8"))
    date.fromisoformat(manifest["date"])
    queries = manifest["requetes"]
    required = {"PM": "pubmed", "EP": "europe_pmc", "CT": "clinicaltrials"}
    if not isinstance(queries, dict) or not required.keys() < queries.keys():
        raise ValueError("Requêtes manquantes pour les quatre bases")
    for code, q in queries.items():
        base = "openalex" if re.fullmatch(r"OA[0-9]+", code) else required.get(code)
        if not base or q["base"] != base or not isinstance(q["requete"], str) or not q["requete"].strip():
            raise ValueError(f"{code} — base ou requête invalide")
        if type(q["n"]) is not int or q["n"] < 0:
            raise ValueError(f"{code} — effectif invalide")

    rows = api.read_table(review / "tri-referentiels.tsv",
                          "id pmcid doi openalex origines portee decision motif titre")
    ids = {code: set() for code in queries}
    seen, ep_aliases = set(), set()
    for key, row in rows.items():
        if row["portee"] not in PORTEES or row["decision"] not in DECISIONS or not row["titre"].strip():
            raise ValueError(f"{key} — portée, décision ou titre invalide")
        origins = row["origines"].split(",")
        if len(set(origins)) != len(origins) or not set(origins) <= queries.keys():
            raise ValueError(f"{key} — origine inconnue ou répétée")
        bases = {queries[code]["base"] for code in origins}
        if "clinicaltrials" in bases and (len(bases) != 1 or row["pmcid"]):
            raise ValueError(f"{key} — fiche de registre confondue avec une publication")
        oa = row["openalex"]
        if bool(oa) != ("openalex" in bases) or (bases == {"openalex"} and key != oa):
            raise ValueError(f"{key} — identifiant OpenAlex discordant")
        for code in origins:
            base = queries[code]["base"]
            identifier = oa if base == "openalex" else key
            if not re.fullmatch(FORMATS[base], identifier):
                raise ValueError(f"{key} — identifiant invalide pour {code}")
            ids[code].add(identifier)

        pmcid, doi = row["pmcid"], row["doi"].lower()
        if (pmcid and not re.fullmatch(r"PMC[1-9][0-9]*", pmcid)) or (key.startswith("PMC") and key != pmcid):
            raise ValueError(f"{key} — PMCID invalide ou discordant")
        if doi and not re.fullmatch(r"10\.[0-9]{4,9}/\S+", doi):
            raise ValueError(f"{key} — DOI invalide")
        if pmcid and key.startswith("PMID:") and "EP" in origins:
            ep_aliases.add(pmcid)
        aliases = {key, pmcid, doi, oa} - {""}
        if seen & aliases:
            raise ValueError(f"{key} — identifiant en double {sorted(seen & aliases)}")
        seen.update(aliases)

    # Europe PMC peut renvoyer séparément les fiches MED et PMC du même article.
    extra = queries["EP"].get("aliases", [])
    if not isinstance(extra, list) or len(set(extra)) != len(extra) or not set(extra) <= ep_aliases:
        raise ValueError("EP — PMCID supplémentaire inconnu ou répété")
    ids["EP"].update(extra)
    for code, results in ids.items():
        if len(results) != queries[code]["n"]:
            raise ValueError(f"{code} — {len(results)} identifiants pour {queries[code]['n']} attendus")
    print(f"{len(rows)} notices distinctes au {manifest['date']} — " +
          ", ".join(f"{code} {len(results)}" for code, results in ids.items()))
    return queries, ids


def journal(root):
    """Les accès complémentaires peuvent recouper le tri des quatre bases."""
    path = root / "revue/journal-international.tsv"
    catalog = json.loads((root / "data/referentiels.json").read_text(encoding="utf-8"))
    urls = {item["url"] for item in catalog}
    fields = "zone base langue requete url statut bilan"
    seen, retained = set(), set()
    with path.open(encoding="utf-8", newline="") as stream:
        table = csv.DictReader(stream, delimiter="\t", strict=True)
        if table.fieldnames != fields.split():
            raise ValueError(f"{path.name} — colonnes inattendues")
        for row in table:
            label = f"{path.name} ligne {table.line_num}"
            if None in row:
                raise ValueError(f"{label} — colonne en trop")
            parcours.text_fields(row, fields, label)
            url, status = row["url"], row["statut"]
            parcours.check_source(url, label)
            if status not in {"consulté", "retenu", "écarté", "inaccessible", "partiel"}:
                raise ValueError(f"{label} — statut inconnu")
            if url in seen:
                raise ValueError(f"{label} — accès répété")
            seen.add(url)
            if status == "retenu":
                if url not in urls:
                    raise ValueError(f"{label} — document absent du répertoire")
                retained.add(url)
    if not retained:
        raise ValueError(f"{path.name} — aucun document retenu")
    print(f"{len(seen)} accès complémentaires, {len(retained)} documents retenus")


def collect(base, query):
    if base == "europe_pmc":
        return {r["id"] for r in veille.collect(base, query)}
    if base == "pubmed":
        return {"PMID:" + key for key in api.collect(base, query)}
    if base == "clinicaltrials":
        return api.collect(base, query)

    ids, expected, page = set(), None, 1
    while True:
        params = dict(search=query, per_page=200, select="id", page=page)
        data = api.request("https://api.openalex.org/works", params)
        meta = data["meta"]
        total = meta["count"]
        if type(total) is not int or total < 0 or (expected is not None and total != expected):
            raise ValueError("OpenAlex — total invalide ou variable")
        expected = total
        items = api.records(data["results"])
        if meta["page"] != page or len(items) != min(200, total - len(ids)):
            raise ValueError("OpenAlex — pagination incohérente ou incomplète")
        for item in items:
            match = re.fullmatch(r"https://openalex\.org/(W[1-9][0-9]*)", item["id"])
            if not match or match[1] in ids:
                raise ValueError("OpenAlex — identifiant invalide ou en double")
            ids.add(match[1])
        if len(ids) == total:
            return ids
        page += 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--compare", action="store_true", help="Afficher les écarts par requête")
    args = parser.parse_args(argv)
    try:
        queries, saved = archive(ROOT)
        journal(ROOT)
    except (OSError, ValueError, csv.Error, KeyError, TypeError, AttributeError) as exc:
        print(f"[ERREUR] {exc}", file=sys.stderr)
        return 1
    if not args.compare:
        return 0

    status = 0
    limited = set()
    for code, q in queries.items():
        if q["base"] in limited:
            print(f"[ERREUR] {code} — comparaison suspendue après HTTP 429", file=sys.stderr)
            continue
        try:
            current = collect(q["base"], q["requete"])
        except (OSError, HTTPException, KeyError, TypeError, ValueError, AttributeError) as exc:
            if isinstance(exc, HTTPError) and exc.code == 429:
                limited.add(q["base"])
            print(f"[ERREUR] {code} — comparaison impossible ({exc})", file=sys.stderr)
            status = 1
            continue
        added = ", ".join(sorted(current - saved[code])) or "aucun"
        removed = ", ".join(sorted(saved[code] - current)) or "aucun"
        print(f"{code} — résultats en ligne {len(current)} — ajoutés {added} — sortis {removed}")
    return status


if __name__ == "__main__":
    sys.exit(main())
