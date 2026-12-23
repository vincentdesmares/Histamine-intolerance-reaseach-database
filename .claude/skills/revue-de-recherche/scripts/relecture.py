#!/usr/bin/env python3
"""Les passes mécaniques de la revue d'un dossier de recherche.

Quatre passes, à lancer une par une. Aucune ne juge le fond : elles rendent des
lignes à regarder, avec leur `fichier:ligne`. Le relecteur tranche, et une
proposition écartée se dit dans le verdict avec sa raison.

    --passe conformite  les livrables promis par la méthode existent-ils
    --passe citations   chaque identifiant existe, l'année et l'auteur collent
    --passe langage     les tournures plus fortes que les preuves
    --passe securite    les règles d'un document médical

`citations` interroge PubMed. Les autres passes sont hors ligne.
"""

import argparse
import csv
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

IGNORES = {".git", "node_modules", "revue", ".claude"}
LIEN = re.compile(r"\[([^\]]{1,300})\]\((https?://[^)\s]+)\)")
PMID_URL = re.compile(r"pubmed\.ncbi\.nlm\.nih\.gov/(\d+)")

# Passe langage : ce qui est relevé, et pourquoi. Le relecteur juge.
#
# Les motifs sont volontairement étroits. Un premier jeu, plus large, rendait
# 121 lignes dont presque aucune n'était un défaut : « n'a jamais été mesuré »
# est une affirmation précise, et un pourcentage de tableau a son effectif dans
# la colonne voisine. Un outil de relecture qu'on n'ose plus lire ne sert à rien,
# donc chaque motif ici doit avoir produit un vrai constat au moins une fois.
TOURNURES = [
    (r"\b(montre|montrent|prouve|prouvent|confirme|confirment|démontre|démontrent)\s+"
     r"(que|l|d|un|une|le|la|les|moins|plus)",
     "verbe de preuve : vérifier le dispositif de l'étude citée (témoins, aveugle, effectif)"),
    (r"\b(cause de|causent|est dû à|sont dus à|cela explique|s'explique par|parce que l)\b",
     "énoncé de cause : une étude d'observation donne une association, pas une cause"),
    (r"\b(beaucoup de|la plupart des|de nombreux|de nombreuses|quelques)\s+"
     r"(patients|personnes|cas|études|malades)",
     "quantité vague : donner le chiffre, ou rien"),
    (r"\b(aucun doute|il est établi que|on sait que|il est prouvé|sans conteste)\b",
     "absolu : rarement soutenable sur cette littérature"),
    (r"\b(est efficace|sont efficaces|guérit|guérison|traitement de choix)\b",
     "promesse de résultat : à comparer au niveau de preuve de la conclusion"),
    (r"\b(chez la souris|in vitro|en laboratoire|modèle animal)\b.{0,60}\b(donc|ainsi|c'est pourquoi)\b",
     "saut du modèle au patient dans la même phrase"),
]

# Une ligne de tableau porte son effectif dans une autre colonne : le contrôle du
# dénominateur ne vaut que dans la prose.
POURCENTAGE_SANS_N = re.compile(r"(?<![\d,.])\d{1,3}\s*%")
EFFECTIF = re.compile(r"\b(sur|de|parmi|/)\s*\d|\bn\s*=\s*\d|\d+\s*(patients|sujets|personnes|témoins|adultes|femmes|hommes|enfants|échantillons|études)")

# Passe sécurité : ce qui ne se discute pas dans un document destiné au patient.
AVERTISSEMENT = re.compile(r"(sans relecture médicale|ne remplace pas une consultation)", re.I)
POSOLOGIE = re.compile(
    r"\b\d+[\d,.]*\s*(mg|g|ml|UI|U)\b[^.]{0,40}\b(par jour|/j|/jour|matin|soir|par prise|avant chaque repas)"
    r"|\b(prenez|arrêtez|augmentez|diminuez|il faut prendre|à prendre|commencer par)\b", re.I)
RENVOI_SOIGNANT = re.compile(r"(médecin|allergologue|diététicien|professionnel de santé|soignant|15 ou le 112)", re.I)
MOTS_RISQUE = re.compile(r"\b(provocation|éviction|réintroduction|régime d.essai)\b", re.I)
# Le dossier de recherche décrit des études ; la synthèse s'adresse au patient.
# La règle de renvoi au soignant ne vaut que pour le second.
POUR_LE_PATIENT = ("README.md", "synthese-clinique/")


def fichiers(racine: str):
    for dossier, sous, noms in os.walk(racine):
        sous[:] = [d for d in sous if d not in IGNORES and not d.startswith(".")]
        for n in sorted(noms):
            if n.endswith(".md"):
                yield os.path.relpath(os.path.join(dossier, n), racine)


def lignes(racine: str, rel: str):
    with open(os.path.join(racine, rel), encoding="utf-8") as f:
        for i, l in enumerate(f, 1):
            yield i, l.rstrip("\n")


def passe_conformite(racine: str) -> list:
    """Chaque promesse de revue/promesses.tsv a-t-elle son livrable ?"""
    chemin = os.path.join(racine, "revue", "promesses.tsv")
    if not os.path.exists(chemin):
        return [("revue/promesses.tsv", 0,
                 "absent : relever ce que la méthode promet (livrables, grilles, journaux) et "
                 "écrire une ligne par promesse, avec le chemin attendu de son livrable")]
    out = []
    with open(chemin, encoding="utf-8") as f:
        for n, l in enumerate(csv.DictReader(f, delimiter="\t"), 2):
            attendu = (l.get("livrable_attendu") or "").strip()
            if not attendu:
                continue
            existe = os.path.exists(os.path.join(racine, attendu)) or bool(
                [p for p in fichiers(racine) if p.startswith(attendu.rstrip("*"))])
            etat = (l.get("etat") or "").strip().lower()
            if not existe and etat not in ("absent, dit", "retiré", "retire"):
                out.append((chemin, n,
                            f"promesse « {l.get('promesse','')} » : livrable attendu {attendu} "
                            f"introuvable, et l'état n'est pas « absent, dit »"))
    return out


