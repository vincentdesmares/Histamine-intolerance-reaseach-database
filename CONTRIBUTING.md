# Contribuer à la base de recherche

## Corriger ou ajouter une étude

1. Citer la publication primaire sur la ligne de l’affirmation. Distinguer les résultats mesurés, l’interprétation et les hypothèses. Préciser le groupe comparateur, les effectifs inclus et analysés, le critère et ses limites. Conserver l’avertissement médical dans chaque fiche.
2. Pour une étude clé, compléter [les études](data/etudes.csv). La colonne historique `niveau_preuve` code la famille de dispositif. Le champ `type_etude` précise le plan réel. Les lettres ne donnent pas la certitude d’une conclusion. Séparer par des points-virgules les chemins des fiches liées.
3. Pour un essai enregistré, compléter [les registres](data/essais-cliniques.csv). Vérifier que l’article porte bien sur le même essai. Distinguer un protocole, un communiqué et un article de résultats. Pour un médicament, préciser le modèle, la mesure, la limite et les identifiants des [sources](data/medicaments.csv). Ne pas transformer une concentration expérimentale en conseil de prise.
4. Si un PMID ou un PMCID est nouveau, lancer `make pubmed` avec accès réseau. Lancer ensuite `make all`. Un changement de texte peut invalider une référence dans [les conclusions](revue/conclusions.tsv). Vérifier le sens de la nouvelle phrase et mettre à jour les liens vers les études et les nouveaux identifiants du [registre](revue/registre.tsv).
5. Pour une nouvelle conclusion clinique, documenter le risque de biais et la portée de lecture dans [les fiches de revue](revue/etudes.tsv). Consigner les limites et la certitude dans les conclusions. Ne pas transférer un ancien verdict à une nouvelle phrase. Voir [la procédure de revue](revue/README.md).
6. Relancer les contrôles et examiner les différences. Ne jamais déposer de dossiers médicaux, de journaux de symptômes personnels ou de copies intégrales d’articles.

```bash
make all
make test
make couverture
git diff --check
```

## Actualiser la recherche sur la DAO orale

Lancer `make recherche-dao` pour identifier les nouvelles notices et celles qui ne ressortent plus. Consulter le [protocole](revue/protocole-dao-orale.md) avant de trier les résultats. Si la question ou les requêtes changent, dater la nouvelle version avant la recherche. Documenter les écarts dans le [journal](revue/journal-de-recherche.tsv) et conserver les décisions antérieures dans l’historique Git. La disparition d’une notice des résultats ne justifie pas à elle seule son exclusion.

Pour chaque publication retenue, renseigner l’identifiant de l’étude de [data/etudes.csv](data/etudes.csv) dans la [sélection](revue/selection-dao.tsv). Pour les registres, préciser [l’origine de la fiche](revue/registres-dao.tsv) et séparer les prépublications des articles publiés. Lors d’une vérification, relier les [repères de lecture](revue/lectures-cliniques.tsv) aux [verdicts](revue/verifications.tsv) par l’identifiant de la phrase vérifiée.

## Examiner les résultats de la veille

1. Lire le bilan du workflow [Veille bibliographique](.github/workflows/veille-bibliographique.yml) et télécharger l’archive `veille-a-relire` ou lancer `make veille` pour une collecte locale. Seules les références absentes du relevé précédent et des CSV sont signalées comme nouvelles.
2. Contrôler les identifiants, les doublons, les corrections, le statut de publication et les documents associés aux essais. Consulter la publication ou signaler une lecture limitée au résumé. Une inscription au registre et une prépublication demandent chacune une vérification distincte.
3. Pour chaque travail retenu, décrire la population, le comparateur, le critère et les limites dans la fiche appropriée, puis suivre la procédure d’ajout d’étude. Les liens des fiches de questions cliniques sont inclus dans `scripts/extract_sources.py`. Le registre historique des affirmations conserve son périmètre.
4. Consigner le tri dans [le journal de veille](revue/tri-veille.tsv) avec un identifiant par ligne, la date, une décision, la portée de lecture et un motif. Les statuts sont `analyse`, `contexte`, `registre`, `cite`, `hors_champ` et `incertain`. Une nouvelle notice sans décision apparaîtra comme restant à trier.
5. Si les CSV ont changé, relancer la collecte pour contrôler les rapprochements. Conserver le relevé initial pour documenter un tri rétrospectif. Pour le cycle suivant, utiliser la collecte actualisée. Après relecture, proposer le nouveau [relevé daté](data/veille.json) avec ses [requêtes](revue/requetes-veille.json) et le site régénéré dans une PR. Le relevé inclut les résultats encore à évaluer, y compris les travaux indirects. Ne pas transférer automatiquement une notice dans les conclusions.

## Actualiser la version publique

Pour tout changement de contenu ou du thème, exécuter `make docs-build`, puis `make docs-check` après [installation de MkDocs](OUTILLAGE.md). Inclure la version régénérée de `docs/` dans la même demande de fusion. GitHub Pages publie ce dossier sur `main`.

## Ajouter une fiche

Utiliser le [modèle](templates/fiche-modele.md) et le nom `NN-slug.md`. Mettre à jour la numérotation de la série, les liens de navigation, le [sommaire](README.md) et la section `nav` de `mkdocs.yml`. Pour un téléchargement public, compléter `extra.downloads`. Vérifier son classement thématique dans `explorer/atlas.js`.
