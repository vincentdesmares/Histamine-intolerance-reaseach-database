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
    with open(chemin, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        lignes = []
        for ligne in reader:
            if None in ligne or None in ligne.values():
                raise ValueError(f"{chemin}:{reader.line_num} : nombre de colonnes incorrect.")
            if any(v.strip() for v in ligne.values()):
                lignes.append(ligne)
        return lignes


def normalise(v: str) -> str:
    return (v or "").strip().lower()


def references(texte: str) -> set:
    # Répéter une référence ne constitue pas un deuxième appui indépendant.
    return set((texte or "").replace(",", " ").split())


def controler(racine: str) -> list:
    refus = []
    tables = {}
    for nom in ("etudes", "conclusions", "registre"):
        chemin = os.path.join(racine, "revue", nom + ".tsv")
        try:
            lignes = lire(chemin)
        except (ValueError, csv.Error) as erreur:
            refus.append(str(erreur))
            continue
        if not lignes:
            refus.append(f"revue/{nom}.tsv absent ou vide.")
            continue
        vus = set()
        for numero, ligne in enumerate(lignes, 2):
            ident = (ligne.get("id") or "").strip()
            if not ident:
                refus.append(f"revue/{nom}.tsv:{numero} : identifiant vide.")
            elif ident in vus and nom != "registre":
                refus.append(f"revue/{nom}.tsv:{numero} : identifiant en double ({ident}).")
            ligne["id"] = ident
            vus.add(ident)
        tables[nom] = lignes
    if refus:
        return refus

    etudes, concl, registre = tables["etudes"], tables["conclusions"], tables["registre"]
    ids_registre = {ligne["id"] for ligne in registre}
    par_id = {e["id"]: e for e in etudes}

    for e in etudes:
        if not normalise(e.get("grille")) and normalise(e.get("dispositif")) not in SANS_GRILLE:
            refus.append(f"{e['id']} : dispositif clinique sans grille de contrôle.")
        if not normalise(e.get("portee_lue")):
            refus.append(f"{e['id']} : portée de lecture non dite (résumé ou texte intégral).")

    affirmations_citees = set()
    for c in concl:
        cid = c["id"]
        refs = sorted(references(c.get("etudes")))
        if not refs:
            refus.append(f"{cid} : conclusion sans aucune étude citée.")
        for r in refs:
            if r not in par_id:
                refus.append(f"{cid} : cite l'étude {r}, absente de revue/etudes.tsv.")
        affirmations = references(c.get("affirmations"))
        if not affirmations:
            refus.append(f"{cid} : conclusion sans aucune affirmation citée.")
        for ident in sorted(affirmations - ids_registre):
            refus.append(f"{cid} : affirmation {ident} absente de revue/registre.tsv.")
        affirmations_citees.update(affirmations)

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
