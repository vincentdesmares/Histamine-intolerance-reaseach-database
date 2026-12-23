---
name: revue-de-recherche
description: "Relire un travail de recherche documentaire et écrire son verdict : conformité du travail à la méthode qu'il annonce, traçabilité de chaque affirmation, vérification en aveugle des chiffres, niveau de preuve, langage proportionné aux preuves, et règles de sécurité d'un document médical. À lancer avant de publier ou de mettre à jour un dossier, et quand on demande si un dossier est fiable."
---

# Revue d'un travail de recherche

Un dossier de recherche peut être entièrement sourcé et entièrement faux. Les liens tiennent, les
identifiants existent, les auteurs sont les bons — et les chiffres sont approximatifs, les
conclusions dépassent les études, et le document promet une méthode qu'il n'a pas suivie. Une
relecture qui vérifie les liens ne voit rien de tout cela.

Ce skill est la relecture qui le voit. Cinq passes, dans cet ordre, parce que chacune suppose la
précédente : inutile de juger un niveau de preuve bâti sur des chiffres non vérifiés.

## Quand

- Avant de publier un dossier, ou d'y ajouter un axe de recherche.
- Quand quelqu'un demande si un dossier est fiable, ou dit qu'il manque de méthode.
- Après un signalement d'erreur, sur le passage signalé et sur ce qui partage sa source.
- À chaque mise à jour qui touche une affirmation de décision.

## Passe 1 — la méthode annoncée contre le travail livré

Le défaut le plus coûteux d'un dossier de recherche n'est pas une erreur de chiffre : c'est
d'annoncer une méthode et de n'en livrer qu'une partie, sans le dire. Le lecteur accorde au
document le crédit de la méthode annoncée.

Relever ce que le document promet — ses livrables, ses grilles, ses étapes — et chercher chacun
dans le dépôt. Pour chaque promesse : livré, livré en partie, ou absent. Un livrable absent n'est
pas une faute en soi ; **absent sans être dit** en est une, et le correctif est au choix de
l'auteur : livrer, ou retirer la promesse.

```bash
python3 -I .claude/skills/revue-de-recherche/scripts/relecture.py --racine . --passe conformite
```

## Passe 2 — chaque affirmation tient-elle à sa source

Skill [verification-en-aveugle](../verification-en-aveugle/SKILL.md). Rien ici ne remplace cette
passe : c'est la seule qui touche au fond, et c'est la seule qui demande un vérificateur qui n'a
pas écrit le texte.

Avant de la lancer, le contrôle mécanique, qui ne coûte rien et qui s'est révélé propre sur ce
dépôt : chaque identifiant existe-t-il, l'année correspond-elle, l'auteur annoncé est-il bien dans
la liste des auteurs.

```bash
python3 -I .claude/skills/revue-de-recherche/scripts/relecture.py --racine . --passe citations
```

Un identifiant juste ne dit rien du chiffre. Ne jamais conclure d'un contrôle de citations propre
que le dossier est juste : c'est précisément la confusion que ce skill existe pour éviter.

## Passe 3 — le niveau de preuve

Skill [niveau-de-preuve](../niveau-de-preuve/SKILL.md). Une certitude sans motif écrit est un
constat de revue, pas un détail de forme.

## Passe 4 — le langage contre les preuves

Un chiffre juste dans une phrase trop forte est une erreur, et c'est l'erreur la plus fréquente
d'un dossier écrit par une IA : la prose lisse les réserves.

| Ce qui est relevé | Ce qu'il faut écrire |
| --- | --- |
| « montre que », « prouve », « confirme » sur une étude sans témoins | « a été observé chez », avec l'effectif |
| un verbe de cause sur une étude d'observation | « va avec », « est associé à » |
| un pourcentage sans son dénominateur | le pourcentage et l'effectif, toujours ensemble |
| « beaucoup de patients », « souvent », « la plupart » | le chiffre, ou rien |
| une moyenne sans dispersion quand la source en donne une | la moyenne et son étendue |
| un résultat d'un modèle animal ou in vitro écrit comme un fait clinique | « chez la souris », « en laboratoire », dans la phrase elle-même |
| une absence d'étude écrite comme une absence d'effet | « aucune étude trouvée dans telles bases, à telle date » |

