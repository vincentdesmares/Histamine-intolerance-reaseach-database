"""Contrôle hors ligne du relevé de veille. --collecte crée une proposition hors dépôt."""

import argparse
import csv
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone
from http.client import HTTPException
from pathlib import Path

if __package__:
    from . import pubmed, recherche_dao as api
else:
    import pubmed
    import recherche_dao as api

ROOT = Path(__file__).resolve().parents[1]
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
TRIALS = "https://clinicaltrials.gov/api/v2/studies"


def url(identifier):
    if re.fullmatch(r"PMID:[1-9][0-9]*", identifier):
        return f"https://pubmed.ncbi.nlm.nih.gov/{identifier[5:]}/"
    if re.fullmatch(r"NCT[0-9]{8}", identifier):
        return f"https://clinicaltrials.gov/study/{identifier}"
    if re.fullmatch(r"(?:PMC|PPR)[1-9][0-9]*", identifier):
        return f"https://europepmc.org/article/{identifier[:3]}/{identifier}"
    raise ValueError(f"Identifiant de veille invalide {identifier!r}")


def notice(base, identifier, title, year="", doi="", pmcid=""):
    title = " ".join(re.sub(r"<[^>]*>", "", html.unescape(title)).split())
    doi = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", doi.strip().lower())
    if not title or (base == "clinicaltrials") != identifier.startswith("NCT"):
        raise ValueError(f"{base} — identifiant ou titre invalide")
    return dict(id=identifier, url=url(identifier), titre=title, annee=year[:4],
                doi=doi, pmcid=pmcid, origines=[api.BASES[base]])


def medline(query):
    ids = api.collect("pubmed", query)
    rows = []
    for batch in pubmed.fetch("efetch", "pubmed", sorted(ids)):
        for article in batch.findall("PubmedArticle"):
            r = pubmed.citation(article)
            rows.append(notice("pubmed", "PMID:" + r["pmid"], r["titre"], r["annee"],
                               r["doi"], r["pmcid"]))
    if len(rows) != len(ids) or {r["id"][5:] for r in rows} != ids:
        raise ValueError("PubMed — métadonnées manquantes ou en double")
    return rows


def page(base, query, cursor):
    if base == "europe_pmc":
        data = api.request(EPMC, dict(query=query, cursorMark=cursor or "*",
                                     pageSize=100, resultType="lite", format="json"))
        rows = []
        for r in api.records(data["resultList"]["result"]):
            if r["source"] not in {"MED", "PPR", "PMC"}:
                raise ValueError("Europe PMC — collection inattendue")
            if r["source"] != "MED" and not r["id"].startswith(r["source"]):
                raise ValueError("Europe PMC — collection et identifiant discordants")
            key = "PMID:" + r["id"] if r["source"] == "MED" else r["id"]
            rows.append(notice(base, key, r["title"], r.get("pubYear") or r.get("firstPublicationDate", ""),
                               r.get("doi", ""), r.get("pmcid", "")))
        return data["hitCount"], rows, data.get("nextCursorMark")

    params = {"query.term": query, "pageSize": 100, "countTotal": "true",
              "fields": "NCTId,BriefTitle,StudyFirstPostDate"}
    if cursor:
        params["pageToken"] = cursor
    data = api.request(TRIALS, params)
    rows = []
    for r in api.records(data["studies"]):
        study = r["protocolSection"]
        meta = study["identificationModule"]
        posted = study["statusModule"]["studyFirstPostDateStruct"]["date"]
        rows.append(notice(base, meta["nctId"], meta["briefTitle"], posted))
    return data["totalCount"], rows, data.get("nextPageToken")


def collect(base, query):
    if base == "pubmed":
        return medline(query)
    rows, seen = {}, set()
    expected = cursor = None
    while True:
        total, items, cursor = page(base, query, cursor)
        if type(total) is not int or total < 0 or (expected is not None and total != expected):
            raise ValueError(f"{base} — total invalide ou variable")
        expected = total
        for item in items:
            if item["id"] in rows:
                raise ValueError(f"{base} — doublon de pagination")
            rows[item["id"]] = item
        # Europe PMC peut renvoyer un curseur même sur sa dernière page.
        if len(rows) == total and (base == "europe_pmc" or not cursor):
            return list(rows.values())
        if len(rows) >= total or not items or not cursor or cursor in seen:
            raise ValueError(f"{base} — collecte incomplète ou pagination incohérente")
        seen.add(cursor)


def aliases(row):
    return {row["id"], row.get("pmcid", ""), row.get("doi", "").lower()} - {""}


def known(root):
    keys = set()
    with (root / "data/pubmed.csv").open(encoding="utf-8", newline="") as stream:
        for r in csv.DictReader(stream):
            keys.update(("PMID:" + r["pmid"], r["pmcid"], r["doi"].lower()))
    with (root / "data/essais-cliniques.csv").open(encoding="utf-8", newline="") as stream:
        keys.update(r["nct_ou_registre"] for r in csv.DictReader(stream))
    # Certains DOI, notamment ceux des prépublications, n'ont pas de PMID.
    with (root / "data/sources_extraites.csv").open(encoding="utf-8", newline="") as stream:
        for r in csv.DictReader(stream):
            identifier = r["identifiant"]
            if identifier.startswith("DOI:"):
                keys.add(identifier[4:].lower())
    return keys - {""}


