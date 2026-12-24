# Guide d'installation et d'utilisation de l'outillage

Cet outillage s'ajoute directement à la racine du dépôt **sans déplacer aucun fichier Markdown existant** (tous les liens GitHub restent intacts).

## Installation rapide (30 secondes)
1. Décompresser l'archive directement à la racine de ton clone Git local.
2. Vérifier tout de suite que tout tourne (zéro dépendance externe requise pour les scripts Python) :
   ```bash
   python3 scripts/extract_sources.py
   python3 scripts/sync_tables.py
   python3 scripts/check_repo.py --strict
   ```
3. *(Optionnel — pour prévisualiser le site documentaire localement)* :
   ```bash
   pip install -r requirements-dev.txt
   mkdocs serve
   ```
4. *(Optionnel — GitHub Pages)* : dans les réglages GitHub du dépôt (`Settings → Pages → Source`), sélectionner **GitHub Actions**. Le workflow `.github/workflows/deploy-docs.yml` publiera le site automatiquement à chaque `git push` sur `main`.

## Commandes disponibles (`Makefile`)
| Commande | Action |
| --- | --- |
| `make all` | Extrait les sources, synchronise les tableaux Markdown et lance l'audit complet |
| `make check` | Audite liens internes/ancres, chaînes Précédent/Suivant, avertissements et schémas CSV |
| `make extract` | Régénère `data/sources_extraites.csv`, `data/references.bib` et `annexes/index-sources.md` |
| `make sync` | Convertit `data/*.csv` vers `annexes/tableaux-donnees.md` et tout bloc `<!-- BEGIN:AUTO_TABLE:... -->` |
| `make trials` | Interroge l'API ClinicalTrials.gov v2 pour détecter tout changement sur les essais NCT suivis |
| `make trials-update` | Met à jour `data/essais-cliniques.csv` depuis ClinicalTrials.gov puis régénère les tableaux |
| `make urls` | Vérifie la disponibilité HTTP des 280+ URLs externes (détection des 404/410) |
| `make docs-serve` | Lance l'aperçu local du site MkDocs Material sur `http://127.0.0.1:8000` |

## Inclusion automatique d'un tableau CSV dans une fiche
Dans n'importe quelle fiche `.md` (par exemple `synthese-clinique/07-essais-en-cours.md`), il suffit d'insérer :
```markdown
<!-- BEGIN:AUTO_TABLE:essais-cliniques -->
<!-- END:AUTO_TABLE:essais-cliniques -->
```
Puis de lancer `make sync` (noms supportés : `essais-cliniques`, `etudes`, `medicaments`).
