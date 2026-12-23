#!/usr/bin/env python3
"""Contrôle la cohérence entre les études, les conclusions et le registre.

Le script ne juge pas le fond. Il attrape les cas où le niveau de certitude
annoncé ne peut pas tenir, quelle que soit la lecture des études : une
conclusion sans étude, une certitude élevée sans essai randomisé, un effet
clinique tiré du seul modèle animal, une étude payée par le vendeur dont la
conclusion ne mentionne aucun biais.

    python3 -I .claude/skills/niveau-de-preuve/scripts/preuves.py --racine .

Sort en erreur dès qu'un refus est levé, pour servir de contrôle avant publication.
"""

import argparse
import csv
import os
import sys

DISPOSITIFS_NON_CLINIQUES = {"animal", "in vitro", "modèle animal", "modele animal"}
# Un texte qui ne rapporte pas de patients n'a pas de grille de risque de biais :
# il se juge sur ce qu'il dit de lui-même (méthode d'élaboration, validation).
SANS_GRILLE = DISPOSITIFS_NON_CLINIQUES | {
    "recommandation", "proposition de consensus", "registre d'essai", "registre", "norme"}
RANDOMISES = {"essai randomisé", "essai randomise", "croisé randomisé", "croise randomise"}
CERTITUDES = ["très faible", "tres faible", "faible", "modérée", "moderee", "élevée", "elevee"]


def lire(chemin: str) -> list:
    if not os.path.exists(chemin):
        return []
    with open(chemin, encoding="utf-8") as f:
        return [l for l in csv.DictReader(f, delimiter="\t") if any(v.strip() for v in l.values() if v)]


def normalise(v: str) -> str:
    return (v or "").strip().lower()


def controler(racine: str) -> list:
    etudes = lire(os.path.join(racine, "revue", "etudes.tsv"))
    concl = lire(os.path.join(racine, "revue", "conclusions.tsv"))
    registre = lire(os.path.join(racine, "revue", "registre.tsv"))
    refus = []

    if not etudes:
        refus.append("revue/etudes.tsv absent ou vide : aucune fiche d'étude à contrôler.")
    if not concl:
        refus.append("revue/conclusions.tsv absent ou vide : aucune conclusion à contrôler.")
    if refus:
        return refus

    par_id = {e["id"]: e for e in etudes}

    for e in etudes:
        if not normalise(e.get("grille")) and normalise(e.get("dispositif")) not in SANS_GRILLE:
            refus.append(f"{e['id']} : dispositif clinique sans grille de contrôle.")
        if not normalise(e.get("portee_lue")):
            refus.append(f"{e['id']} : portée de lecture non dite (résumé ou texte intégral).")

    affirmations_citees = set()
    for c in concl:
        cid = c["id"]
        refs = [r.strip() for r in (c.get("etudes") or "").replace(",", " ").split() if r.strip()]
        if not refs:
            refus.append(f"{cid} : conclusion sans aucune étude citée.")
        for r in refs:
            if r not in par_id:
                refus.append(f"{cid} : cite l'étude {r}, absente de revue/etudes.tsv.")
        affirmations_citees |= {
            a.strip() for a in (c.get("affirmations") or "").replace(",", " ").split() if a.strip()
        }

        cert = normalise(c.get("certitude"))
        if cert and cert not in CERTITUDES:
            refus.append(f"{cid} : certitude « {c.get('certitude')} » hors des quatre niveaux GRADE.")
        dispos = [normalise(par_id[r].get("dispositif")) for r in refs if r in par_id]
        baisses = normalise(c.get("baisses"))

        if cert in ("élevée", "elevee") and not any(d in RANDOMISES for d in dispos):
            refus.append(f"{cid} : certitude élevée sans aucun essai randomisé parmi ses études.")
        if cert in ("modérée", "moderee", "élevée", "elevee") and len(refs) == 1 \
                and "imprécision" not in baisses and "imprecision" not in baisses:
            refus.append(f"{cid} : certitude {c.get('certitude')} sur une seule étude, sans baisse pour imprécision.")
        if dispos and all(d in DISPOSITIFS_NON_CLINIQUES for d in dispos) \
                and normalise(c.get("portee", "clinique")) != "mecanisme":
            refus.append(f"{cid} : conclusion clinique appuyée seulement sur des modèles animaux ou in vitro. "
                         "Porter la colonne portee à « mecanisme », ou ajouter une étude chez le patient.")
        for r in refs:
            if r in par_id and "vendeur" in normalise(par_id[r].get("financement")) \
                    and "biais" not in baisses:
                refus.append(f"{cid} : s'appuie sur {r}, financée par le vendeur du produit testé, "
                             "sans baisse pour biais.")

    strate1 = [l for l in registre if normalise(l.get("strate")) == "1-decision"]
    orphelines = [l["id"] for l in strate1 if l["id"] not in affirmations_citees]
    if orphelines:
        refus.append("affirmations de strate 1 rattachées à aucune conclusion : " + ", ".join(orphelines))

    return refus


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--racine", default=".")
    a = p.parse_args()
    refus = controler(a.racine)
    if not refus:
        print("niveau de preuve : aucun refus.")
        return 0
    print(f"{len(refus)} refus :", file=sys.stderr)
    for r in refus:
        print(f"  - {r}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
