# Recherche internationale sur la SIGHI

**La SIGHI est une référence pratique dont les usages varient.** Parmi les 48 documents du [répertoire international](referentiels-internationaux.md), sept citent l’association. Trois citent une version précise de la liste de compatibilité, deux la fiche d’éviction et deux le site. Une citation peut servir à proposer une aide, à comparer les exclusions ou à contester leur pertinence. Aucun passage vérifié ne mesure la capacité des notes de 0 à 3 à prédire les symptômes après une portion définie.

> Recherche du 28 décembre 2026 avec l’aide de l’IA, sans validation médicale. Elle complète les [premières recherches sur la SIGHI](regime-sighi.md). Les documents ne constituent pas une prescription.

## Refaire la recherche ou vérifier une décision

| Fichier | Ce qu’on peut vérifier |
| --- | --- |
| [12 requêtes et effectifs (JSON)](requetes-referentiels.json) | Expressions exactes, bases et nombre de résultats au moment du relevé. |
| [Tri des 274 notices (TSV)](tri-referentiels.tsv) | Une ligne par notice avec ses identifiants, ses requêtes d’origine, les éléments examinés, la décision et son motif. |
| [Journal des 335 accès complémentaires (TSV)](journal-international.tsv) | Recherches régionales, contrôles ciblés, documents retenus ou écartés et accès impossibles. Les URL conservent les paramètres de recherche. |
| [Répertoire des 48 documents (JSON)](../data/referentiels.json) | Pays, année, sujet, type, mention de la SIGHI, portée, limite et lien vers la source. |

Les deux questions ont des périmètres différents. Le tri des notices recherche une **mention explicite de la SIGHI**. Le répertoire compare aussi les **approches alimentaires utilisées dans différents pays**, même lorsque le document ne cite pas la SIGHI. Il reprend les 16 documents déjà publiés et les 32 nouveaux documents marqués « retenu » dans le journal. Ce dernier consigne des accès qui peuvent se recouper avec les notices. Additionner les lignes des deux fichiers compterait des documents plusieurs fois.

## Comment les 274 notices ont-elles été obtenues ?

La recherche principale n’imposait ni limite de date, ni pays, ni langue de publication. Les termes choisis favorisent toutefois l’anglais. Ils couvrent le sigle, les noms et domaines de l’association, l’intolérance à l’histamine, l’histamine ingérée et plusieurs appellations des régimes d’éviction. La recherche Europe PMC inclut des variantes allemandes, espagnoles, portugaises, françaises et polonaises.

| Base | Résultats bruts | Traitement |
| --- | ---: | --- |
| PubMed (PM) | 228 | Titres et résumés. PubMed n’a pas reconnu les expressions exactes « histamine elimination diet » et « histamine exclusion diet ». |
| Europe PMC (EP) | 227 | Titres, résumés et recherche ciblée de mentions dans l’index. Deux identifiants renvoient à la même publication, PMID 43129251 et PMC13825884. |
| ClinicalTrials.gov (CT) | 13 | Contrôle du contenu public des 13 enregistrements. Aucun ne nomme explicitement la SIGHI dans les champs examinés. |
| OpenAlex (OA0 à OA8) | 51 | Neuf requêtes, 17 identifiants distincts. Quatre DOI étaient déjà présents, soit 13 notices supplémentaires. |

Les identifiants PMID, PMCID et DOI ont permis de rapprocher les résultats des trois premières bases, soit 261 notices. L’ajout d’OpenAlex porte le total à **274 notices**. Les colonnes `origines` et `openalex` conservent les recoupements. L’alias Europe PMC est enregistré dans le fichier des requêtes.

Une notice n’équivaut pas à une étude indépendante. Les prépublications et les articles définitifs gardent leurs propres identifiants. Par exemple, PPR746563 et PMID 38769188 décrivent le même travail. Les versions allemande et anglaise de l’avis sur les soins à domicile comptent pour deux notices et un seul document du répertoire.

### Jusqu’où la lecture est-elle allée ?

Le tri combine une recherche de chaînes de caractères et l’examen des passages repérés. Il cible notamment `SIGHI`, `Swiss Interest Group`, `Schweizerische Interessengemeinschaft`, `histaminintoleranz.ch` et `mastzellaktivierung.info`, sans distinction de casse. Les noms d’auteurs et de lieux peuvent donner de faux résultats. Les citations dans des images, les annexes manquantes et les liens incomplets peuvent échapper au repérage.

| Portée indiquée dans le tri | Notices | Contenu accessible |
| --- | ---: | --- |
| BioC | 95 | Passages et commentaires de références disponibles dans la version structurée de PubMed Central. |
| PMC HTML | 21 | Texte de la page de l’article et cibles des liens. |
| Texte | 8 | Autres textes accessibles chez l’éditeur ou dans un dépôt. |
| Registre | 13 | Fiches publiques d’essais, sans garantie d’accès aux menus ou annexes. |
| Résumé | 126 | Résumé bibliographique, y compris les prépublications et une lettre indexée. |
| Références | 4 | Titre et références disponibles dans Crossref. |
| Extrait | 2 | Début d’une lettre ou page de garde d’un recueil. |
| Titre | 5 | Pas de résumé exploitable retrouvé. |

Chaque ligne reçoit une seule portée. Même les textes accessibles peuvent se limiter à une communication courte ou à un avis de retrait. Sur les 118 identifiants PMC, le recueil PMC7159716 est classé « extrait » et PMC13201684 « résumé ». Les contrôles complémentaires sur les 23 notices initialement limitées au titre ont apporté des éléments pour 18 d’entre elles.

### Que signifient les décisions ?

