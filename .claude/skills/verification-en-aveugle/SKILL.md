---
name: verification-en-aveugle
description: "Vérifier les affirmations d'un dossier de recherche contre leurs sources sans que le vérificateur voie la valeur attendue ni la conclusion qu'elle sert : registre des affirmations à identifiant stable, fiches à chiffres masqués, lecture indépendante de la source, puis adjudication. À lancer avant de publier ou de mettre à jour un dossier, et sur tout chiffre qu'une décision utilise."
---

# Vérification en aveugle des affirmations

Celui qui a écrit une phrase ne peut pas la vérifier. Il relit sa source en sachant ce qu'il y
cherche, il trouve ce qu'il y a mis, et deux lectures du même texte par le même esprit ne font
pas deux preuves. C'est vrai d'un humain et c'est vrai d'un agent : rouvrir le résumé en
connaissant déjà le chiffre attendu produit un accord automatique, quelle que soit la source.

Ce skill rend la deuxième lecture **aveugle**, au sens où l'aveuglement s'entend dans un essai
clinique : le vérificateur ignore la réponse attendue au moment où il lit. Il ne demande pas de
la bonne volonté, il retire l'information.

## Quand

- Avant de publier un dossier de recherche, ou avant d'y ajouter un axe.
- Sur toute affirmation chiffrée qu'une décision utilise (ici : ce qu'une personne pourrait
  porter à son médecin).
- Quand une affirmation a changé de texte depuis sa dernière vérification : son identifiant a
  changé avec elle, donc elle n'est plus couverte.
- Après un signalement d'erreur, sur l'affirmation signalée **et** sur celles qui partagent sa
  source.

## Les deux passes, et ce que chacune attrape

| Passe | Ce que le vérificateur voit | Ce qu'elle attrape | Ce qu'elle ne voit pas |
| --- | --- | --- | --- |
| A — chiffres masqués | La phrase avec chaque valeur remplacée par `[?n]`, et la source | Le chiffre faux, le chiffre absent de la source, l'unité changée, le dénominateur perdu | L'interprétation : la phrase dit encore dans quel sens elle va |
| B — source seule | La source, et une question neutre. Jamais la phrase | La surinterprétation : le dossier conclut plus que la source | Rien du dossier, donc aucun écart de chiffre à lui seul |

Les deux sont nécessaires. La passe A valide un chiffre dans une phrase qui peut rester fausse ;
la passe B lit l'étude telle qu'elle est, sans savoir ce qu'on veut lui faire dire.

## La barrière d'aveuglement

Trois règles, et la première fait le travail des trois :

1. **La fiche est déposée hors du dépôt.** Les fiches et les copies de sources vont dans un
   dossier de travail hors de l'arborescence du dossier de recherche, et le vérificateur ne
   reçoit que ce chemin. L'aveuglement devient une propriété du système de fichiers, pas une
   promesse qu'on demande de tenir. Vérifier après coup :
   `grep -rl "<une valeur attendue>" <dossier de travail>` ne doit rien rendre.
2. **Interdiction écrite d'ouvrir le dépôt.** Le prompt du vérificateur la porte en toutes
   lettres, avec les outils nommés (pas de `Read`, `grep`, `find`, `ls`, `Glob` sur le dépôt).
3. **Interdiction de chercher la phrase sur le web.** Une phrase du dossier retrouvée en ligne
   ramène la valeur attendue avec elle.

Le vérificateur ne rend jamais de verdict : il rend des valeurs lues et des citations.
L'adjudication, qui compare et qui tranche, appartient à celui qui a commandé la revue. Un
vérificateur qui tranche a vu les deux côtés, donc il n'était plus en aveugle.

## Procédure

### 1. Le registre

```bash
python3 -I .claude/skills/verification-en-aveugle/scripts/registre.py --ecrire revue/registre.tsv
```

Le script relève toute ligne qui porte à la fois un lien de source et, le plus souvent, un
chiffre. Chaque affirmation reçoit un identifiant `A-xxxxxxxx` dérivé du texte de la phrase :

- l'identifiant est **stable** tant que la phrase ne bouge pas, donc une vérification reste
  valable d'un passage à l'autre ;
- l'identifiant **change avec la phrase**, donc une reformulation sort automatiquement du
  périmètre vérifié. C'est voulu : une phrase réécrite n'est pas la phrase qui a été vérifiée.

Les affirmations sont rangées par strate, et la strate décide de l'échantillonnage :

| Strate | Contenu | Part vérifiée |
| --- | --- | --- |
| `1-decision` | README, l'essentiel, la page pour le médecin | tout, sans exception |
| `2-synthese` | le reste de la synthèse clinique | quota, tirage reproductible |
| `3-mecanisme` | le dossier de recherche | quota, tirage reproductible |
| `4-methode` | la méthode et l'audit des sources | quota, le plus bas |

