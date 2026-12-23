# Adjudication de la vérification en aveugle — 23 décembre 2026

Échantillon tiré par `fiches.py --graine 2026-12-23` : 50 affirmations, dont 33 portant au moins
une valeur chiffrée, soit une soixantaine de valeurs masquées. Toutes les affirmations de strate 1
(décision clinique) sont dans l'échantillon, par construction.

Sept vérificateurs, à contexte neuf, répartis en deux passes : cinq en passe A (phrase à chiffres
masqués plus la source), deux en passe B (la source seule, sans jamais voir l'affirmation). Les
fiches et les copies de sources étaient déposées hors du dépôt ; `grep` sur le dossier de travail
ne rendait aucune valeur attendue. Aucun vérificateur n'a rendu de verdict : ils ont rendu des
valeurs lues et des citations, et l'adjudication ci-dessous les compare.

## Résultat d'ensemble

| Verdict | Nombre | Lecture |
| --- | ---: | --- |
| `concordant` | 24 affirmations | la source donne la valeur, l'unité et le dénominateur annoncés |
| `surinterprété` | 8 affirmations | le chiffre est juste, la phrase conclut plus que la source |
| `non soutenu` | 1 affirmation | la source ne porte pas ce que la phrase lui attribue |
| `inaccessible` | 2 affirmations | source non consultable depuis cet environnement |
| `hors portée` | 3 affirmations | demande un texte intégral ou une annexe non obtenus |
| `introuvable` | 0 valeur inventée | aucun vérificateur n'a comblé un trou |

Le relevé des chiffres est donc solide : sur une soixantaine de valeurs relues à l'aveugle, aucune
ne s'est révélée fausse, et les plus engageantes ont été retrouvées au mot près — 44 % de 1 051,
32 % des aliments exclus, 59 patients et 4 réactions objectives, 2 sur 157, 68,2 et 2 721,3 mg/kg,
101 puis 50 sur 63, 13 %, 15 %, 26 %, 7 %.

Ce qui ne tient pas est ailleurs, et la passe B le montre mieux que la passe A : huit affirmations
tirent d'une source une conclusion qu'elle ne porte pas, et une attribue à une source un chiffre
qui y désigne autre chose.

## Les écarts, un par un

### 1. `non soutenu` — la prévalence de la tryptasémie alpha héréditaire

- **Où** : `dossier-de-recherche/11-terrains.md:11`, repris en `14-en-pratique.md:10` et
  `13-voie-par-voie.md:23`
- **Écrit** : « Sa prévalence est de l'ordre de 4 à 6 % de la population générale »
- **Lu dans la source** (Lyons 2018, texte intégral PMC6411063) : les 4 à 6 % sont la fréquence
  d'une **tryptase de base élevée** (> 11,4 ng/mL), pas celle du trait génétique. Le même article
  écrit que la prévalence du trait reste à établir : « Additional population-based studies are
  required to establish the prevalence of increased TPSAB1 copy as the cause for elevated BST in
  the general population. »
- **Pourquoi cela compte** : le dossier présente ce trait comme « la seule des trois qui soit
  solide, et testable », et appuie sur ce chiffre pour recommander le test. Attribuer au trait la
  fréquence d'une anomalie biologique plus large surestime son rendement.

### 2. `surinterprété` — ce que l'essai suédois soutient

- **Où** : `README.md:19`, `synthese-clinique/01-essentiel.md:11`, `04-traitements.md:12`
- **Écrit** : « Le régime pauvre en histamine est la piste la mieux soutenue », « un petit essai
  suédois montre moins de douleurs digestives et de symptômes cutanés »
- **Lu dans la source** (Rentzos 2024, texte intégral) : les 18 randomisés, les 3 semaines par
  phase et la baisse des symptômes digestifs et cutanés sont tous confirmés. Mais l'objet déclaré
  de l'essai est la **mesure de la DAO sous régime**, et sa conclusion soutient le régime comme
  « an efficacious **diagnostic** approach ». Aucun aveugle n'est décrit, il n'y a pas de placebo,
  les symptômes sont déclarés par les patients, et aucune période de sevrage n'est décrite entre
  les deux phases du croisement.
- **Suite** : le chiffre reste, le verbe et le cadre changent.

### 3. `surinterprété` — le seul essai de DAO « positif »

- **Où** : `synthese-clinique/01-essentiel.md:12` et `04-traitements.md:30`
- **Écrit** : « Sur cinq essais contre placebo trouvés, un seul montre un avantage net sur
  l'ensemble des patients » ; en table, « Score total de symptômes plus bas qu'avec le placebo
  (p = 0,014) »
- **Lu dans la source** (Komericki 2011) : le p = 0,014 est exact. Mais le critère principal de
  l'essai était la **reproductibilité des symptômes**, et il a échoué (« both the main and
  secondary symptoms were not reproducible ») ; la baisse du score sous DAO est un résultat
  secondaire que les auteurs ne présentent qu'indirectement (« may indirectly point in the same
  direction »). Les 39 patients sont ceux retenus pour la partie en aveugle après une provocation
  ouverte dont l'effectif de départ n'est pas donné.
