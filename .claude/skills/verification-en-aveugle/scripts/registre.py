#!/usr/bin/env python3
"""Construit le registre des affirmations vérifiables d'un dossier de recherche.

Une affirmation vérifiable est une ligne de prose qui porte à la fois un chiffre
et un lien vers une source. Chaque affirmation reçoit un identifiant stable,
dérivé de son texte : si la phrase change, l'identifiant change, et la
vérification qui portait sur l'ancienne phrase ne la couvre plus.

    python3 -I .claude/skills/verification-en-aveugle/scripts/registre.py --ecrire revue/registre.tsv

Sans --ecrire, le registre part sur la sortie standard.
"""

import argparse
import hashlib
import json
import os
import re
import sys

LIEN = re.compile(r"\[([^\]]{1,300})\]\((https?://[^)\s]+)\)")
CHIFFRE = re.compile(r"\d")
# Un identifiant d'étude ou de norme n'est pas un résultat chiffré.
BRUIT = re.compile(r"^(NCT|ISRCTN|PMC|GB |AWMF|ICTRP)")

IGNORES = {".git", "node_modules", "revue"}


def sources(ligne: str) -> list:
    return [{"texte": m.group(1), "url": m.group(2)} for m in LIEN.finditer(ligne)]


def identifiant(phrase: str) -> str:
    """Identifiant stable, dérivé du texte normalisé de l'affirmation."""
    norme = re.sub(r"\s+", " ", phrase.strip()).lower()
    return "A-" + hashlib.sha256(norme.encode("utf-8")).hexdigest()[:8]


TOUT_LIEN = re.compile(r"\[([^\]]{1,300})\]\(([^)\s]+)\)")


def chiffres(ligne: str) -> list:
    """Les valeurs chiffrées de la ligne, hors URL et hors identifiants d'essai.

    Les cibles des liens sortent avant le relevé : un renvoi interne vers
    « 04-dosage-sanguin-dao.md » n'est pas un résultat chiffré.
    """
    sans_url = TOUT_LIEN.sub(lambda m: m.group(1), ligne)
    sans_url = re.sub(r"https?://\S+", " ", sans_url)
    sans_url = re.sub(r"\S+\.(md|pdf|html?|php|asp)\b", " ", sans_url)
    vals = re.findall(r"\d[\d  \u202f.,]*\s*(?:%|mg/kg|mg/L|mg|ng/mL|U/mL|µ?g|h|ans?|semaines?|jours?|mois)?", sans_url)
    return [v.strip() for v in vals if v.strip() and not BRUIT.match(v.strip())]


def strate(chemin: str) -> str:
    """Le poids clinique de l'affirmation, qui décide de l'échantillonnage."""
    if chemin in ("README.md",):
        return "1-decision"
    if chemin.startswith("synthese-clinique/01") or chemin.startswith("synthese-clinique/02"):
        return "1-decision"
    if chemin.startswith("synthese-clinique/"):
        return "2-synthese"
    if chemin.startswith("dossier-de-recherche/"):
        return "3-mecanisme"
    return "4-methode"


def parcourir(racine: str):
    for dossier, sous, fichiers in os.walk(racine):
        sous[:] = [d for d in sous if d not in IGNORES and not d.startswith(".")]
        for nom in sorted(fichiers):
            if nom.endswith(".md"):
                yield os.path.relpath(os.path.join(dossier, nom), racine)


def registre(racine: str) -> list:
    lignes = []
    for rel in sorted(parcourir(racine)):
        with open(os.path.join(racine, rel), encoding="utf-8") as f:
            for n, ligne in enumerate(f, 1):
                ligne = ligne.rstrip("\n")
                srcs = sources(ligne)
                if not srcs:
                    continue
                vals = chiffres(ligne)
                lignes.append({
                    "id": identifiant(ligne),
                    "strate": strate(rel),
                    "type": "chiffre" if vals else "qualitatif",
                    "fichier": rel,
                    "ligne": n,
                    "affirmation": re.sub(r"\s+", " ", ligne.strip()),
                    "chiffres": vals,
                    "sources": srcs,
                })
    return lignes


def couverture(lignes: list, chemin: str) -> None:
    """Dit quelles affirmations sont couvertes par une vérification, et lesquelles non.

    Une affirmation réécrite a un nouvel identifiant, donc elle sort d'elle-même
    du périmètre vérifié : c'est ce que ce relevé rend visible.
    """
    import csv as _csv
    vues = {}
    with open(chemin, encoding="utf-8") as f:
        for l in _csv.DictReader(f, delimiter="\t"):
            vues[l["id"]] = l
    couvertes = [l for l in lignes if l["id"] in vues]
    print(f"\ncouverture d'après {chemin} :", file=sys.stderr)
    print(f"  vérifiées et inchangées : {len(couvertes)} / {len(lignes)}", file=sys.stderr)
    for strate in sorted({l["strate"] for l in lignes}):
        dans = [l for l in lignes if l["strate"] == strate]
        ok = [l for l in dans if l["id"] in vues]
        print(f"    {strate} : {len(ok)} / {len(dans)}", file=sys.stderr)
    perdues = [i for i in vues if i not in {l["id"] for l in lignes}]
    if perdues:
        print(f"  vérifiées puis réécrites ou retirées, donc à revérifier : {len(perdues)}",
              file=sys.stderr)
        for i in perdues:
            print(f"    {i}  {vues[i].get('verdict', '')}  {vues[i].get('ou', '')}", file=sys.stderr)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--racine", default=".", help="racine du dossier de recherche")
    p.add_argument("--ecrire", help="fichier TSV de sortie")
    p.add_argument("--json", action="store_true", help="sortie JSON au lieu du TSV")
    p.add_argument("--couverture", help="TSV des vérifications déjà faites (id, verdict, ou)")
    a = p.parse_args()

    lignes = registre(a.racine)
    if a.json:
        sortie = json.dumps(lignes, ensure_ascii=False, indent=1)
    else:
        tete = "id\tstrate\ttype\tfichier:ligne\tchiffres\tsources\taffirmation"
        corps = [
            "\t".join([
                r["id"], r["strate"], r["type"], f'{r["fichier"]}:{r["ligne"]}',
                " | ".join(r["chiffres"][:6]),
                " ".join(s["url"] for s in r["sources"]),
                r["affirmation"].replace("\t", " "),
            ])
            for r in lignes
        ]
        sortie = "\n".join([tete] + corps)

    if a.ecrire:
        os.makedirs(os.path.dirname(a.ecrire) or ".", exist_ok=True)
        with open(a.ecrire, "w", encoding="utf-8") as f:
            f.write(sortie + "\n")
        par_strate = {}
        for r in lignes:
            par_strate[r["strate"]] = par_strate.get(r["strate"], 0) + 1
        print(f"{len(lignes)} affirmations -> {a.ecrire}", file=sys.stderr)
        for s in sorted(par_strate):
            print(f"  {s}: {par_strate[s]}", file=sys.stderr)
    else:
        print(sortie)
    if a.couverture and os.path.exists(a.couverture):
        couverture(lignes, a.couverture)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
