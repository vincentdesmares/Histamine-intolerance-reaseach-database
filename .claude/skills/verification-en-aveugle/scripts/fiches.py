#!/usr/bin/env python3
"""Tire un échantillon d'affirmations et prépare les fiches de vérification aveugle.

Deux passes sortent d'ici, et elles ne cachent pas la même chose :

- passe A, « chiffres masqués » : le vérificateur voit la phrase avec chaque
  valeur remplacée par [?1], [?2]… et la source. Il ne peut pas se caler sur le
  chiffre attendu, donc il le cherche vraiment.
- passe B, « source seule » : le vérificateur ne voit que la source et une
  question neutre. Il ne sait ni ce que le dossier en a tiré, ni dans quel sens.
  C'est la passe qui attrape la surinterprétation, pas l'erreur de chiffre.

    python3 -I .../fiches.py --registre revue/registre.tsv --graine 2026-12-23 \\
        --sortie revue/verification/2026-12-23

Le tirage est reproductible : même graine, même échantillon.
"""

import argparse
import csv
import hashlib
import json
import os
import random
import re
import sys
import time
import urllib.parse
import urllib.request

# Combien d'affirmations par strate. La strate 1 porte les décisions cliniques :
# elle passe en entier, elle n'est pas échantillonnée.
QUOTAS = {"1-decision": None, "2-synthese": 20, "3-mecanisme": 12, "4-methode": 4}

PMID = re.compile(r"pubmed\.ncbi\.nlm\.nih\.gov/(\d+)")
PMCID = re.compile(r"pmc\.ncbi\.nlm\.nih\.gov/articles/(PMC\d+)")
VALEUR = re.compile(
    r"\d[\d \u00a0\u202f.,]*\s*(?:%|mg/kg|mg/L|mg|ng/mL|U/mL|µg|g/L|h\b|ans?\b|semaines?\b|jours?\b|mois\b)?"
)


def masquer(phrase: str):
    """Remplace chaque valeur chiffrée par [?n]. Rend la phrase et les valeurs.

    Ce qui n'est pas masqué : les années, et les chiffres collés à un sigle
    (ISRCTN64888465, NCT07934953, TPSAB1, H2, AOC1). Masquer un identifiant
    rendrait la source introuvable pour le vérificateur, donc la fiche inutile.
    """
    phrase = re.sub(r"\[([^\]]{1,300})\]\([^)\s]+\)", r"\1", phrase)
    valeurs, n = [], 0

    def sub(m):
        nonlocal n
        v = m.group(0).strip()
        # Une année n'est pas un résultat : la masquer rendrait la fiche illisible.
        if re.fullmatch(r"(19|20)\d{2}", v):
            return v
        # Un chiffre collé à des lettres est un identifiant, pas un résultat.
        avant = phrase[max(0, m.start() - 12):m.start()]
        if re.search(r"[A-Za-z]$", avant):
            return v
        n += 1
        valeurs.append(v)
        return f"[?{n}]"

    return VALEUR.sub(sub, phrase), valeurs


def resume_pubmed(pmids: list) -> dict:
    """Résumés PubMed par lot. Le texte intégral n'est pas couvert ici."""
    out = {}
    for i in range(0, len(pmids), 40):
        lot = pmids[i:i + 40]
        donnees = urllib.parse.urlencode(
            {"db": "pubmed", "rettype": "abstract", "retmode": "text", "id": ",".join(lot)}
        ).encode()
        req = urllib.request.Request(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi", data=donnees
        )
        for essai in range(4):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    texte = r.read().decode("utf-8", "replace")
                break
            except Exception as e:  # noqa: BLE001 - on retente, puis on signale
                if essai == 3:
                    print(f"échec efetch sur {lot[0]}… : {e}", file=sys.stderr)
                    texte = ""
                time.sleep(3 * (essai + 1))
        for bloc in re.split(r"\n\n(?=\d+\. )", texte.strip()):
            m = re.search(r"PMID:\s*(\d+)", bloc)
            if m:
                out[m.group(1)] = bloc.strip()
        time.sleep(2)
    return out


def _texte(xml: str) -> str:
    """Rend lisible le XML JATS d'Europe PMC, en gardant les tableaux."""
    xml = re.sub(r"<(ref-list|back|front-stub)\b.*?</\1>", " ", xml, flags=re.S)
    xml = re.sub(r"<title>(.*?)</title>", r"\n\n## \1\n", xml, flags=re.S)
    xml = re.sub(r"</(p|td|th|tr|sec|table|caption)>", "\n", xml)
    xml = re.sub(r"<[^>]+>", " ", xml)
    xml = re.sub(r"&lt;", "<", xml)
    xml = re.sub(r"&amp;", "&", xml)
    xml = re.sub(r"[ \t\u00a0]+", " ", xml)
    return re.sub(r"\n{3,}", "\n\n", xml).strip()


