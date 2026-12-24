"""Actualise les métadonnées bibliographiques des PMID cités (NCBI E-utilities)."""

import csv
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("pmid", "pmcid", "doi", "annee", "revue", "titre", "auteurs", "type_publication")


def fetch(endpoint, database, ids):
    for start in range(0, len(ids), 40):
        params = urlencode(dict(db=database, id=",".join(ids[start:start+40]), retmode="xml"))
        url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/{endpoint}.fcgi?{params}"
        time.sleep(0.5)
        with urlopen(url, timeout=60) as response:
            yield ET.parse(response).getroot()


def content(node):
    return " ".join("".join(node.itertext()).split()) if node is not None else ""


def citation(record):
    article = record.find("MedlineCitation/Article")
    authors = []
    for author in article.findall("AuthorList/Author"):
        group = author.findtext("CollectiveName")
        if group:
            authors.append("{" + group + "}")
        else:
            authors.append(", ".join(filter(None, (author.findtext("LastName"),
                                                   author.findtext("Initials")))))
    date = article.findtext("Journal/JournalIssue/PubDate/Year") or article.findtext("Journal/JournalIssue/PubDate/MedlineDate", "")
    year = re.search(r"\b(?:19|20)\d{2}", date)
    ids = {i.get("IdType"): i.text for i in record.findall("PubmedData/ArticleIdList/ArticleId")}
    return dict(pmid=record.findtext("MedlineCitation/PMID"), pmcid=ids.get("pmc", ""),
                doi=ids.get("doi", ""), annee=year[0] if year else article.findtext("ArticleDate/Year", ""),
                revue=article.findtext("Journal/Title"), titre=content(article.find("ArticleTitle")),
                auteurs=" and ".join(authors),
                type_publication=" | ".join(content(t) for t in article.findall("PublicationTypeList/PublicationType")))


def refresh(root=ROOT):
    with (root / "data/sources_extraites.csv").open(encoding="utf-8") as f:
        ids = {r["identifiant"] for r in csv.DictReader(f)}
    pmids = {i[5:] for i in ids if i.startswith("PMID:")}
    pmcs = sorted(i[3:] for i in ids if re.fullmatch(r"PMC\d+", i))
    resolved = set()
    for batch in fetch("esummary", "pmc", pmcs):
        for doc in batch.findall("DocSum"):
            resolved.add(doc.findtext("Id"))
            pmid = doc.findtext('.//Item[@Name="pmid"]')
            if pmid:
                pmids.add(pmid)
    if resolved != set(pmcs):
        raise ValueError(f"Réponse PMC incomplète. Identifiants manquants : {sorted(set(pmcs) - resolved)}")
    rows = {}
    for batch in fetch("efetch", "pubmed", sorted(pmids)):
        for article in batch.findall("PubmedArticle"):
            row = citation(article)
            rows[row["pmid"]] = row
    if not pmids or set(rows) != pmids or not all(r["titre"] for r in rows.values()):
        raise ValueError(f"Réponse PubMed incomplète. PMID manquants : {sorted(pmids - rows.keys())}")
    path = root / "data/pubmed.csv"
    with path.with_suffix(".tmp").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows[k] for k in sorted(rows, key=int))
    path.with_suffix(".tmp").replace(path)
    print(f"{len(rows)} notices PubMed. Relancer make all pour mettre à jour les annexes.")


if __name__ == "__main__":
    refresh()
