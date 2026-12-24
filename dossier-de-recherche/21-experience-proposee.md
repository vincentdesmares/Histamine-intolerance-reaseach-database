# L’expérience que je ferais

Dossier de recherche, partie 21 sur 24. État au 24 décembre 2026. [Retour au sommaire](../README.md)

> Rédigé par une IA, sans relecture médicale. Ce n’est pas un avis médical et cela ne remplace pas une consultation.

Le défaut central de ce champ n’est pas le manque d’études, c’est que chaque mesure a été faite dans une cohorte différente, mal définie. Personne n’a jamais mesuré ensemble la barrière, le microbiote, les mastocytes, l’HDC muqueuse, la HNMT et la DAO chez les mêmes personnes, correctement stratifiées. Le protocole ci-dessous corrige ce morcellement en évitant le piège classique qui ferait disparaître l’axe endogène dès l’inclusion.

## 1. Pré-filtrage et taille réaliste du recrutement

À Munich, [37 des 59 suspects ont réagi au placebo](https://pubmed.ncbi.nlm.nih.gov/37648152/) contre 4 à l’histamine seule. Sur un recrutement tout-venant, obtenir 30 cas confirmés par provocation orale exige donc de screener environ 250 à 300 patients, pas « quelques dizaines ». Pour rendre l’étude faisable sans sacrifier la rigueur, un pré-filtrage en amont s’impose :

1. **Exclusion préalable des diagnostics traitables** : sérologie cœliaque, numération, ferritine, CRP, bilan thyroïdien et revue médicamenteuse (notamment agonistes MRGPRX2 et inhibiteurs enzymatiques).
2. **Registre prospectif de 14 jours** avant toute provocation, horodatant symptômes, repas, alcool, médicaments, effort, sommeil et phase du cycle menstruel, afin de distinguer d’emblée les tableaux post-prandiaux des tableaux indépendants des repas.
3. **Standardisation hormonale** : chez les femmes non ménopausées, toutes les provocations et biopsies sont calées sur la même fenêtre du cycle (phase folliculaire précoce, J3–J7) avec dosage estradiol/progestérone le jour J.

## 2. Phase 1 — Provocation orale calibrée (DBPCFC répétée)

L’erreur historique des provocations publiées est d’utiliser 75 mg d’histamine pure, une dose qui fait réagir une personne saine sur deux ([Wöhrl, 2004](https://pubmed.ncbi.nlm.nih.gov/15603203/)). Les rapports d’agences placent la dose sans effet chez le sujet sain entre 25 et 50 mg par repas ([van Gelderen, 1992](https://pubmed.ncbi.nlm.nih.gov/1433429/) ; [rapport ACSA 2025](https://doi.org/10.62727/DSalut.ASPC/13959)).

- **Véhicule et placebo** : gélules opaques gastro-neutres contenant du dichlorhydrate d’histamine ou de la **cellulose microcristalline** (jamais de lactose, qui confondrait les troubles digestifs fonctionnels).
- **Escalier de doses sous le seuil toxique** : paliers à 10 mg, 25 mg et 40 mg en double aveugle croisé contre placebo, avec **répétition du palier positif** à un autre jour pour éliminer les faux positifs ponctuels.
- **Palier exploratoire optionnel (matrice)** : tester la même dose infra-seuil accompagnée d’une quantité alimentaire physiologique de putrescine, afin de mesurer directement l’effet de compétition cinétique sur la DAO décrit en [partie 10](10-hnmt.md) ([Biochim Biophys Acta 1983](https://pubmed.ncbi.nlm.nih.gov/6403048/)).
- **Critères objectifs et pièges pré-analytiques** :
  - *Symptômes* : score standardisé pré-spécifié (cutané, vasculaire, digestif, céphalée) + débit sanguin cutané (laser Doppler) + tension artérielle / fréquence cardiaque.
  - *Recueil urinaire fractionné (T0 puis 0–4 h, normalisé sur la créatinine)* : **histamine libre**, **acide imidazole-acétique (IAA, métabolite DAO)**, **N-méthylhistamine (NMH, métabolite HNMT)**, plus les co-médiateurs mastocytaires **11β-PGF2α et LTE4**. Le ratio `IAA / NMH` mesure directement *in vivo* le partage entre clairance DAO et clairance HNMT ; 11β-PGF2α/LTE4 détecte une dégranulation mastocytaire secondaire.
  - *Histamine plasmatique* : demi-vie de 1 à 2 minutes et artefact majeur de lyse basophilaire ; utilisable uniquement sous protocole froid strict (prélèvement sans garrot prolongé, tube EDTA glacé, centrifugation immédiate à 4 °C, cinétique T0/T15/T30/T60 min).
  - *Tryptase* : dosée à la ligne de base (dépistage HaT) et en crise spontanée ; inutile comme marqueur unique d’une charge orale pure en histamine si les mastocytes ne dégranulent pas.

## 3. Phase 2 — Phénotypage multi-compartiments sur trois bras

Ne phénotyper que les ~10 % de patients positifs au DBPCFC serait une erreur de conception : cela éliminerait par construction les patients dont les symptômes viennent d’une **source endogène** (MRGPRX2, HDC myéloïde, HaT) ou d’une **production bactérienne FODMAP-dépendante** (qui ne réagissent pas à une gélule d’histamine pure dans le duodénum). La phase 2 doit donc comparer **trois groupes** appariés en âge, sexe et phase du cycle :

- **Bras A (n ≈ 30)** : patients DBPCFC+ reproductibles à l’histamine orale.
- **Bras B (n ≈ 30)** : patients symptomatiques chroniques étiquetés « intolérants » mais DBPCFC−.
- **Bras C (n ≈ 30)** : témoins sains appariés (indispensables, car ni les comptages mastocytaires duodénaux ni la charge `hdcA` n’ont de normes universelles).

Tous les participants des trois bras passent le même bilan complet, conçu pour départager simultanément les six hypothèses de la [partie 19](19-hypotheses.md) :

| Compartiment / Hypothèse | Mesures réalisées sur les trois bras |
| --- | --- |
| **Génétique (H3, H4, H6)** | Séquençage complet d’*AOC1* et de *HNMT* (incluant `939A>G` 3’UTR et `Thr105Ile`), nombre de copies de *TPSAB1* par PCR digitale |
| **Barrière et transport (H1, H4)** | Test multi-sucres (lactulose/mannitol + sucralose) ; sur biopsies duodénales : résistance transépithéliale en chambre d’Ussing *ex vivo* et expression d’OCT3 |
| **Mastocytes et HDC muqueuse (H3, H5)** | Biopsies duodénales : comptage mastocytes/éosinophiles, expression/activité **HDC** (RT-qPCR / immunohistochimie) et test fonctionnel de dégranulation *ex vivo* sous agoniste **MRGPRX2** (protocole [Gut 2025](https://pubmed.ncbi.nlm.nih.gov/39988359/)) |
| **Microbiote (H2)** | Métagénomique **et** métatranscriptomique des gènes bactériens `hdcA` + histamine fécale (sur régime standardisé 48 h avant recueil) |
| **Métabolisme et cofacteurs (H4, H6)** | Ratio urinaire `IAA / NMH` (de base et post-charge), statut en cuivre et céruloplasmine, médiateurs mastocytaires urinaires de base et per-critiques (11β-PGF2α, LTE4, Δ tryptase) |

Ce seul dessin dit enfin quelle hypothèse s’applique à qui, et quelle proportion des patients étiquetés « intolérants à l’histamine » relève en réalité d’un mécanisme exogène, bactérien ou endogène.

## 4. Déclinaison individuelle (protocole N-of-1)

À l’échelle d’une seule personne, la même discipline méthodologique coûte presque rien, à condition de respecter l’ordre des opérations et de ne pas surestimer ce qu’un essai non aveuglé peut démontrer :

1. **Écarter d’abord ce qui se traite** : sérologie cœliaque, tryptase de base, numération, ferritine. Si les symptômes touchent plusieurs systèmes ou suivent des déclencheurs non alimentaires, discuter avec un médecin le génotypage *TPSAB1*, une tryptase per-critique et, en cas de troubles digestifs hauts, des biopsies duodénales avec comptage mastocytaire/éosinophile.
2. **Auditer l’ordonnance avec le médecin** : repérer les agonistes MRGPRX2 fréquents (certains opioïdes, fluoroquinolones, etc.), les AINS et les rares vrais inhibiteurs de la DAO, sans jamais arrêter un traitement seul.
3. **Tenir un registre daté pendant 2 à 3 semaines avant tout régime** : noter systématiquement le délai entre le repas et le symptôme, les symptômes survenant **à jeun ou sans lien alimentaire**, l’alcool, les médicaments, la phase du cycle menstruel, le sommeil, l’effort physique et les infections.
4. **Tester le régime comme une expérience croisée avec washout** : deux périodes de trois semaines séparées par **1 à 2 semaines de retour à la ligne de base (washout)** pour limiter l’effet rémanent sur le microbiote, avec un score symptomatique pré-spécifié avant de commencer (inspiré de l’[essai suédois](https://pmc.ncbi.nlm.nih.gov/articles/PMC11300302/)). Limite honnête à garder en tête : un régime alimentaire ne peut pas être mené en aveugle et réduit presque toujours involontairement les **FODMAPs** et l’alcool en même temps que l’histamine.
5. **Réintroduire aliment par aliment** en notant la fraîcheur et le lot autant que le nom de l’aliment (deux poissons ou deux fromages identiques peuvent différer d’un facteur dix).

La version forte du test individuel existe aussi : des gélules opaques identiques préparées par une pharmacie hospitalière ou d’officine sur prescription, moitié dichlorhydrate d’histamine à dose calibrée (sous 40 mg), moitié **cellulose microcristalline** (et non lactose), prises dans un ordre masqué sur dix à vingt jours de test. Elle donne une vraie réponse individuelle, et elle **exige impérativement une surveillance médicale**, parce qu’une provocation à l’histamine peut déclencher une réaction sévère. Ce n’est pas quelque chose à tenter seul chez soi.

---

Précédent : [Les pistes thérapeutiques qui tiennent mécaniquement](20-pistes-therapeutiques.md)\
Suivant : [L’audit des sources mondiales](22-audit-des-sources-mondiales.md)\
[Sommaire](../README.md)