def deduplicate(rows):
    # PubMed passe en premier. Une ligne MED et une ligne PMC peuvent décrire le même article.
    merged, index = {}, {}
    for row in rows:
        keys = aliases(row)
        related = {index[k] for k in keys if k in index}
        if not related:
            merged[row["id"]] = row.copy()
        if len(related) > 1:
            raise ValueError(f"Rapprochement ambigu de plusieurs notices pour {row['id']}")
        key = next(iter(related), row["id"])
        target = merged[key]
        for field in ("doi", "pmcid"):
            if row[field] and target[field] and row[field] != target[field]:
                raise ValueError(f"Métadonnées discordantes pour {key} et {row['id']}")
            target[field] = target[field] or row[field]
        target["origines"] = list(dict.fromkeys(target["origines"] + row["origines"]))
        for alias in keys:
            index[alias] = key
    return list(merged.values())


def snapshot(queries, catalogued):
    counts, records = {}, []
    for base in api.BASES:
        try:
            items = collect(base, queries[base])
        except (OSError, ValueError, TypeError, KeyError, AttributeError, HTTPException, ET.ParseError) as exc:
            raise ValueError(f"{api.BASES[base]} — {exc}") from exc
        counts[base] = len(items)
        records.extend(items)
    unique = deduplicate(records)
    candidates = [r for r in unique if aliases(r).isdisjoint(catalogued)]
    candidates.sort(key=lambda r: (-int(r["annee"] or 0), r["titre"].casefold(), r["id"]))
    return dict(date=datetime.now(timezone.utc).date().isoformat(), requetes=queries,
                totaux=counts, distincts=len(unique), connus=len(unique)-len(candidates),
                candidats=candidates)


def validate(data):
    date.fromisoformat(data["date"])
    counts = data["totaux"]
    candidates = api.records(data["candidats"])
    if counts.keys() != api.BASES.keys() or data["requetes"].keys() != counts.keys():
        raise ValueError("Jeu de bases incomplet")
    if not all(type(n) is int and n >= 0 for n in [*counts.values(), data["distincts"], data["connus"]]):
        raise ValueError("Compteurs de veille invalides")
    if data["connus"] + len(candidates) != data["distincts"] or data["distincts"] > sum(counts.values()):
        raise ValueError("Totaux de veille incohérents")
    seen = set()
    for r in candidates:
        origins = api.records(r["origines"])
        if (r["url"] != url(r["id"]) or not r["titre"].strip() or not origins
                or len(set(origins)) != len(origins) or not set(origins) <= set(api.BASES.values())
                or (api.BASES["clinicaltrials"] in origins) != r["id"].startswith("NCT")
                or not re.fullmatch(r"(?:[0-9]{4})?", r["annee"]) or seen.intersection(aliases(r))):
            raise ValueError(f"Notice invalide ou en double pour {r['id']}")
        seen.update(aliases(r))


def report(current, previous):
    seen = {key for row in previous["candidats"] for key in aliases(row)}
    fresh = [r for r in current["candidats"] if aliases(r).isdisjoint(seen)]
    lines = ["## Veille du " + current["date"], "",
             "Sélection automatique. Aucune conclusion clinique avant relecture.", ""]
    if current["requetes"] != previous["requetes"]:
        lines += ["**Requêtes modifiées.** Les décomptes ne sont plus directement comparables.", ""]
    for base, label in api.BASES.items():
        lines.append(f"- {label} — {current['totaux'][base]} notices")
    lines += ["", f"{current['distincts']} références distinctes, {current['connus']} déjà en base.",
              f"{len(fresh)} pistes absentes du relevé du {previous['date']} et des CSV.", "",
              "Le JSON contient toutes les pistes. Les retraits et modifications à identifiant constant "
              "ne sont pas classés comme nouveautés.", ""]
    for r in fresh:
        title = r["titre"].replace("`", "'")
        lines.append(f"- [{r['id']}]({r['url']}) · {', '.join(r['origines'])} · `{title}`")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--collecte", type=Path, help="Fichier JSON à relire, hors du dépôt")
    parser.add_argument("--rapport", type=Path, help="Fichier Markdown du bilan, hors du dépôt")
    args = parser.parse_args(argv)
    if args.rapport and not args.collecte:
        parser.error("--rapport nécessite --collecte")
    paths = [p.resolve() for p in (args.collecte, args.rapport) if p]
    if len(set(paths)) != len(paths) or any(p.is_relative_to(ROOT) for p in paths):
        parser.error("Indiquer des destinations distinctes hors du dépôt")
    try:
        queries = json.loads((ROOT / "revue/requetes-veille.json").read_text(encoding="utf-8"))
        if queries.keys() != api.BASES.keys() or not all(q.strip() for q in queries.values()):
            raise ValueError("Requêtes invalides")
        saved = json.loads((ROOT / "data/veille.json").read_text(encoding="utf-8"))
        validate(saved)
        if not args.collecte:
            if queries != saved["requetes"]:
                raise ValueError("Les requêtes diffèrent du relevé. Relancer la veille et relire le résultat.")
            print(f"Relevé de veille du {saved['date']} vérifié, {len(saved['candidats'])} pistes.")
            return 0
        data = snapshot(queries, known(ROOT))
        validate(data)
        summary = report(data, saved)
        args.collecte.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if args.rapport:
            args.rapport.write_text(summary, encoding="utf-8")
        else:
            print(summary)
        return 0
    except (OSError, ValueError, TypeError, KeyError, AttributeError, csv.Error) as exc:
        print(f"Veille incomplète. {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
