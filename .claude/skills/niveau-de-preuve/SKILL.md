---
name: niveau-de-preuve
description: "Donner à chaque conclusion d'un dossier de recherche un niveau de preuve qu'on peut contester : une fiche par étude (dispositif, effectif, grille de biais, financement), une conclusion rattachée à ses études, un niveau GRADE avec la raison écrite de chaque baisse. À lancer quand un dossier annonce une certitude, et avant toute publication qui sert une décision."
---

# Niveau de preuve : la certitude qui porte sa raison

« Certitude : modérée » sans rien derrière n'est pas une évaluation, c'est une impression mise en
forme. Un lecteur ne peut ni la contester ni la refaire. Ce skill demande que chaque niveau de
certitude soit accompagné de ce qui l'a fait descendre ou monter, étude par étude, pour qu'un
désaccord porte sur un motif nommé.

C'est l'étape 5 et l'étape 6 de la [méthode de recherche](../../../methode-de-recherche.md) rendues
exécutables. La méthode les décrit depuis le début ; ce skill est ce qui les fait exister sous
forme de fichiers.

## Quand

- Dès qu'un document écrit « certitude », « niveau de preuve », « bien établi », « probable ».
- Avant de publier une conclusion qu'une personne pourrait porter à son médecin.
- Quand une nouvelle étude entre dans le dossier : elle change le niveau de sa conclusion, ou
  elle ne change rien, et dans les deux cas cela s'écrit.

## Deux tableaux, et le lien entre eux

### `revue/etudes.tsv` — une ligne par étude

| Colonne | Contenu |
| --- | --- |
| `id` | `E-<premier auteur><année>`, par exemple `E-rentzos2024` |
| `source` | lien direct, PMID ou DOI |
| `dispositif` | essai randomisé, croisé, cohorte, cas-témoins, série de cas, revue, modèle animal, in vitro |
| `n` | effectif analysé, pas l'effectif recruté |
| `population` | qui, et par quel critère diagnostique |
| `grille` | la grille de contrôle du dispositif (table ci-dessous) |
| `risque` | faible, modéré, élevé — par résultat quand ils diffèrent |
| `motif_risque` | ce qui a été vu : pas d'aveugle, perdus de vue, critère changé après coup |
| `financement` | le vendeur du produit testé, un organisme public, non indiqué |
| `portee_lue` | résumé, texte intégral, ou texte intégral partiel |

La colonne `portee_lue` n'est pas cosmétique : un risque de biais jugé sur un résumé est un
risque de biais jugé sur ce que les auteurs ont choisi de résumer.

| Dispositif | Grille |
| --- | --- |
| Essai randomisé | RoB 2 |
| Comparatif non randomisé | ROBINS-I |
| Effet d'une exposition (aliment, médicament) | ROBINS-E |
| Test diagnostique | QUADAS-3 |
| Cas isolé, série, étude de fréquence, revue | grilles JBI |
| Modèle animal, in vitro | pas de grille clinique : le dispositif se décrit, et la conclusion reste « mécanisme », jamais « effet chez le patient » |

### `revue/conclusions.tsv` — une ligne par conclusion

| Colonne | Contenu |
| --- | --- |
| `id` | `C-<numéro>` |
| `conclusion` | la phrase, telle qu'elle est écrite dans le dossier |
| `affirmations` | les identifiants `A-…` du registre qui la portent |
| `etudes` | les identifiants `E-…` qui la soutiennent |
| `certitude` | élevée, modérée, faible, très faible |
| `baisses` | biais, incohérence, population éloignée, imprécision, publication sélective — avec un mot de justification chacune |
| `hausses` | effet très grand, effet qui suit la dose, biais en sens inverse |
| `equivalent_has` | A, B, C, ou accord d'experts |

Le lien entre les deux tableaux est ce qui rend la chose vérifiable : une conclusion nomme ses
études, une affirmation nomme sa source. Un lecteur qui conteste descend de la conclusion à
l'étude, puis de l'étude à sa phrase d'origine, sans jamais avoir à croire sur parole.

## Contrôle

```bash
python3 -I .claude/skills/niveau-de-preuve/scripts/preuves.py --racine .
```

Le script refuse, en nommant la ligne :

- une conclusion sans étude, ou qui cite un `E-` absent du tableau des études ;
- une certitude « élevée » qui ne repose sur aucun essai randomisé ;
- une certitude « modérée » ou mieux qui repose sur une seule étude, sans que la ligne `baisses`
  porte `imprécision` ;
- une conclusion clinique (un effet chez le patient) qui ne s'appuie que sur des études de
  dispositif `animal` ou `in vitro` ;
- une étude financée par le vendeur du produit testé dont la conclusion ne porte pas `biais` dans
  ses baisses ;
- une affirmation de strate 1 du registre qui n'est rattachée à aucune conclusion.

Ces refus ne jugent pas le fond. Ils attrapent les cas où le niveau annoncé ne peut pas tenir,
quelle que soit la lecture des études.

## Deux règles de prudence

**Une étude est une étude, même publiée trois fois.** Deux articles qui partagent une autrice et
la même série de patients comptent pour un. La colonne `population` sert à le voir : deux lignes
qui décrivent le même recrutement au même endroit à la même période demandent un contrôle.

**L'absence d'étude s'écrit comme une absence de recherche, pas comme une absence d'effet** :
« aucune étude trouvée dans telles bases, à telle date », jamais « cela ne marche pas ».

## Ce que ce skill ne fait pas

Il ne remplace pas la lecture des études, il la range. Un niveau de preuve posé sur des fiches
fausses est faux avec plus d'aplomb : les chiffres des fiches passent d'abord par
[verification-en-aveugle](../verification-en-aveugle/SKILL.md).