- **11 notices contiennent une mention confirmée.** Elles correspondent aux sept documents cités dans la [synthèse internationale](referentiels-internationaux.md), à une traduction, à une lettre et à deux dépôts techniques. Après regroupement de la traduction, on compte dix documents différents.
- **253 notices portent la mention « non-repéré ».** Le nom de la SIGHI n’a pas été retrouvé dans les éléments accessibles. Un protocole peut utiliser la liste sans la nommer.
- **Sept notices sont écartées.** Quatre homonymes, dont deux citations de l’auteur « Sighi M », deux sujets sans rapport et un retrait.
- **Trois notices restent incertaines.** Elles sont détaillées ci-dessous. Elles ne sont comptées ni comme citations confirmées ni comme absences de citation.

Dans une [lettre de 2024](https://doi.org/10.1055/a-2381-3875), une généraliste cite aussi la liste, sans préciser l’édition. Elle s’interroge sur le thé vert, le thé noir et la vitamine B9. Seul le texte indexé de la question a été vérifié.

Les deux dépôts d’Olga Lavinda utilisent la SIGHI pour [comparer des ingrédients de préparations infantiles, p. 3 et 14](https://zenodo.org/records/19391415) et [documenter une base de données, p. 2 et 3](https://zenodo.org/records/19423468). Ces usages ne donnent aucune mesure de tolérance chez les nourrissons et ne permettent pas de choisir une préparation.

| Mention incertaine | Ce qui manque pour conclure |
| --- | --- |
| [Recueil de congrès de 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC7159716/) | Europe PMC retrouve le sigle seul. La page de garde ne permet pas de l’attribuer à l’association. |
| [Chapitre sur l’intolérance à l’histamine](https://doi.org/10.37247/pan.1.2021.10) | OpenAlex retrouve le nom anglais complet. Le résumé ne donne pas le passage ni la référence citée. |
| [Consultation publique de l’EFSA sur l’iode](https://doi.org/10.2903/sp.efsa.2014.en-589) | Le sigle apparaît dans l’index. Le texte de la contribution et son auteur restent à vérifier. |

## Quelles régions ont été explorées ?

Le répertoire comporte 28 pays ou territoires et un guide international. Le pays correspond à l’organisme ou à une affiliation des auteurs. Un guide soutenu par 59 pays reste un document unique. Les filtres d’affiliation peuvent manquer un travail local signé par une équipe étrangère.

| Zone | Recherche complémentaire et limites |
| --- | --- |
| Asie-Pacifique | J-STAGE, KoreaMed, WPRIM, sites de sociétés savantes, de ministères et d’hôpitaux. Dans WPRIM, certaines combinaisons non délimitées donnent les mêmes résultats que le mot « histamine » seul. Deux études sud-coréennes, [Park](https://koreamed.org/SearchBasic.php?RID=1484217) et [Byun](https://koreamed.org/SearchBasic.php?RID=1789605), restent hors du répertoire faute de texte permettant d’identifier la liste utilisée. |
| Amérique latine, Caraïbes et lusophonie | LA Referencia a fourni 82 identifiants distincts, dont 78 provenant de dépôts espagnols. Les requêtes régionales OpenAlex en ont fourni 204, avec recoupements possibles. Accès direct à SciELO México, mais dépouillement incomplet de SciELO et LILACS. Peu de résultats vérifiables pour les Caraïbes. |
| Afrique, Moyen-Orient et Asie centrale | Recherches par affiliation, sites nationaux, DergiPark, requêtes en turc, arabe, persan et hébreu notamment. African Index Medicus, IMEMR, AJOL et SID n’ont pas pu être dépouillés. La couverture des sources africaines et des textes en arabe et en persan est particulièrement limitée. |
| Europe et Amérique du Nord | Sociétés professionnelles, agences publiques, associations et établissements de soins. Les documents destinés aux patients ont été distingués des recommandations cliniques. |
| Guides et essais internationaux | Aucun résultat affiché pour « histamine intolerance », « SIGHI » et « low histamine diet » dans la bibliothèque GIN et l’ancien registre européen des essais. Celui-ci ne couvre pas CTIS. Les tentatives sur ISRCTN, ICTRP de l’OMS et BIGG ont échoué. Les pages d’ANZCTR et d’Epistemonikos n’ont pas fourni de résultats exploitables. |

Dans le journal, **155 accès sont classés « consulté », 32 « retenu », 23 « écarté », 69 « partiel » et 56 « inaccessible »**. La colonne langue décrit la requête ou le document consulté. « Consulté » indique qu’une réponse a pu être examinée, y compris lorsqu’elle était vide. Le journal distingue la sélection d’un texte pour le répertoire de la détection d’une mention dans l’index.

Le tri couvre toutes les notices renvoyées par les douze requêtes à la date du relevé. La sélection régionale repose sur les titres, les documents accessibles et leur intérêt pour comparer les pratiques. Elle privilégie les sources qui précisent la population, les exclusions, la réintroduction, les résultats ou les diagnostics à distinguer. Les études de teneurs et les textes sur l’urticaire ou les maladies mastocytaires sont identifiés séparément. Les recherches régionales ne permettent pas d’estimer la fréquence d’utilisation de la SIGHI dans le monde.

## Actualiser les résultats

Dans le dépôt, `python3 scripts/recherche_referentiels.py` vérifie les identifiants et les effectifs hors ligne. L’option `--compare` relance les douze requêtes et affiche les identifiants entrés ou sortis sans écraser les décisions. Le journal régional se vérifie séparément à partir des URL. Lors du second passage, le quota OpenAlex a empêché de rejouer les trois dernières requêtes. Leurs identifiants ont été contrôlés sur les réponses de la première collecte.
