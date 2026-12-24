# Comment tester ces hypothèses chez l’humain

Dossier de recherche, partie 21 sur 24. État au 24 décembre 2026. [Retour au sommaire](../README.md)

> Rédigé par une IA, sans relecture médicale. Ce n’est pas un avis médical et cela ne remplace pas une consultation.

**Question principale.** Parmi les adultes adressés pour des symptômes qu’ils attribuent à l’histamine alimentaire, quelle proportion présente une réponse objective et reproductible à l’histamine seule, dans une comparaison en aveugle avec un placebo ?

Il s’agit d’un projet de recherche à discuter avec une équipe clinique et des représentants de patients. Il n’a été ni approuvé ni enregistré. **Ne jamais réaliser de provocation soi-même.** Une telle étude demanderait un avis éthique, un consentement éclairé, une équipe spécialisée capable de traiter immédiatement une réaction grave et des règles d’arrêt définies à l’avance.

## Ce que les études antérieures changent

- Dans la [série de Munich](https://pubmed.ncbi.nlm.nih.gov/37648152/), les auteurs classent 4 cas sur 59 comme plausibles, 5 comme possibles et en écartent 50. Les 37 réactions sous placebo ne forment pas un quatrième groupe à additionner. Les quatre cas plausibles n’ont pas fait l’objet d’une confirmation indépendante dans le résumé.
- Chez [dix volontaires saines](https://pubmed.ncbi.nlm.nih.gov/15603203/), cinq ont réagi sous histamine et aucune sous placebo. Une réaction isolée peut donc survenir sans antécédent d’intolérance. Cette petite série ne définit aucun seuil individuel de sécurité.
- Dans un [essai autrichien](https://pubmed.ncbi.nlm.nih.gov/21165702/), les symptômes individuels se reproduisaient mal après sélection sur une première réaction en ouvert. D’où l’importance de fixer le critère avant de connaître les résultats et de rapporter séparément les scores globaux.

## Recrutement et précision

À titre de **scénario**, 4/59 correspondent à 6,8 % des personnes examinées, avec un intervalle de confiance de Wilson à 95 % de 2,7 à 16,2 %. Si la proportion était identique, obtenir **30 cas en moyenne** demanderait environ **443 personnes évaluables** (30 × 59 / 4, arrondi à l’entier supérieur). Avec 250 à 300 personnes, on en attendrait environ 17 à 20. Le calcul se reproduit avec `make quantifier`.

Ce chiffre ne garantit pas 30 cas et ne constitue pas un calcul de puissance. La répétition du test, les exclusions et les abandons peuvent réduire le rendement. Avant une étude confirmatoire, une phase pilote doit estimer la faisabilité et les données manquantes. La précision recherchée pour la proportion principale déterminera l’effectif final.

## Décisions à enregistrer avant la première inclusion

1. **Population.** Recrutement consécutif sans sélection sur la DAO, le génotype ou la réponse préalable au régime. Documenter les motifs de non-inclusion et les autres diagnostics recherchés par l’équipe.
2. **Comparaison.** Ordre randomisé en double aveugle, placebo comparable, conditions répétées et critères d’arrêt médicaux. Prévoir une fenêtre d’observation justifiée, l’évaluation de l’aveugle et une analyse des effets d’ordre. Aucun schéma de provocation n’est proposé au lecteur.
3. **Critère principal.** Définir les signes objectifs, leur seuil et leur fenêtre temporelle. Exiger une réponse concordante lors de deux évaluations sous histamine et son absence sous placebo. Faire classer les épisodes en aveugle par des évaluateurs indépendants.
4. **Dénominateurs.** Publier le nombre de personnes adressées, éligibles, incluses, évaluables, positives, négatives ou indéterminées et les événements indésirables. Rapporter la proportion parmi les évaluables avec son intervalle. Donner aussi les bornes parmi tous les inclus en comptant successivement les indéterminés comme négatifs puis positifs.
5. **Critères secondaires.** Décrire les symptômes rapportés, le retentissement et les réactions sous placebo. Un résultat négatif au critère principal laisse entière la question de la cause des symptômes.

## Examiner les mécanismes sans confondre association et diagnostic

Comparer les cas reproductibles, les patients symptomatiques sans réponse spécifique et, pour les mesures non invasives pertinentes, des témoins sans symptômes. Garder les résultats indéterminés visibles. Prévoir des analyses tenant compte des différences d’âge, de sexe, d’alimentation et de traitements.

| Piste de la [fiche 19](19-hypotheses.md) | Question secondaire | Limite |
| --- | --- | --- |
| Passage intestinal (H1) | Les mesures de perméabilité diffèrent-elles entre les deux groupes symptomatiques ? | Une mesure indirecte ne prouve pas le passage de l’histamine. |
| Microbiote (H2) et production locale (H5) | Les marqueurs de production concordent-ils avec les symptômes ? | La présence d’un gène ou d’une enzyme ne quantifie pas le flux d’histamine. |
| Mastocytes (H3) | Existe-t-il un écart de médiateurs lors d’épisodes spontanés documentés ? | Une tryptase basale élevée ne suffit pas à documenter une activation aiguë. |
| HNMT et DAO (H4 et H6) | Un marqueur améliore-t-il la prédiction au-delà de l’histoire clinique ? | Les rapports urinaires de métabolites sont exploratoires. Ils ne mesurent pas directement la part de chaque voie. |

Limiter les analyses secondaires préspécifiées, publier les autres comme exploratoires et prévoir une validation dans une cohorte indépendante. Les prélèvements invasifs demanderaient une justification éthique distincte. Un groupe de 30 personnes ne suffit pas pour examiner simultanément des dizaines de marqueurs ou des variants rares.

Pour préparer une consultation, utiliser le [journal d’épisodes spontanés](../synthese-clinique/02-page-pour-le-medecin.md). Il n’implique aucune exposition volontaire.

---

Précédent : [Les pistes thérapeutiques qui tiennent mécaniquement](20-pistes-therapeutiques.md)\
Suivant : [L’audit des sources mondiales](22-audit-des-sources-mondiales.md)\
[Sommaire](../README.md)
