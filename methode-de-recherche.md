# Méthode de recherche médicale : étudier une pathologie et recouper les études

État au 22 décembre 2026. [Retour au sommaire](README.md)

> Rédigé par Claude, une IA, sans relecture médicale. Ce n’est pas un avis médical et cela ne remplace pas une consultation.

Cette méthode sert à répondre à une question médicale mal documentée : elle rassemble les études publiées dans toutes les langues accessibles, mesure leur fiabilité et en tire un dossier qu’un médecin peut utiliser. Elle suit les standards de Cochrane, l’organisme de référence des revues d’études médicales, dans leur version rapide.

**Application à ce dépôt.** Cette page décrit une méthode proposée. Son application a été partielle. Consulter les [livrables et lacunes](revue/promesses.tsv) et la [relecture du 24 décembre](revue/2026-12-24-relecture.md) avant d’interpréter les niveaux de certitude.

## Vue d’ensemble

| Étape | Ce qui en sort |
| --- | --- |
| 1. Définir la pathologie | Questions et protocole daté |
| 2. Choisir les bases | Liste des bases par langue |
| 3. Chercher dans chaque langue | Journal de recherche |
| 4. Trier et extraire | Fiches d’études, exclusions motivées |
| 5. Évaluer chaque étude | Risque de biais par résultat |
| 6. Recouper les études | Certitude de chaque conclusion |
| 7. Porter au médecin | Dossier d’une page |

Le tri fait souvent découvrir de nouvelles études citées : on relance alors la recherche avant de passer à l’évaluation.

## Étape 1 : définir la pathologie et poser les questions

Une recherche échoue souvent parce que la maladie n’a pas de nom unique. Avant de chercher, il faut lister tous ses noms, puis découper « comment la soigner » en questions séparées, car chacune se prouve avec un type d’étude différent.

1. **Lister les noms** : terme courant, terme médical, anciens noms, sigles, et le nom utilisé par ceux qui contestent la maladie.
2. **Écrire la définition de travail** : symptômes, délai d’apparition, critères retenus, et ce qui l’exclut.
3. **Lister les maladies qui lui ressemblent**, pour ne pas mélanger leurs études avec les siennes.
4. **Écrire chaque question au format PICO** : patients, intervention, comparaison, résultat mesuré.
5. **Figer ces choix dans un protocole daté** avant de lire les résultats, pour ne pas trier les études selon ce qu’elles concluent.

| Question | Meilleure étude pour y répondre | À défaut |
| --- | --- | --- |
| Combien de personnes sont touchées ? | Enquête locale récente sur un échantillon tiré au sort | Échantillon non aléatoire, série de cas |
| Ce test détecte-t-il la maladie ? | Étude comparant le test à une référence fiable, en aveugle | Étude cas-témoins |
| Comment évolue-t-elle sans traitement ? | Suivi de patients dès le début de la maladie | Série de cas |
| Ce traitement aide-t-il ? | Revue systématique d’essais randomisés ou d’essais sur un seul patient (N-of-1) | Essai randomisé isolé, puis cohorte comparative |
| Est-il risqué ? | Mêmes études, plus la surveillance après mise sur le marché | Série de cas |
| Quel est le mécanisme ? | Études biologiques et génétiques | Raisonnement seul : le niveau de preuve le plus bas pour décider d’un soin |

