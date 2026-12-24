# Génétique d’AOC1 et limites des panels

Dossier de recherche, partie 5 sur 24. Révision ciblée du 24 décembre 2026. [Retour au sommaire](../README.md)

> Rédigé avec une IA, sans relecture médicale. Ce n’est pas un avis médical et cela ne remplace pas une consultation.

**Porter un variant, présenter une activité enzymatique réduite et avoir des symptômes après un repas sont trois observations différentes.** Les études sur les panels de quatre variants d’*AOC1* ne les mesurent pas toutes chez les mêmes personnes.

## Ce que montre réellement la comparaison espagnole

Dans l’[étude pilote de Duelo et coll. (2024), résultats et figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11054051/), les auteurs comparent 100 patients symptomatiques et 100 témoins.

Au moins un des quatre variants est présent chez **79 patients sur 100 et 72 témoins sur 100**. Pour l’homozygotie, c’est-à-dire la présence de deux copies du même variant, le texte annonce 36 % contre 9 % (p < 0,01). Ces chiffres posent un problème de dénombrement.

| Décompte à partir des tableaux 3 et 4 | Patients | Témoins |
| --- | ---: | ---: |
| Somme des homozygotes par site pour les quatre variants | 12 + 1 + 4 + 19 = 36 | 4 + 0 + 5 + 0 = 9 |
| Personnes homozygotes à un seul des trois sites du tableau 4 | 15 | 7 |
| Personnes homozygotes à deux de ces trois sites | 10 | 1 |
| **Personnes distinctes sur ces trois sites** | **25** | **8** |

Une personne homozygote à deux sites contribue deux fois à la première ligne. Le quatrième site, rs1049742, compte une patiente ou un patient homozygote et aucun témoin. On ignore si cette personne figure déjà parmi les 25. **D’après les effectifs imprimés, on obtient donc 25 à 26 personnes sur 100 contre 8 sur 100**. Ce recalcul ne remplace pas une correction des auteurs. Nous ne lui attribuons pas la valeur de p du texte.

Le tableau 4 donne aussi 12 témoins mais 11 % pour CC/CC/GT. Pour rs10156191, ses effectifs témoins donnent 60 CC et 36 CT contre 61 et 35 dans le tableau 3. Les nombres d’homozygotes alternatifs concordent pour les trois sites. [Données transcrites](../data/genotypes-duelo.csv) et calcul reproductible avec `make quantifier`.

Le signal mérite une réplication indépendante. Il ne donne pas la probabilité d’avoir la maladie après un résultat positif, car les chercheurs ont fixé le nombre de cas et de témoins au recrutement.

Les patients venaient d’un centre spécialisé, les témoins d’un campus universitaire. La répartition par sexe différait et les témoins n’ont pas eu de dosage de DAO. L’étude ne valide pas de test prédictif individuel.

## Quelles données peuvent être comparées ?

Chez des femmes espagnoles atteintes de **fibromyalgie**, [Okutan et coll.](https://pubmed.ncbi.nlm.nih.gov/37359379/) rapportent des fréquences d’allèles mineurs de 31,5 % (rs10156191), 10 % (rs1049742), 32,5 % (rs1049793) et 27 % (rs2052129). Leur [comparaison avec la base européenne ALFA](https://pubmed.ncbi.nlm.nih.gov/36979637/) porte sur la fibromyalgie. Les fréquences de chaque allèle ne permettent pas, à elles seules, de calculer combien de personnes portent au moins un variant. Les sites peuvent être associés entre eux.

Au Mexique, [Aguilar-Rodea et coll. (2025)](https://pubmed.ncbi.nlm.nih.gov/41007841/) trouvent au moins un allèle considéré à risque chez 78,57 % de 112 volontaires. Des apparentés de même génotype rapportent des symptômes différents. Le recrutement de volontaires et de familles limite la généralisation à la population du pays.

Chez [200 nouveau-nés en bonne santé](https://pubmed.ncbi.nlm.nih.gov/40004469/), 132 portaient au moins un des variants. Ce résultat décrit la fréquence de génotypes à la naissance. Il ne chiffre ni un déficit enzymatique mesuré ni une intolérance future.

## Une question de recherche

Pour évaluer l’utilité d’un panel, il faudrait mesurer ce qu’il ajoute à l’histoire clinique dans une cohorte indépendante de patients symptomatiques, avec des critères définis à l’avance et sans utiliser le génotype pour classer les cas. Pour *HNMT*, le variant Thr105Ile modifie l’activité enzymatique ([Preuss et coll., 1998](https://pubmed.ncbi.nlm.nih.gov/9547362/)). Sa valeur diagnostique dans les réactions alimentaires reste à établir.

---

Précédent : [Que mesure le dosage sanguin de la DAO ?](04-dosage-sanguin-dao.md)\
Suivant : [DAO, cuivre et vitamines B6 et C](06-cofacteurs.md)\
[Sommaire](../README.md)
