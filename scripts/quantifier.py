#!/usr/bin/env python3
"""Recalculs descriptifs hors ligne. Exécuter avec python3 scripts/quantifier.py."""

import csv
from collections import Counter
from math import ceil, sqrt
from pathlib import Path
from statistics import NormalDist

# Duelo et al. (2024), https://pmc.ncbi.nlm.nih.gov/articles/PMC11054051/
# Tableau 4 : colonnes d'effectifs, sans utiliser les fréquences ou les IC adjacents.
TABLEAU_4 = Path(__file__).resolve().parents[1] / "data" / "genotypes-duelo.csv"
# Tableau 3 : chaque triplet suit l'ordre référence, hétérozygote, homozygote variant.
GENOTYPES = {
    "rs10156191": ("CC", "CT", "TT"),
    "rs1049793": ("CC", "CG", "GG"),
    "rs2052129": ("GG", "GT", "TT"),
}
TABLEAU_3 = {
    "patients": {"rs10156191": (48, 40, 12), "rs1049793": (41, 55, 4), "rs2052129": (49, 32, 19)},
    "temoins": {"rs10156191": (61, 35, 4), "rs1049793": (50, 45, 5), "rs2052129": (53, 47, 0)},
}
# Le tableau 3 donne les effectifs TT du quatrième site, sans les croiser avec les trois autres.
TT_RS1049742 = {"patients": 1, "temoins": 0}


def compter(lignes, groupe):
    """Répartition des personnes par nombre de sites homozygotes variants et marges par site."""
    effectifs = Counter()
    marges = {site: Counter() for site in GENOTYPES}
    combinaisons = set()
    for ligne in lignes:
        profil = tuple(ligne[site] for site in GENOTYPES)
        n = int(ligne[groupe])
        if n < 0 or profil in combinaisons:
            raise ValueError(f"Effectif négatif ou profil dupliqué dans le tableau 4 : {profil}")
        combinaisons.add(profil)
        nombre = 0
        for site, genotypes in GENOTYPES.items():
            genotype = ligne[site]
            if genotype not in genotypes:
                raise ValueError(f"Génotype invalide pour {site} : {genotype}")
            marges[site][genotype] += n
            if genotype == genotypes[2]:
                nombre += 1
        effectifs[nombre] += n
    total = sum(effectifs.values())
    if total != 100:
        raise ValueError(f"Tableau 4, {groupe} : {total} personnes au lieu de 100")
    return effectifs, {s: tuple(marges[s][g] for g in GENOTYPES[s]) for s in GENOTYPES}


def bornes(effectifs, quatrieme):
    """Union minimale et maximale avec les homozygotes du site non croisé."""
    personnes = sum(effectifs.values()) - effectifs[0]
    return max(personnes, quatrieme), min(sum(effectifs.values()), personnes + quatrieme)


def wilson(cas, total):
    """Intervalle binomial bilatéral de Wilson à 95 %, sans correction de continuité."""
    if not 0 <= cas <= total or total <= 0:
        raise ValueError("Il faut un effectif positif et un nombre de cas entre 0 et cet effectif.")
    z = NormalDist().inv_cdf(0.975)
    p = cas / total
    centre = p + z**2 / (2 * total)
    rayon = z * sqrt((p * (1 - p) + z**2 / (4 * total)) / total)
    denominateur = 1 + z**2 / total
    return (centre - rayon) / denominateur, (centre + rayon) / denominateur


def main():
    print("Duelo et al. (2024), PMC11054051, tableaux 3 et 4")
    with TABLEAU_4.open(encoding="utf-8", newline="") as fichier:
        lignes = list(csv.DictReader(fichier))
    for groupe, nom in (("patients", "Patients"), ("temoins", "Témoins")):
        effectifs, marges = compter(lignes, groupe)
        n4 = TT_RS1049742[groupe]
        bas, haut = bornes(effectifs, n4)
        occurrences = sum(k * n for k, n in effectifs.items())
        print(f"{nom} — sur trois sites, {100 - effectifs[0]}/100 personnes portent "
              f"au moins un variant à l’état homozygote ({occurrences} occurrences).")
        intervalle = str(bas) if bas == haut else f"{bas} à {haut}"
        print(f"  Avec rs1049742 (TT chez {n4}/100), {intervalle} personnes sur 100, "
              f"{occurrences + n4} occurrences.")
        for site, compte in marges.items():
            publie = TABLEAU_3[groupe][site]
            if compte != publie:
                print(f"  Écart pour {site} ({'/'.join(GENOTYPES[site])}), "
                      f"tableau 4 {compte}, tableau 3 {publie}.")
    # Bent et al. (2023), https://pubmed.ncbi.nlm.nih.gov/37648152/
    cas, total = 4, 59
    taux = cas / total
    bas, haut = wilson(cas, total)
    print("\nBent et al. (2023), PMID 37648152, cas jugés plausibles")
    print(f"{cas}/{total} = {100 * taux:.2f} %, IC à 95 % de Wilson "
          f"[{100 * bas:.2f} % – {100 * haut:.2f} %]".replace(".", ","))
    print(f"À taux identique, il faudrait évaluer {ceil(30 / taux)} personnes pour obtenir "
          "30 cas plausibles en moyenne. Cette projection ne garantit pas ce nombre de cas. "
          "La série ne mesure pas la prévalence en population générale. "
          "La puissance statistique reste à calculer.")


if __name__ == "__main__":
    main()