Les cinq premières lignes suivent la [grille d’Oxford 2011](https://education.asht.org/sites/default/files/CEBM-Levels-of-Evidence-2.1.pdf). Elle place les essais N-of-1 au plus haut niveau, ce qui compte ici : c’est une des façons les plus solides de savoir si un traitement marche pour une personne précise.

## Étape 2 : où chercher

Aucun moteur ne couvre tous les pays. La recherche commence par le socle mondial, puis passe par les bases de chaque langue, car une partie des études n’existe que là. Sur un sujet de médecine chinoise, [115 essais sur 119](https://pmc.ncbi.nlm.nih.gov/articles/PMC3816048) ne se trouvaient que dans des bases chinoises. Sur un autre sujet, les mêmes bases [n’ont rien changé au résultat](https://pmc.ncbi.nlm.nih.gov/articles/PMC4374381/) : l’effort par langue se règle donc selon ce que rapporte un premier essai.

### Socle mondial

| Base | Ce qu’elle apporte | Accès |
| --- | --- | --- |
| PubMed | Articles biomédicaux, surtout en anglais | Gratuit |
| [Europe PMC](https://www.ebi.ac.uk/training/online/courses/europepmc-quick-tour/what-is-europe-pmc/) | Tous les résumés de PubMed, plus des prépublications, des thèses et des brevets | Gratuit |
| CENTRAL (Cochrane) | Essais cliniques, base [obligatoire pour Cochrane](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-04) avec MEDLINE et Embase | Recherche à confirmer ; la France n’est pas dans la [liste des pays à accès national](https://cochranelibrary.com/help/access) au texte complet |
| Embase | Revues européennes et pharmacologie | Abonnement, via une bibliothèque universitaire |
| [Epistemonikos](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5624441/) | Revues systématiques, interrogeable en 9 langues dont le français | Gratuit |
| [Global Index Medicus](https://guides.lib.uw.edu/hsl/gim) (OMS) | Cinq index régionaux : Afrique, Méditerranée orientale, Asie du Sud-Est, Pacifique occidental, Amérique latine | Gratuit |
| ClinicalTrials.gov et [ICTRP](https://www.who.int/tools/clinical-trials-registry-platform/network/data-providers) (OMS) | Essais en cours ou jamais publiés ; ICTRP réunit 20 registres. Cochrane demande de les interroger séparément | Gratuit |
| [Bibliothèque GIN](https://g-i-n.net/international-guidelines-library) | Recommandations médicales de nombreux pays | Gratuit |

### Universités et thèses

Interroger chaque site d’université un par un est impossible. Des moteurs rassemblent leurs dépôts :

- [BASE](https://base.ub.uni-bielefeld.de/about_sources_english.html) : 394 millions de documents venant de 11 456 dépôts et éditeurs, au dernier relevé consulté (avril 2024).
- CORE et [OATD](https://uwaterloo.ca/library/find-and-use-resources/theses-and-dissertations), ce dernier pour les thèses de plus de 1 000 établissements.
- [EThOS](https://bl.uk/collection/ethos) : plus de 650 000 thèses britanniques, de nouveau en ligne depuis juillet 2026.

Deux portails souvent cités ne servent plus. [DART-Europe](https://www.ucl.ac.uk/library/dart-europe-e-theses-portal-has-closed-down) a fermé le 3 février 2025. Le moteur mondial de thèses NDLTD est [hors ligne pour refonte](https://groups.google.com/a/ndltd.org/d/msgid/etd/d6f304f1-f244-4fdf-a62e-7f21892fb7dcn%40ndltd.org), avec une version de test partielle.

### Bases par langue et par région

| Langue ou région | Bases | Accès et remarques |
| --- | --- | --- |
| Français | [LiSSa](https://www.cismef.org/cismef/wp/wp-content/uploads/pdf/Kerdelhue2021.pdf), theses.fr, DUMAS (thèses d’exercice de médecine), HAL | Gratuit ; LiSSa compte plus de 1,3 million d’articles |
| Allemand | [LIVIVO](https://www.zbmed.de/fileadmin/user_upload/Downloads/Flyer/LIVIVO_Flyer_Datenbanken_englisch_Online_12_2022.pdf), registre AWMF des recommandations | LIVIVO traduit les termes clés d’une langue à l’autre |
| Espagnol, portugais | [LILACS, SciELO, IBECS, Redalyc](https://pmc.ncbi.nlm.nih.gov/articles/PMC2584035), Dialnet, La Referencia, BDTD (thèses du Brésil) | SciELO et Redalyc en accès libre |
| Chinois | [CNKI, Wanfang, VIP, SinoMed](https://pmc.ncbi.nlm.nih.gov/articles/PMC4374381/) | Résumés gratuits et texte payant, sauf SinoMed, sur abonnement (relevé de 2015) |
| Japonais | J-STAGE, CiNii Research, [Ichushi-Web](https://www.lib.u-tokyo.ac.jp/en/node/47386) | Ichushi-Web demande un compte d’établissement |
| Coréen | KoreaMed, [KMbase, RISS, KISS, DBpia](https://pmc.ncbi.nlm.nih.gov/articles/PMC2644266/table/T1) | Accès à confirmer |
| Russe | [CyberLeninka](https://cyberleninka.ru/), [eLIBRARY.RU](https://pmc.ncbi.nlm.nih.gov/articles/PMC8551945) | CyberLeninka en accès libre |
| Turc | [TR Dizin](https://trdizin.gov.tr/en/), DergiPark | Articles consultables sur DergiPark |
| Arabe, persan | Index de la Méditerranée orientale (dans Global Index Medicus), SID pour l’Iran | SID à confirmer |
| Asie du Sud et du Sud-Est | [Garuda, Vietnam Journals Online, PakMediNet](https://www.lib.unb.ca/sites/default/files/media/documents/Databases%20covering%20research%20outputs%20from%20the%20global%20south%20AG%202024-05-03.pdf) et les portails du Népal, du Bangladesh et du Sri Lanka | Recherche gratuite |
| Afrique | African Index Medicus (dans Global Index Medicus), African Journals Online | Recherche gratuite |
| Autres langues d’Europe | Pas de base nationale vérifiée ; passer par BASE, Europe PMC et une recherche web dans la langue | À compléter si le premier essai donne des résultats |

OpenAlex, souvent présenté comme mondial, [indexe très mal le chinois](https://arxiv.org/pdf/2507.19302). Il ne remplace pas CNKI ou Wanfang.

## Étape 3 : comment chercher

La recherche doit pouvoir être refaite à l’identique par quelqu’un d’autre. Elle suit toujours le même ordre.

1. **Chercher d’abord les recommandations et les revues systématiques** (GIN, Epistemonikos). Elles donnent le vocabulaire et une première liste d’études.
2. **Construire l’équation par blocs** : les noms de la maladie reliés par OU, puis le mécanisme, puis le traitement ou le test, les blocs étant reliés par ET. Commencer avec le premier bloc seul si le sujet est rare.
3. **Ajouter les mots-clés officiels** de chaque base (MeSH dans PubMed) aux mots libres, sans compter sur eux seuls.
4. **Traduire avec les mots des auteurs**, pas mot à mot : prendre les termes dans les titres d’articles publiés dans la langue, et garder aussi les sigles anglais.
5. **Ne poser aucun filtre de langue ni de statut d’essai**, comme le [demande Cochrane](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-04).
6. **Remonter et descendre les citations** de chaque étude retenue, puis recommencer avec les nouvelles. C’est [recommandé pour les sujets difficiles à chercher](https://orca.cardiff.ac.uk/168882/1/bmj-2023-078384.full.pdf), jamais comme seule méthode.
7. **Écrire aux auteurs** quand un essai enregistré n’a pas de résultat publié. L’envoi se fait avec l’accord de la personne qui mène l’étude.

**Quand s’arrêter dans une langue** : quand la recherche retrouve toutes les études déjà connues dans cette langue et qu’un tour de citations n’apporte plus rien de nouveau.

**Lire une langue qu’on ne parle pas** : la traduction automatique suffit pour les chiffres. Un test sur neuf langues a donné [près de 90 % d’accord](https://www.fiercehealthcare.com/hospitals-health-systems/study-google-translate-accurate-enough-for-abstracting-data) avec des lecteurs natifs, et moins bien sur les nuances. Les chiffres clés se revérifient donc dans le texte d’origine, et une conclusion qui repose sur une seule étude traduite est signalée comme telle.

**Journal de recherche**, une ligne par recherche, d’après la liste [PRISMA-S](https://pmc.ncbi.nlm.nih.gov/articles/PMC8270366) : base et plateforme, date, équation exacte, filtres, nombre de résultats, nombre gardé après doublons.

## Étape 4 : trier et extraire

Chaque étude trouvée finit dans une de trois listes : retenue, exclue avec une raison écrite, ou en attente (texte introuvable ou non traduit). Rien ne disparaît sans trace.

- **Deux lectures indépendantes** du texte complet décident de l’inclusion. C’est [obligatoire chez Cochrane](https://www.cochrane.org/fr/authors/handbooks-and-manuals/mecir-manual/standards-conduct-new-cochrane-intervention-reviews-c1-c75/performing-review-c24-c75/selecting-studies-include-review-c39-c42). Quand Claude fait le tri, une personne relit au moins les études retenues et un échantillon des exclues.
- **Une étude compte une fois**, même publiée dans trois articles ou deux langues.
- **Une étude aux résultats mal rapportés reste incluse** et le défaut est noté. L’écarter fausserait le bilan.
- **Chaque étude retenue est cherchée dans la base Retraction Watch**, [publiée par Crossref](https://crossref.org/documentation/retrieve-metadata/retraction-watch/) et mise à jour chaque jour ouvré, pour écarter les articles rétractés.

**Fiche par étude** : référence et lien, pays et langue, type d’étude, nombre de patients, critères de diagnostic utilisés, intervention et comparaison, résultat chiffré avec sa marge d’erreur, effets indésirables, financement et liens d’intérêts, limites relevées, phrase d’origine citée pour chaque chiffre clé.

## Étape 5 : évaluer chaque étude

Une étude publiée peut être fausse ou biaisée. Chaque type d’étude a sa grille de contrôle, et on note le risque de biais pour chaque résultat, pas seulement pour l’article.

| Type d’étude | Grille | Ce qu’on vérifie d’abord |
| --- | --- | --- |
| Essai randomisé | [RoB 2](https://www.doi.org/10.1136/bmj.l4898) | Tirage au sort, aveugle, patients perdus de vue, résultats choisis après coup |
| Étude comparative non randomisée | [ROBINS-I](https://www.bristol.ac.uk/population-health-sciences/centres/beam-centre/barr/riskofbias/) | Différences entre les groupes au départ |
| Effet d’une exposition (aliment, médicament) | [ROBINS-E](https://www.bristol.ac.uk/population-health-sciences/centres/beam-centre/barr/riskofbias/) | Mesure de l’exposition, facteurs de confusion |
| Test de diagnostic | [QUADAS-3](https://www.bristol.ac.uk/population-health-sciences/projects/quadas/quadas-3/), version de février 2026 qui succède à QUADAS-2 | Référence utilisée pour dire qui est malade |
| Cas isolé, série de cas, étude de fréquence, revue systématique | [Grilles JBI](https://jbi.global/critical-appraisal-tools) | Critères de diagnostic, sélection des patients |

Trois signaux d’alerte se notent à part, quel que soit le type d’étude : un financement par le vendeur du produit testé, un groupe de moins de 30 patients (seuil pratique choisi ici, pas une norme) et l’absence de groupe de comparaison.

## Étape 6 : recouper les études

Recouper, c’est regrouper les études qui répondent à la même question, puis dire à quel point on peut croire l’ensemble. Compter les études « pour » et « contre » selon leur significativité statistique est à proscrire : Cochrane avertit que cela [peut mener à la mauvaise conclusion](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-12).

1. **Regrouper** par question PICO, puis par critère de diagnostic. Deux études qui définissent la maladie autrement ne parlent pas forcément des mêmes patients.
2. **Combiner les chiffres** par méta-analyse si patients, traitements et mesures sont comparables.
3. **Sinon, résumer sans méta-analyse** : étendue et médiane des effets, ou nombre d’études allant dans chaque sens, en suivant les neuf points de [SWiM](https://pmc.ncbi.nlm.nih.gov/articles/PMC7190266/).
4. **Expliquer les désaccords** : dose, durée, critères de diagnostic, aveugle, financement. Un désaccord inexpliqué fait baisser la certitude.
5. **Noter la certitude** de chaque conclusion avec [GRADE](https://www.cochrane.org/zh-hant/authors/handbooks-and-manuals/handbook/current/chapter-14).
6. **Tester la causalité** quand il n’y a que des observations, avec les neuf points de vue de [Bradford Hill](https://link.springer.com/article/10.1007/s10654-020-00703-7), dont l’ordre dans le temps, l’effet de la dose et la constance entre études. Ce sont des repères, pas une liste à cocher.

| Certitude GRADE | Point de départ | Ce qui la fait baisser | Ce qui la fait monter |
| --- | --- | --- | --- |
| Élevée, modérée, faible ou très faible | Élevée pour des essais randomisés, en général faible pour les autres études | Biais, résultats incohérents, patients différents de ceux visés, imprécision, études négatives non publiées | Effet très grand, effet qui suit la dose, biais qui auraient joué en sens inverse |

Pour parler à un médecin français, on donne aussi l’équivalent [HAS](https://www.has-sante.fr/upload/docs/application/pdf/2013-06/etat_des_lieux_niveau_preuve_gradation.pdf) : grade A (preuve établie), B (présomption), C (faible niveau de preuve) ou accord d’experts.

## Étape 7 : du résultat au soin

Une revue d’études ne soigne personne directement. Elle donne à un médecin ce qui lui manque pour décider : les options, leur niveau de preuve et leurs risques.

**Dossier pour le médecin**, une page, avec les références derrière :

- les maladies à écarter d’abord, et l’examen qui écarte chacune ;
- les options de prise en charge, chacune avec sa certitude GRADE, son bénéfice chiffré et ses risques ;
- les examens sans valeur démontrée, pour éviter des frais inutiles ;
- les questions restées sans réponse et les essais qui recrutent.

**Tester sur une seule personne** : quand la preuve générale manque, un médecin peut organiser un [essai N-of-1](https://www.bmj.com/content/350/bmj.h1793). La personne alterne plusieurs fois traitement et placebo, dans un ordre tiré au sort et si possible en aveugle, avec des pauses entre les périodes. Il convient à une maladie stable et à un traitement dont l’effet apparaît et disparaît vite.

**Limites de sécurité** : ce travail ne pose pas de diagnostic et ne modifie aucun traitement. Un régime d’éviction long ou un test de provocation se fait avec un médecin ou un diététicien, jamais seul à partir de ce document.

## Application à l’histamine

Le premier problème est le nom. Les médecins ne classent pas ce trouble parmi les allergies : ils parlent d’intolérance à l’histamine, et une partie d’entre eux conteste même ce terme. Chercher « allergie à l’histamine » passe donc à côté de l’essentiel.

### Questions à traiter

1. **Existence et définition** : en double aveugle, les personnes atteintes réagissent-elles à l’histamine avalée plus que des témoins ?
2. **Diagnostic** : que valent le dosage de la DAO (l’enzyme qui dégrade l’histamine), les tests génétiques, le test cutané et le test de provocation ?
3. **Traitement** : quel effet ont le régime pauvre en histamine, les compléments de DAO, les antihistaminiques et les autres options ?
4. **Causes et facteurs aggravants** : maladies digestives, médicaments, alcool, microbiote, génétique.
5. **Aliments** : quelles teneurs en histamine ont été mesurées, et comment varient-elles avec la conservation ?
6. **Maladies à écarter** : la [recommandation germanophone de 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8511827) cite notamment la mastocytose, l’urticaire, la maladie cœliaque, l’intolérance au lactose, la malabsorption du fructose et les maladies inflammatoires de l’intestin.

### Termes de recherche

| Langue | Termes | D’où vient le terme |
| --- | --- | --- |
| Anglais | histamine intolerance, histaminosis, adverse reactions to ingested histamine, diamine oxidase deficiency | [Recommandation de 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8511827), [revue russe de 2024](https://www.nogr.org/jour/article/download/2820/2420) |
| Français | intolérance à l’histamine, fausses allergies alimentaires de mécanisme histaminique | [Revue Française d’Allergologie, 2017](https://ouci.dntb.gov.ua/works/4MgVoZN9) |
| Allemand | Histaminunverträglichkeit, Histaminintoleranz | [Registre AWMF 061-030](https://register.awmf.org/assets/guidelines/061-030l_S1_Vorgehen-bei-Verdacht-auf-Unvertraeglichkeit-gegenueber-oral-aufgenommenem-Histamin_2022-03.pdf) |
| Espagnol | histaminosis, déficit de DAO, intolerancia a la histamina | [Résumé de congrès, 2018](https://dialnet.unirioja.es/descarga/articulo/6595863.pdf) |
| Polonais | nietolerancja histaminy | [Recommandations polonaises, 2023](https://www.termedia.pl/Wytyczne-diagnostyki-i-postepowania-w-nietolerancji-histaminy,123,51503,0,0.html) |
| Russe | непереносимость гистамина, гистаминоз, недостаточность диаминоксидазы | [Revue de 2024](https://www.nogr.org/jour/article/download/2820/2420) |
| Turc | histamin intoleransı | [Revue de 2024](https://dergipark.org.tr/en/pub/igusabder/article/1377431) |
| Chinois | 组胺不耐受 | Traduction à confirmer |
| Japonais | ヒスタミン不耐症 | Traduction à confirmer |
| Coréen | 히스타민 불내증 | Traduction à confirmer |
| Arabe | عدم تحمل الهيستامين | Traduction à confirmer |
| Persan | عدم تحمل هیستامین | Traduction à confirmer |
| Portugais, italien | intolerância à histamina ; intolleranza all’istamina | Portugais confirmé par un [titre de 2024](https://doi.org/10.59290/978-65-6029-105-8.3) ; italien à confirmer |

**Piège du sigle DAO** : il désigne aussi une autre enzyme, la D-amino-acide oxydase. Une [revue sur l’intolérance à l’histamine](https://pubmed.ncbi.nlm.nih.gov/32824107/) est ainsi classée dans PubMed sous la mauvaise enzyme. Le mot-clé MeSH correct est [Amine Oxidase (Copper-Containing)](https://meshb.nlm.nih.gov/record/ui?ui=D006631), et il faut toujours y ajouter les mots libres.

Équation de départ pour PubMed. Testée le 22 décembre 2026, elle donne 256 articles et retrouve les 8 articles de référence déjà repérés :

```
("histamine intolerance"[tiab] OR histaminosis[tiab]
 OR "ingested histamine"[tiab] OR "dietary histamine"[tiab]
 OR "low-histamine diet"[tiab] OR "diamine oxidase deficiency"[tiab]
 OR ("Amine Oxidase (Copper-Containing)"[Mesh] AND "Food Intolerance"[Mesh]))
```

### Ordre de travail

1. **Recommandations et revues.** Comparer d’abord les textes allemand (2021) et polonais (2023) : le premier refuse le mot « intolérance » et juge le dosage sanguin de la DAO sans valeur diagnostique. Le registre AWMF classe la version de 2021 comme expirée ; sa mise à jour est [annoncée depuis août 2026](https://www.awmf.org/aktuelles/awmf-aktuell/vorgehen-bei-verdacht-auf-unvertraeglichkeit-gegenueber-histamin-in-nahrungsmitteln-/-nahrungshistamin), sans date de parution. Chercher la nouvelle version avant de citer l’ancienne.
2. **Socle mondial**, questions 1 à 3, avec l’équation ci-dessus.
3. **Registres d’essais**, pour les essais en cours ou jamais publiés.
4. **Langues déjà productives** au premier essai : allemand, espagnol, français, polonais, portugais, russe, turc.
5. **Langues à confirmer** : chinois, japonais, coréen, arabe, persan, italien. Ces termes ne donnent aucun titre dans OpenAlex : passer par les bases de chaque pays. Valider d’abord le terme sur un article publié dans la langue.
6. **Thèses et dépôts d’universités** avec BASE, CORE, OATD, theses.fr et DUMAS.
7. **Citations** des études retenues, puis questions 4 à 6.
8. **Évaluation, recoupement et dossier pour le médecin.**

**Livrables attendus** : le journal de recherche, le tableau des études, une synthèse par question avec sa certitude, et le dossier d’une page.

## Limites du dossier initial et compléments ultérieurs

Un lecteur accorde à un document le crédit de la méthode qu'il annonce. Celle-ci a été écrite en
même temps que le dossier, et plusieurs de ses livrables n'existent pas. Le relevé complet, une
ligne par promesse, est dans [revue/promesses.tsv](revue/promesses.tsv) ; l'essentiel :

- **Le dossier initial n’avait pas de protocole fixé avant la lecture des résultats.** Le dossier a été écrit en
  deux jours, les questions arrêtées en cours de route. Cette promesse-là ne peut pas être tenue
  après coup : elle vaut pour le prochain dossier, pas pour celui-ci.
- **Le journal initial n’est pas au format PRISMA-S.** Les bases, les dates et les langues
  sont données en prose ; l'équation exacte de chaque recherche, le nombre de résultats et le
  nombre gardé après doublons manquent, donc la recherche ne peut pas être refaite à l'identique.
- **Les grilles de risque de biais ne sont remplies sur aucune étude.**
  [revue/etudes.tsv](revue/etudes.tsv) nomme la grille attendue et le risque jugé pour les études
  qui portent les conclusions les plus engageantes, ce qui n'est pas la même chose que d'avoir
  rempli RoB 2 ou QUADAS-3.
- **Les motifs d’exclusion ne sont disponibles que pour certaines recherches.** Les sélections sur la
  [DAO orale](revue/selection-dao.tsv) et la [veille alimentaire](revue/tri-veille.tsv) conservent les décisions.
  La [recherche internationale sur la SIGHI](revue/recherche-referentiels.md) du 28 décembre 2026
  documente les douze requêtes principales, les 274 notices après dédoublonnage et les accès complémentaires.
  Ces relevés ne reconstituent pas les recherches antérieures.
- **La première vérification en aveugle a eu lieu le 23 décembre 2026**, et elle est partielle : 50
  affirmations sur 264, par des agents et non par une personne
  ([verdict](revue/2026-12-23-verdict.md)). La relecture humaine que cette méthode exige reste à
  faire.

## Limites de la méthode

- **« Toutes les langues et toutes les universités » reste un objectif, pas une garantie.** Les bases payantes (Embase, Ichushi-Web, SinoMed) et beaucoup de textes complets demandent l’aide d’une bibliothèque universitaire.
- **Claude ne remplace pas les relecteurs.** Les organismes de référence demandent [une supervision humaine et une déclaration de l’usage de l’IA](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594113/). Le rapport final dira quelles étapes ont été faites par IA et ce qu’une personne a relu.
- **C’est une revue rapide, pas une revue Cochrane complète.** Elle suit les [recommandations pour revues rapides](https://bmj.com/content/384/bmj-2023-076335), dont celle d’associer des patients et des soignants au choix des questions.
- **Une absence d’étude n’est pas une preuve d’absence.** Elle s’écrit « aucune étude trouvée dans telles bases, à telle date ».

Les sources sont en lien dans le texte. Les bases sans lien ou marquées « à confirmer » n’ont pas été ouvertes pendant ce travail.
