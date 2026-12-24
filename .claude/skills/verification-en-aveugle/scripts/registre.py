#!/usr/bin/env python3
"""Construit le registre des affirmations vérifiables d'un dossier de recherche.

Une affirmation est ici une ligne qui cite au moins une source externe,
avec ou sans chiffre. Chaque affirmation reçoit un identifiant stable,
dérivé de son texte : si la phrase change, l'identifiant change, et la
vérification qui portait sur l'ancienne phrase ne la couvre plus.

    python3 -I .claude/skills/verification-en-aveugle/scripts/registre.py --ecrire revue/registre.tsv

Avec --check FICHIER, compare le registre sans écrire. Sans option de fichier,
le registre part sur la sortie standard.
"""

import argparse
import csv
import hashlib
import json
import os
import re
import sys
from pathlib import Path

# Même traitement des DOI avec parenthèses que dans scripts/extract_sources.py.
LIEN = re.compile(r"\[([^\]]+)\]\((https?://(?:[^()\s]|\([^()\s]*\))+)\)")
TOUT_LIEN = re.compile(r"\[([^\]]+)\]\(((?:[^()\s]|\([^()\s]*\))+)\)")
BRUIT = re.compile(r"\b(?:NCT|ISRCTN|PMC|GB|AWMF|ICTRP)\s*\d+(?:-\d+)*\b")
IGNORES = {"node_modules", "revue", "site", "templates", "annexes", "venv", "__pycache__"}


def sources(ligne: str) -> list:
    return [{"texte": m.group(1), "url": m.group(2)} for m in LIEN.finditer(ligne)]


def identifiant(phrase: str) -> str:
    """Identifiant stable, dérivé du texte normalisé de l'affirmation."""
    norme = re.sub(r"\s+", " ", phrase.strip()).lower()
    return "A-" + hashlib.sha256(norme.encode("utf-8")).hexdigest()[:8]


def chiffres(ligne: str) -> list:
    """Les valeurs chiffrées de la ligne, hors URL et hors identifiants d'essai.

    Les cibles des liens sortent avant le relevé : un renvoi interne vers
    « 04-dosage-sanguin-dao.md » n'est pas un résultat chiffré.
    """
    sans_url = TOUT_LIEN.sub(lambda m: m.group(1), ligne)
    sans_url = re.sub(r"https?://\S+", " ", sans_url)
    sans_url = re.sub(r"\S+\.(md|pdf|html?|php|asp)\b", " ", sans_url)
    sans_url = BRUIT.sub(" ", sans_url)
    vals = re.findall(r"\d[\d  \u202f.,]*\s*(?:%|mg/kg|mg/L|mg|ng/mL|U/mL|µ?g|h|ans?|semaines?|jours?|mois)?", sans_url)
    return [v.strip() for v in vals if v.strip()]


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
    root = Path(racine)
    for nom in ("README.md", "methode-de-recherche.md"):
        if (root / nom).is_file():
            yield nom
    for serie in ("synthese-clinique", "dossier-de-recherche"):
        for dossier, sous, fichiers in os.walk(root / serie):
            sous[:] = [d for d in sous if d not in IGNORES and not d.startswith(".")]
            for nom in fichiers:
                if nom.endswith(".md") and not nom.startswith("."):
                    yield (Path(dossier) / nom).relative_to(root).as_posix()


def registre(racine: str) -> list:
    lignes = []
    for rel in sorted(parcourir(racine)):
        with open(os.path.join(racine, rel), encoding="utf-8") as f:
            tableau = False
            for n, ligne in enumerate(f, 1):
                if "<!-- BEGIN:AUTO_TABLE:" in ligne:
                    tableau = True
                if tableau:
                    tableau = "<!-- END:AUTO_TABLE:" not in ligne
                    continue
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
    # Une même phrase peut apparaître plusieurs fois. Compter son identifiant
    # une seule fois et garder le dernier verdict daté (ordre du TSV à date égale).
    vues = {}
    with open(chemin, encoding="utf-8", newline="") as f:
        for ligne in csv.DictReader(f, delimiter="\t"):
            ident = ligne["id"]
            if ident not in vues or ligne.get("date", "") >= vues[ident].get("date", ""):
                vues[ident] = ligne

    def bilan(titre, ids):
        controlees = ids.intersection(vues)
        concordantes = sum(
            vues[i]["verdict"].strip().lower() == "concordant" for i in controlees
        )
        print(f"  {titre} | examinées {len(controlees)}/{len(ids)} | "
              f"concordantes {concordantes} | autres verdicts {len(controlees) - concordantes} | "
              f"sans vérification {len(ids - controlees)}", file=sys.stderr)

    actuelles = {l["id"] for l in lignes}
    print(f"Couverture par identifiant d’après {chemin}", file=sys.stderr)
    bilan("Toutes strates", actuelles)
    for niveau in sorted({l["strate"] for l in lignes}):
        bilan(niveau, {l["id"] for l in lignes if l["strate"] == niveau})
    historiques = vues.keys() - actuelles
    print(f"  Identifiants historiques hors registre actuel : {len(historiques)}", file=sys.stderr)
    for i in sorted(historiques):
        print(f"    {i}  {vues[i]['verdict']}  {vues[i].get('ou', '')}", file=sys.stderr)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--racine", default=".", help="racine du dossier de recherche")
    fichier = p.add_mutually_exclusive_group()
    fichier.add_argument("--ecrire", help="fichier de sortie")
    fichier.add_argument("--check", type=Path, help="compare avec le fichier indiqué, sans écrire")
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

    if a.check:
        if not a.check.is_file() or a.check.read_text(encoding="utf-8") != sortie + "\n":
            print(f"Registre absent ou obsolète ({a.check}). Relancer avec --ecrire {a.check}.",
                  file=sys.stderr)
            return 1
        print(f"Registre à jour ({len(lignes)} lignes).", file=sys.stderr)
    elif a.ecrire:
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
    if a.couverture:
        if not os.path.isfile(a.couverture):
            p.error(f"vérifications introuvables ({a.couverture})")
        couverture(lignes, a.couverture)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