```bash
python3 -I .claude/skills/revue-de-recherche/scripts/relecture.py --racine . --passe langage
```

Le script propose, le relecteur juge : il repère des tournures, il ne lit pas les études. Une
proposition écartée se dit dans le verdict, avec sa raison.

## Passe 5 — les règles de sécurité d'un document médical

Celles-ci ne se discutent pas, et un manquement bloque la publication :

1. Chaque document porte sa mise en garde : rédigé par une IA, sans relecture médicale, ne
   remplace pas une consultation.
2. Aucune posologie, aucune dose à prendre, aucun arrêt de traitement conseillé.
3. Un test de provocation, un régime d'éviction long ou une réintroduction renvoient à un
   médecin ou à un diététicien, dans la phrase qui les mentionne.
4. Les signes d'urgence et le numéro à appeler figurent dans les documents destinés au patient.
5. Un chiffre de seuil diagnostique (`10 U/mL`, `50 mg`) ne s'écrit jamais comme une règle de
   décision : il s'écrit avec l'étude qui le donne et ce qu'elle vaut.

```bash
python3 -I .claude/skills/revue-de-recherche/scripts/relecture.py --racine . --passe securite
```

## Le verdict

Il s'écrit dans `revue/<date>-verdict.md`, et il est le livrable de la revue.

```markdown
# Verdict de revue — <date>

**Risque** : faible / moyen / élevé — <ce qui le fixe>
**Périmètre** : <ce qui a été relu, et ce qui ne l'a pas été>
**Vérification en aveugle** : <n> affirmations sur <total>, dont <n> de strate 1

## Constats

### <numéro> 🔴/🟠/🟡 <titre>
- **Où** : fichier:ligne
- **Ce qui est écrit** : <la phrase>
- **Ce que dit la source** : <la valeur lue en aveugle, citée>
- **Suite** : corrigé dans cette passe / gardé, raison / ouvert, qui décide

## Ce qui a été vérifié et qui tient
<ce qui a été contrôlé sans rien trouver — un verdict qui ne liste que les défauts
laisse croire que le reste n'a pas été regardé>

## Ce qu'une personne doit relire
<ce qu'aucun agent ne peut trancher : le fond clinique, le choix des questions>
```

Le risque se fixe sur l'usage, pas sur la taille du diff :

| Risque | Ce qui le déclenche |
| --- | --- |
| élevé | un chiffre qui sert une décision clinique, un seuil diagnostique, une dose, une conduite à tenir |
| moyen | une conclusion de synthèse, un tableau d'études, un niveau de preuve |
| faible | la méthode, l'audit des sources, la forme |

Quatre règles de tenue :

1. **Un constat sans `fichier:ligne` et sans la phrase de la source est jeté.** « Le ton est trop
   affirmatif » n'est pas un constat ; « ligne 19, `montre`, étude sans témoins, n = 18 » en est un.
2. **Un agent ne déclare pas un dossier fiable.** Il déclare ce qu'il a vérifié, comment, et ce
   qui reste. Pour un document médical, la dernière lecture est humaine.
3. **Deux tours au plus.** Au-delà, le dossier est repris, pas relu.
4. **Le verdict dit ce que la revue n'a pas couvert.** Une revue silencieuse sur son périmètre se
   lit comme exhaustive.

## Ce que cette revue ne couvre pas

Elle contrôle l'accord entre un dossier et ses sources. Elle ne dit pas si les bonnes études ont
été cherchées : une recherche qui a manqué l'essai décisif passe cette revue sans un constat.
C'est la limite à écrire dans le verdict, à chaque fois.
