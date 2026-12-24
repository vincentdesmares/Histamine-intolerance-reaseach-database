# Maintenir et vérifier la base

Python 3.10 ou plus récent et Make suffisent pour travailler hors ligne. Les tests de GitHub Actions utilisent Python 3.12. Depuis la racine du dépôt, vérifier un clone sans réécrire les fichiers.

```bash
make check
make test
make quantifier
```

## De la source à la fiche

| Commande | Effet |
| --- | --- |
| `make check` | Contrôle les fiches et CSV, les annexes, la bibliographie, la sélection sur la DAO orale, le registre des affirmations et les liens vers les conclusions. Échoue si les fichiers générés sont obsolètes. |
| `make test` | Lance les tests hors ligne, avec des réponses simulées pour les API. |
| `make all` | Régénère les tableaux, les références et le registre, puis lance les contrôles. Les conclusions et les verdicts restent manuels. |
| `make sync` | Régénère les [tableaux](annexes/tableaux-donnees.md) et les blocs délimités par les marqueurs ci-dessous. |
| `make extract` | Reconstruit [l’inventaire](data/sources_extraites.csv), [l’index](annexes/index-sources.md) et [le BibTeX](data/references.bib) à partir des liens et du cache local. |
| `make registre` | Actualise les identifiants et emplacements des lignes sourcées de la revue. |
| `make couverture` | Distingue concordances, autres verdicts, lignes sans vérification et anciens identifiants. |
| `make quantifier` | Reproduit les calculs des fiches [5](dossier-de-recherche/05-genetique.md), [21](dossier-de-recherche/21-experience-proposee.md) et le [recalcul du critère de sommeil à J28](revue/dao-orale.md). |

Le registre repère les lignes qui contiennent un lien externe. Un chiffre sans lien sur sa propre ligne, par exemple dans une cellule sous un paragraphe sourcé, peut lui échapper. L’inventaire compte les URL distinctes. Plusieurs liens peuvent mener à la même étude. Le BibTeX réunit les liens dont la notice a le même PMID. Les autres URL conservent une entrée générique. Il faut encore repérer manuellement les publications multiples sur une même cohorte.

## Actualisations nécessitant le réseau

- `make pubmed` résout les identifiants PMC dans NCBI ESummary puis récupère les notices PubMed par lots avec EFetch. Le [cache](data/pubmed.csv) contient uniquement des métadonnées. L’année vient du numéro de la revue quand elle est disponible. La publication en ligne peut être antérieure. Certains documents de PMC n’ont pas de PMID.
- `make recherche-dao` relance les [trois requêtes](revue/requetes-dao.json) et compare les identifiants de chaque base avec la [sélection](revue/selection-dao.tsv) et les [enregistrements](revue/registres-dao.tsv) d’origine « requête ». Les écarts sont signalés sans réécriture. La commande relaie les avertissements de PubMed et échoue en cas de réponse incomplète. Elle ne repère pas les corrections apportées à une notice qui conserve son identifiant.
- `make trials` compare le [tableau des études enregistrées](data/essais-cliniques.csv) à ClinicalTrials.gov v2 sans le modifier. `make trials-update` écrit seulement si toutes les fiches NCT ont été consultées avec succès. Les dates et les effectifs sont marqués `ACTUAL` ou `ESTIMATED`. La date de fin est celle de l’étude entière. Pour ISRCTN, `NON_RENSEIGNE` indique un effectif absent et impose une cellule vide. Le champ `resultats_registre` précise si des résultats ont été déposés. La valeur « Article lié » signale un lien bibliographique sur ISRCTN. Les colonnes `publication` et `prepublication` distinguent les deux types de diffusion après vérification manuelle. Une cellule vide signifie que le lien reste à établir.
- Le premier jour du mois, `.github/workflows/watch-trials.yml` signale les changements des NCT suivis. La vérification d’ISRCTN, la recherche de nouveaux essais, l’identification des publications et la mise à jour des textes restent manuelles. Les erreurs de consultation font échouer la veille.
- `make urls` teste la disponibilité HTTP. Une réponse HTTP valide ne démontre ni l’accès au texte, ni l’accord avec l’affirmation.

## Tableaux intégrés

Pour inclure un tableau dans une fiche, ajouter ce bloc et lancer `make all`. Les noms possibles sont `essais-cliniques`, `etudes` et `medicaments`.

```markdown
<!-- BEGIN:AUTO_TABLE:essais-cliniques -->
<!-- END:AUTO_TABLE:essais-cliniques -->
```

## Site public

[Atlas Histamine](https://vincentdesmares.github.io/Histamine-intolerance-reaseach-database/) est un site statique. GitHub Pages publie le contenu **de la branche `main`, dossier `/docs`**. Le fichier `docs/.nojekyll` préserve les fichiers construits. La publication ne nécessite ni serveur applicatif ni jeton supplémentaire.

Après un changement du contenu ou du thème, installer les dépendances dans un environnement virtuel et reconstruire la version publique.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
make all
make docs-build
make docs-check
make docs-serve
```

- `make docs-build` régénère entièrement `docs/`. Versionner ce dossier avec les sources à chaque mise à jour. Une modification directe du HTML généré serait écrasée au prochain passage.
- `make docs-check` construit une seconde copie dans `_site/`, vérifie les liens, les ancres et les téléchargements, puis compare les fichiers à ceux de `docs/`. Le workflow GitHub applique ce contrôle aux demandes de fusion. GitHub Pages assure la publication après fusion.
- `make docs-serve` lance un serveur de développement. Vérifier également l’affichage étroit, le retour arrière, les filtres et les favoris.

Pour tester les parcours dans Chromium, installer en option `playwright` avec `python -m pip install playwright`. Si Chromium est absent, exécuter `python -m playwright install chromium`. Les deux commandes suivantes servent la copie locale sous le même préfixe que GitHub Pages et testent la recherche, les filtres, les favoris et le retour arrière.

```bash
python3 scripts/check_explorer_ui.py
python3 scripts/check_explorer_ui.py --mobile
```

### Contenu et confidentialité

La navigation de `mkdocs.yml` sélectionne les pages et `extra.downloads` les fichiers téléchargeables. Le script `scripts/docs.py` conserve les chemins des fiches et publie le README sous `guide/`. Seules ces sources, le thème `explorer/` et les données de l’index public sont intégrés. Les copies d’articles restent hors publication.

Le module `scripts/explorer.py` assemble les fiches et relie les conclusions à leurs études et aux sources du registre. Les sélections thématiques sont définies dans `explorer/atlas.js`. Les thèmes se recoupent. Le champ de recherche interroge cet index local sans transmettre les termes au serveur. Les favoris sont des identifiants stockés par le navigateur dans `localStorage`, sans compte ni synchronisation. Les liens externes renvoient à des sites tiers.

Les polices DM Sans et Newsreader sont hébergées avec le site. Les licences OFL figurent dans `explorer/fonts/`. Les illustrations ont été générées pour cette interface. Elles servent à la navigation et ne constituent aucune recommandation alimentaire ou thérapeutique.