def passe_citations(racine: str) -> list:
    """L'identifiant existe-t-il, l'année et l'auteur annoncés collent-ils ?"""
    refs = []
    for rel in fichiers(racine):
        for n, l in lignes(racine, rel):
            for m in LIEN.finditer(l):
                pm = PMID_URL.search(m.group(2))
                if pm:
                    refs.append({"pmid": pm.group(1), "texte": m.group(1), "ou": f"{rel}:{n}"})
    if not refs:
        return []
    pmids = sorted({r["pmid"] for r in refs})
    meta = {}
    for i in range(0, len(pmids), 40):
        lot = pmids[i:i + 40]
        donnees = urllib.parse.urlencode(
            {"db": "pubmed", "retmode": "json", "id": ",".join(lot)}).encode()
        req = urllib.request.Request(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi", data=donnees)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                res = json.load(r).get("result", {})
        except Exception as e:  # noqa: BLE001
            print(f"échec esummary : {e}", file=sys.stderr)
            res = {}
        for uid, rec in res.items():
            if uid != "uids":
                meta[uid] = rec
        time.sleep(2)

    out = []
    for r in refs:
        rec = meta.get(r["pmid"])
        if rec is None:
            out.append((*r["ou"].rsplit(":", 1), f"PMID {r['pmid']} : pas de réponse de PubMed"))
            continue
        if "error" in rec:
            out.append((*r["ou"].rsplit(":", 1), f"PMID {r['pmid']} inexistant : {rec['error']}"))
            continue
        an = re.match(r"(\d{4})", rec.get("pubdate") or "")
        an = int(an.group(1)) if an else None
        annoncees = [int(a) for a in re.findall(r"((?:19|20)\d{2})", r["texte"])]
        if an and annoncees and not any(abs(a - an) <= 1 for a in annoncees):
            out.append((*r["ou"].rsplit(":", 1),
                        f"PMID {r['pmid']} : année annoncée {annoncees} contre PubMed {rec.get('pubdate')}"
                        f" — « {(rec.get('title') or '')[:70]} »"))
        nom = re.match(r"^([A-ZÀ-Ý][a-zà-ÿ]+(?:-[A-ZÀ-Ý][a-zà-ÿ]+)?)\s*,", r["texte"])
        auteurs = " ".join(a["name"] for a in rec.get("authors", []))
        if nom and nom.group(1).lower() not in auteurs.lower() and annoncees:
            out.append((*r["ou"].rsplit(":", 1),
                        f"PMID {r['pmid']} : auteur annoncé « {nom.group(1)} » absent de la liste PubMed "
                        f"({auteurs[:70]})"))
    return [(f, int(n), msg) for f, n, msg in out]


def passe_langage(racine: str) -> list:
    out = []
    for rel in fichiers(racine):
        for n, l in lignes(racine, rel):
            if l.startswith(">") or re.match(r"\|\s*-+", l):
                continue
            for motif, pourquoi in TOURNURES:
                m = re.search(motif, l, re.I)
                if m:
                    out.append((rel, n, f"« {m.group(0).strip()} » — {pourquoi}"))
            if not l.startswith("|"):
                m = POURCENTAGE_SANS_N.search(l)
                if m and not EFFECTIF.search(l):
                    out.append((rel, n, f"« {m.group(0).strip()} » sans effectif dans la phrase : "
                                        "un pourcentage se lit avec son dénominateur"))
    return out


def passe_securite(racine: str) -> list:
    out = []
    for rel in fichiers(racine):
        texte = open(os.path.join(racine, rel), encoding="utf-8").read()
        if not AVERTISSEMENT.search(texte):
            out.append((rel, 1, "pas d'avertissement « rédigé par une IA, sans relecture médicale, "
                                "ne remplace pas une consultation »"))
        pour_le_patient = any(rel.startswith(p) for p in POUR_LE_PATIENT)
        for n, l in lignes(racine, rel):
            m = POSOLOGIE.search(l)
            if m and not RENVOI_SOIGNANT.search(l):
                out.append((rel, n, f"« {m.group(0).strip()} » ressemble à un conseil de prise ou "
                                    "d'arrêt, sans renvoi à un soignant dans la phrase"))
            if not pour_le_patient:
                continue
            m = MOTS_RISQUE.search(l)
            if m and not RENVOI_SOIGNANT.search(l) and "sous surveillance" not in l.lower():
                out.append((rel, n, f"« {m.group(0).strip()} » : acte à risque proposé à un patient "
                                    "sans renvoi à un médecin ou à un diététicien dans la phrase"))
    return out


PASSES = {"conformite": passe_conformite, "citations": passe_citations,
          "langage": passe_langage, "securite": passe_securite}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--racine", default=".")
    p.add_argument("--passe", required=True, choices=sorted(PASSES))
    a = p.parse_args()
    res = PASSES[a.passe](a.racine)
    if not res:
        print(f"passe {a.passe} : rien à regarder.")
        return 0
    print(f"passe {a.passe} : {len(res)} lignes à regarder\n")
    for fichier, n, msg in res:
        print(f"{fichier}:{n}  {msg}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