- **Pourquoi cela compte** : l'unique résultat favorable aux compléments de DAO dans tout le
  dossier est un critère secondaire d'un essai dont le critère principal est négatif.

### 4. `surinterprété` — un résultat positif effacé chez Yacoub

- **Où** : `synthese-clinique/04-traitements.md:31`
- **Écrit** : « Pas d'effet global sur l'urticaire ; amélioration chez les 5 patients à DAO basse »
- **Lu dans la source** (Yacoub 2018) : l'UAS-7 est bien inchangé, mais la même étude rapporte un
  effet global significatif sur un autre critère — « a slight but significant (p = 0.049)
  reduction in the average daily dose of antihistamines ». Le financeur fournissait aussi le
  placebo et les réactifs de dosage de la DAO, ce que « AETPharma » seul ne dit pas.
- **Note** : l'écart va ici dans le sens inverse du biais habituel. Le dossier retranche un
  résultat favorable au produit.

### 5. `surinterprété` — le critère de la série autrichienne

- **Où** : `synthese-clinique/02-page-pour-le-medecin.md:26`
- **Écrit** : « Dans une série autrichienne de 439 patients, 37 % de ceux qui absorbaient mal ces
  sucres avaient aussi une DAO basse. »
- **Lu dans la source** (Enko 2016) : 439 et 36,9 % sont exacts, mais les 89 sur 241 étaient
  « diagnosed with HI », diagnostic qui exigeait **trois** conditions ensemble — « low serum DAO
  activity (<10 U/mL), GI symptoms, and response to histamine-free diet ». Ce n'est pas un taux de
  DAO basse. Le dénominateur 241 est absent de la phrase alors qu'il en porte le sens.
- **Pourquoi cela compte** : sur la page destinée au médecin, la phrase laisse croire qu'un
  dosage de DAO accompagne une malabsorption dans un tiers des cas.

### 6. `surinterprété` — l'accord des dix régimes

- **Où** : `synthese-clinique/05-alimentation.md:7`
- **Écrit** : « ils ne s'accordent tous que sur les saucissons secs, les fromages affinés, le vin
  et la bière »
- **Lu dans la source** (Sánchez-Pérez 2021) : « Only fermented foods were unanimously excluded »,
  les quatre aliments étant introduits par « i.e. » comme **exemples** d'aliments fermentés. La
  source compare dix publications, pas dix protocoles distincts.

### 7. `surinterprété` — la génétique, moitié citée