### 2. Les fiches

```bash
python3 -I .claude/skills/verification-en-aveugle/scripts/fiches.py \
  --registre revue/registre.tsv --graine <date du passage> \
  --sortie revue/verification/<date>
```

Le tirage est reproductible : même graine, même échantillon, donc un tiers peut refaire le même
contrôle. Le script joint à chaque fiche le résumé PubMed, et le **texte intégral** quand Europe
PMC le sert en accès libre — ce qui permet de vérifier un chiffre dans un tableau de résultats,
et pas seulement dans un résumé.

Ce qu'il ne masque pas, parce que le masquer rendrait la source introuvable : les années et les
chiffres collés à un sigle (`ISRCTN64888465`, `TPSAB1`, `AOC1`, `H2`).

### 3. Déposer hors du dépôt

Copier `source-*.txt` et les lots de fiches dans un dossier de travail extérieur, puis contrôler
qu'aucune valeur attendue n'y figure. Découper en lots de 6 à 8 affirmations : un vérificateur
qui en traite trente survole.

### 4. Lancer les vérificateurs

Un agent par lot, en parallèle, avec un contexte neuf — c'est le contexte neuf qui fait
l'indépendance, pas la consigne. Le prompt porte la barrière d'aveuglement en tête, puis demande,
pour chaque `[?n]` : la valeur lue, la phrase d'origine citée, et un statut par valeur.

| Statut rendu par le vérificateur | Sens |
| --- | --- |
| `trouvé` | la source donne la valeur sans ambiguïté |
| `introuvable` | la source ne porte pas cette valeur |
| `hors portée` | il faudrait un texte intégral, un tableau ou une annexe non fournis |
| `ambigu` | la source donne plusieurs valeurs possibles à cette place |

« N'invente jamais une valeur plausible ; `introuvable` est une réponse juste » doit figurer dans
le prompt. Sans cette phrase, un vérificateur comble les trous.

Pour la passe B, le même agent ne sert pas : il a vu les phrases masquées. Un agent distinct
reçoit les sources décisives et six rubriques fixes — dispositif, population, résultats chiffrés
cités, ce que les auteurs concluent, ce qu'ils disent ne **pas** pouvoir conclure, et ce qu'un
lecteur pressé sur-lirait.

### 5. Adjuger

Comparer valeur attendue et valeur lue, affirmation par affirmation, et écrire le verdict dans
`revue/verification/<date>/adjudication.md` :

| Verdict | Règle |
| --- | --- |
| `concordant` | même valeur, même unité, même dénominateur |
| `écart` | la source donne une autre valeur — dire laquelle, et corriger le dossier |
| `non soutenu` | la source ne porte pas la valeur : retirer le chiffre ou changer de source |
| `hors portée` | à reprendre sur texte intégral ; le dossier le dit en attendant |
| `inaccessible` | source non consultable depuis l'environnement ; le dossier le dit |
| `surinterprété` | le chiffre est juste, la phrase conclut plus que la source (passe B) |

Un `écart` ou un `non soutenu` sur une affirmation de strate 1 bloque la publication.
Deux écarts qui partagent une source font vérifier **toutes** les affirmations de cette source,
hors échantillon.

### 6. Noter ce qui est couvert, et ce qui ne l'est plus

Chaque verdict s'inscrit dans `revue/verifications.tsv` (`id`, `date`, `passe`, `verdict`, `ou`).
Puis, après les corrections :

```bash
python3 -I .claude/skills/verification-en-aveugle/scripts/registre.py \
  --ecrire revue/registre.tsv --couverture revue/verifications.tsv
```

Le relevé dit combien d'affirmations sont vérifiées **et inchangées**, strate par strate, et
nomme celles qui ont été vérifiées puis réécrites. Corriger une phrase lui donne un nouvel
identifiant, donc la sort du périmètre vérifié : c'est attendu, et c'est utile. Le premier
passage de ce dépôt a ainsi laissé 23 affirmations à revérifier sur les 50 tirées, parce que la
revue les avait corrigées. Une revue qui ne mesure pas cela croit couvrir ce qu'elle a réécrit.

## Ce que ce skill ne fait pas

Il mesure l'accord entre une phrase et sa source. Il ne dit pas :

- que la source a raison — une étude peut être juste citée et fausse ;
- qu'une étude a été rétractée — contrôle séparé, contre la base Retraction Watch ;
- qu'il ne manque pas une étude décisive jamais citée — c'est l'affaire de la recherche
  elle-même, pas de sa vérification ;
- que le niveau de preuve est bien jugé — c'est le skill [niveau-de-preuve](../niveau-de-preuve/SKILL.md).

Une revue qui ne fait que ce skill est une revue de citations, et elle se présente comme telle.
