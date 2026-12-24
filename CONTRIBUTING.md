# Contribuer et maintenir la base de recherche

## Règles éditoriales
1. **Séparer systématiquement** ce qui est *établi* (essai humain contrôlé ou réplication solide), *inféré* (extrapolation mécanistique) et *hypothèse*.
2. **Lien direct vers la source primaire** (PubMed, PMC, DOI ou registre ClinicalTrials/ISRCTN) plutôt que des articles de vulgarisation.
3. **Conserver l'avertissement médical** en haut de chaque fiche de `dossier-de-recherche/` et `synthese-clinique/`.
4. **Renseigner les données structurées** dans `data/*.csv` dès qu'un essai clinique, une étude clé ou un médicament est ajouté.

## Workflow recommandé avant chaque commit
```bash
make all
```
Cette commande exécute successivement :
1. `python3 scripts/extract_sources.py` — met à jour `data/sources_extraites.csv`, `data/references.bib` et `annexes/index-sources.md`.
2. `python3 scripts/sync_tables.py` — met à jour `annexes/tableaux-donnees.md` et tous les blocs `AUTO_TABLE`.
3. `python3 scripts/check_repo.py --strict` — vérifie les liens internes, la numérotation séquentielle et les schémas CSV.

## Ajouter une nouvelle fiche
1. Copier `templates/fiche-modele.md` dans `dossier-de-recherche/` ou `synthese-clinique/` en respectant la numérotation `NN-slug.md`.
2. Mettre à jour le lien `Suivant :` de la fiche précédente et le compteur `partie X sur N`.
3. Ajouter l'entrée dans `mkdocs.yml` (`nav:`) et dans `README.md`.
4. Lancer `make all` pour vérifier que tout est cohérent.