def europe_pmc(pmcid: str) -> tuple:
    """Rend (texte, portée) pour un PMCID : texte intégral si l'accès est libre."""
    base = "https://www.ebi.ac.uk/europepmc/webservices/rest"
    try:
        with urllib.request.urlopen(f"{base}/{pmcid}/fullTextXML", timeout=120) as r:
            brut = r.read().decode("utf-8", "replace")
        if len(brut) > 2000:
            return _texte(brut), "texte intégral"
    except Exception:  # noqa: BLE001 - pas d'accès libre, on se rabat sur le résumé
        pass
    try:
        url = (f"{base}/search?query=PMCID:{pmcid}&resultType=core&format=json")
        with urllib.request.urlopen(url, timeout=90) as r:
            res = json.load(r)["resultList"]["result"]
        if res:
            a = res[0]
            tete = f"{a.get('title','')}\n{a.get('journalInfo',{}).get('journal',{}).get('title','')} "
            tete += f"{a.get('pubYear','')}\n\n"
            return tete + _texte(a.get("abstractText", "") or ""), "résumé"
    except Exception as e:  # noqa: BLE001
        print(f"échec Europe PMC sur {pmcid} : {e}", file=sys.stderr)
    return "", "aucun"


def lire_registre(chemin: str) -> list:
    with open(chemin, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def echantillon(lignes: list, graine: str) -> list:
    alea = random.Random(graine)
    pris = []
    for strate, quota in QUOTAS.items():
        dans = [l for l in lignes if l["strate"] == strate]
        dans.sort(key=lambda l: l["id"])
        if quota is None or quota >= len(dans):
            pris += dans
        else:
            pris += alea.sample(dans, quota)
    pris.sort(key=lambda l: (l["strate"], l["fichier:ligne"]))
    return pris


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--registre", required=True)
    p.add_argument("--graine", required=True, help="graine du tirage, la date du passage")
    p.add_argument("--sortie", required=True, help="dossier où écrire les fiches")
    a = p.parse_args()

    lignes = lire_registre(a.registre)
    pris = echantillon(lignes, a.graine)

    pmids = sorted({m.group(1) for l in pris for m in [PMID.search(l["sources"])] if m})
    resumes = resume_pubmed(pmids) if pmids else {}
    pmcids = sorted({m.group(1) for l in pris for m in [PMCID.search(l["sources"])] if m})

    os.makedirs(a.sortie, exist_ok=True)
    for pm, bloc in resumes.items():
        with open(os.path.join(a.sortie, f"source-{pm}.txt"), "w", encoding="utf-8") as f:
            f.write(bloc + "\n")
    portees = {}
    for pc in pmcids:
        texte, portee = europe_pmc(pc)
        portees[pc] = portee
        if texte:
            with open(os.path.join(a.sortie, f"source-{pc}.txt"), "w", encoding="utf-8") as f:
                f.write(texte[:400000] + "\n")
        time.sleep(1)

    fiches = []
    for l in pris:
        phrase, valeurs = masquer(l["affirmation"])
        urls = l["sources"].split()
        m = PMID.search(l["sources"])
        pm = m.group(1) if m else None
        mc = PMCID.search(l["sources"])
        pc = mc.group(1) if mc else None
        if pm and pm in resumes:
            jointe, portee = f"source-{pm}.txt", "résumé"
        elif pc and portees.get(pc, "aucun") != "aucun":
            jointe, portee = f"source-{pc}.txt", portees[pc]
        else:
            jointe, portee = None, "aucun"
        fiches.append({
            "id": l["id"],
            "strate": l["strate"],
            "ou": l["fichier:ligne"],
            "phrase_masquee": phrase,
            "valeurs_attendues": valeurs,
            "urls": urls,
            "pmid": pm,
            "pmcid": pc,
            "source_jointe": jointe,
            "portee": portee,
            "resume_disponible": jointe is not None,
        })

    with open(os.path.join(a.sortie, "fiches.json"), "w", encoding="utf-8") as f:
        json.dump(fiches, f, ensure_ascii=False, indent=1)

    # La fiche lisible : ce qu'on remet au vérificateur de la passe A.
    with open(os.path.join(a.sortie, "passe-A-chiffres-masques.md"), "w", encoding="utf-8") as f:
        f.write("# Passe A : retrouver les chiffres dans la source\n\n")
        f.write("Pour chaque affirmation, dire quelle valeur la source donne à la place de "
                "chaque `[?n]`, en citant la phrase d'origine. Répondre `introuvable` quand la "
                "source ne porte pas la valeur, et `hors résumé` quand elle demande le texte "
                "intégral. Ne pas ouvrir le dépôt.\n\n")
        for fi in fiches:
            if not fi["valeurs_attendues"]:
                continue
            f.write(f"## {fi['id']}\n\n")
            f.write(f"- Source : {' '.join(fi['urls'])}")
            f.write(f" ({fi['portee']} joint : `{fi['source_jointe']}`)\n"
                    if fi["resume_disponible"] else " (à ouvrir soi-même)\n")
            f.write(f"- Phrase : {fi['phrase_masquee']}\n")
            f.write(f"- Valeurs à retrouver : {len(fi['valeurs_attendues'])}\n\n")

    manque = [fi["id"] for fi in fiches if not fi["resume_disponible"]]
    print(f"{len(pris)} affirmations tirées (graine {a.graine}) -> {a.sortie}", file=sys.stderr)
    print(f"  résumés PubMed joints : {len(resumes)} sources", file=sys.stderr)
    print(f"  sans résumé automatique, à lire à la main : {len(manque)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