- **Où** : `README.md:18`, `synthese-clinique/03-diagnostic.md:40`
- **Écrit** : « presque aussi fréquents chez les témoins que chez les patients : 72 % contre 79 % »
- **Lu dans la source** (Duelo 2024) : 79 % et 72 % sont exacts, et la différence n'est pas
  significative. Mais c'est vrai du **portage d'au moins un variant** ; la même étude trouve
  36 % d'homozygotes chez les patients contre 9 % chez les témoins (p < 0,01), et 19 % contre 0 %
  pour rs2052129 (p < 0,001). Le dossier de recherche porte cette nuance
  (`05-genetique.md`, « un léger excès d'homozygotes ») ; la synthèse clinique et le README ne
  citent que la moitié rassurante.

### 8. `surinterprété` — le point de départ de Son 2018

- **Où** : `synthese-clinique/04-traitements.md:33`
- **Écrit** : « Score d'urticaire de 10,3 à 4,1 »
- **Lu dans la source** (texte intégral) : les valeurs sont exactes (UAS7 10,263 → 4,056), mais le
  « départ » est la **première semaine déjà sous régime**, les auteurs disant qu'une valeur avant
  régime était difficile à obtenir, et les patients continuaient leurs antihistaminiques. L'article
  donne par ailleurs un second score (USS 25,0 → 16,2) et un intervalle de départ (7,5–15,4)
  incompatible avec sa propre moyenne.

### 9. `surinterprété` — Wöhrl 2004, la moitié de la conclusion

- **Où** : `synthese-clinique/03-diagnostic.md:14` et le commentaire qui suit la table
- **Écrit** : « 5 sur 10 ont eu des symptômes », puis « La dose de 75 mg pose problème, puisqu'elle
  fait réagir une personne saine sur deux. »
- **Lu dans la source** : la conclusion des auteurs confirme les 50 %, mais le même résumé porte
  aussi « There was no difference in challenge with histamine versus challenge with placebo ».
  Omise, cette phrase change le sens : ce n'est pas seulement que la dose fait réagir, c'est que le
  placebo fait autant.

### 10. `inaccessible` — la source de l'affirmation la plus engageante

- **Où** : `synthese-clinique/01-essentiel.md:9` et `03-diagnostic.md:16`
- **Écrit** : les 59 patients de Munich, 4 réactions objectives, 5 possibles, 37 réactions au
  placebo, et « Intolérance écartée chez 50 patients (85 %) »
- **Constat** : toutes les valeurs ont été confirmées — mais par un autre chemin. Le PDF de congrès
  cité (`education.aaaai.org`) rend HTTP 403 derrière une protection anti-robot ; un vérificateur a
  retrouvé le même travail publié en revue à comité de lecture, PMID 37648152,
  DOI 10.1016/j.jaip.2023.08.030, dont le résumé porte les quatre chiffres.
- **Suite** : citer la publication, pas le PDF de congrès. Un lecteur ne peut pas ouvrir la source
  actuelle.

### 11. `inaccessible` — la méthylhistamine urinaire

- **Où** : `synthese-clinique/03-diagnostic.md:40`
- **Écrit** : « La méthylhistamine urinaire est une piste de recherche, testée chez 32 patients. »
- **Constat** : la source citée est un index de citations ukrainien (`ouci.dntb.gov.ua`) qui rend
  HTTP 403. Le vérificateur a contrôlé que l'autre source de la même ligne (Duelo 2024) ne contient
  pas un mot sur la méthylhistamine : zéro occurrence, l'étude génotype quatre variants et dose la
  DAO. Le chiffre de 32 patients reste donc invérifiable.
- **Suite** : citer la publication par son DOI ou son PMID, ou retirer le chiffre.

### 12. `hors portée` — trois valeurs non vérifiables en l'état

| Où | Ce qui manque |
| --- | --- |
| `dossier-de-recherche/11-terrains.md:19` | le critère « +20 % et +2 ng/mL » est attribué au PMID 31476322, dont le résumé ne porte aucun chiffre. Le critère **a** été retrouvé, mais dans PMC6643056, que la page pour le médecin cite déjà |
| `methode-de-recherche.md:65` | les 394 millions de documents et 11 456 dépôts de BASE : l'hôte cité est injoignable, et c'est l'ancien domaine du service ; un chiffre daté d'avril 2024 demande un instantané daté, pas une URL vive |
| `synthese-clinique/06-travaux-par-pays.md:9` | l'année de la thèse de la Charité : le dépôt `refubium.fu-berlin.de` coupe la connexion depuis cet environnement |

## Deux corrections de forme relevées au passage

- `synthese-clinique/04-traitements.md:42` : « Aucun résultat trouvé au 22 décembre 2026 » est
  adossé à une copie de registre datée du 25 octobre 2026, qui ne peut rien dire de décembre. La
  fiche est par ailleurs un miroir (`syfrah.com`) alors que l'essai a sa fiche de registre, citée
  ailleurs dans le même dossier.
- `dossier-de-recherche/20-pistes-therapeutiques.md:9` : les 12 % contre 4 % de l'essai ébastine
  ont pour dénominateurs 92 et 87, pas les 202 randomisés annoncés dans la même phrase ; et la
  revue systématique citée porte sur 943 patients **et 197 témoins**.

## Ce que cette passe ne dit pas

Elle a relu 50 affirmations sur 264. Les 214 autres n'ont pas été vérifiées, et le registre les
porte avec le même identifiant, prêtes pour les passages suivants. Elle ne dit rien non plus de ce
qui manque au dossier : une étude décisive jamais citée passerait cette vérification sans un mot.
