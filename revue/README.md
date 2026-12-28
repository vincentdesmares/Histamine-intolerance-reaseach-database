# Revue du dossier

Chaque contrôle porte sur une version précise du texte et sur les sources consultées. Il aide à repérer les chiffres inexacts et les conclusions qui dépassent ce que l’étude permet d’affirmer. La relecture a été faite avec des IA, sans validation médicale.

## Référentiels internationaux des 26 et 28 décembre 2026

La [synthèse sur les référentiels alimentaires](referentiels-internationaux.md) compare les usages de la SIGHI, le protocole australien du Royal Prince Alfred Hospital et les recommandations sur l’urticaire. Le [répertoire par pays](../data/referentiels.json) indique la nature et les limites de chaque document, ainsi que le passage à consulter.

La [méthode et les résultats de la recherche](recherche-referentiels.md) relient les [requêtes](requetes-referentiels.json), le [tri des 274 notices](tri-referentiels.tsv) et le [journal des recherches complémentaires](journal-international.tsv).

## Questions cliniques du 25 décembre 2026

La [fiche sur le régime SIGHI](regime-sighi.md) compare les documents officiels aux analyses alimentaires. Le [bilan de veille](veille-alimentation.md) examine six publications et quatre essais. Le [journal de tri](tri-veille.tsv) indique la portée de lecture et le motif retenu pour chacune des 53 notices initiales.

Quatre autres lectures ciblées examinent sept pistes complémentaires. Chaque fiche précise les populations, les résultats utilisables, les limites et la portée de lecture.

- [Histamine, FODMAP et conséquences des évictions](alimentation-v2.md)
- [Migraine, CGRP, cycle et grossesse](migraine-hormones.md)
- [Allergie à l’alpha-gal et rôle des attentes](allergie-attentes.md)
- [Reproductibilité et interprétation des dosages de DAO](fiabilite-dao.md)

Ces lectures exploratoires sont incluses dans l’inventaire bibliographique. Elles restent hors du registre historique des affirmations et des conclusions cotées. Les [parcours de lecture](../data/parcours.json) renvoient à ces fiches et aux chapitres d’origine.

La veille interroge PubMed, Europe PMC et ClinicalTrials.gov selon les [requêtes publiées](requetes-veille.json). Le [relevé daté](../data/veille.json) contient aussi des travaux indirects et peut inclure des prépublications. Chaque référence doit être contrôlée avant intégration à la synthèse. Le relevé suivant attend une relecture humaine avant sa publication.

## Mise à jour du 24 décembre 2026

La [revue sur la DAO orale](dao-orale.md) examine neuf publications retenues parmi 94 notices. Son [protocole](protocole-dao-orale.md) précise la population, le comparateur et le critère choisis avant cette nouvelle recherche. Les [requêtes](requetes-dao.json), le [journal de recherche](journal-de-recherche.tsv), les [décisions sur les publications](selection-dao.tsv) et le [tri des registres](registres-dao.tsv) permettent de suivre la sélection.

À l’issue de cette mise à jour, **104 des 333 lignes comportant des liens externes** ont un verdict. Pour 102 lignes, la lecture concorde avec le texte. Deux lignes ont été classées hors portée. Il reste 229 lignes à examiner. Les 15 lignes prioritaires ainsi que les 57 lignes sourcées des fiches diagnostic (19), traitements (24) et alimentation (14) sont concordantes. Le registre ne recense pas toutes les phrases du dossier.

Les [repères de lecture](lectures-cliniques.tsv) documentent les 67 contrôles ajoutés lors de cette passe. Chaque repère indique la partie consultée, parfois le résumé seul. Pour 12 lignes, deux lectures ont été confrontées, l’une avec les chiffres masqués et l’autre à partir des sources seules. Les autres contrôles reposent sur une lecture directe ou sur les sources seules. La colonne `passe` des [verdicts](verifications.tsv) distingue les méthodes.

Le [premier bilan du 24 décembre](2026-12-24-relecture.md) conserve les chiffres de la version précédente. Les verdicts restent dans l’historique quand une phrase change. Pour connaître la couverture de la version courante, lancer `make couverture`.

## Ce qu'il y a dedans

| Fichier | Ce qu'il porte |
| --- | --- |
| [2026-12-23-verdict.md](2026-12-23-verdict.md) | le verdict du passage : risque, périmètre, ce qui tient, les constats avec leur suite, ce qu'une personne doit relire |
| [registre.tsv](registre.tsv) | une ligne par ligne de texte contenant un lien externe dans les fiches, la méthode et le README, avec son identifiant stable, sa strate, son `fichier:ligne`, ses chiffres et ses sources |
| [promesses.tsv](promesses.tsv) | une ligne par promesse de la méthode, et l'état de son livrable |
| [etudes.tsv](etudes.tsv) | une fiche par étude : dispositif, effectif, grille de contrôle, risque et son motif, financement, portée de lecture |
| [conclusions.tsv](conclusions.tsv) | une ligne par conclusion : ses affirmations, ses études, sa certitude, et le motif de chaque baisse |
| [Vérification du 23 décembre](verification/2026-12-23/adjudication.md) | [chiffres masqués](verification/2026-12-23/passe-A-chiffres-masques.md) et adjudication. Les copies d’articles restent locales |
| [verifications.tsv](verifications.tsv) | verdicts historiques par version du texte, y compris les résultats ambigus et hors portée |

## Comment refaire le passage

```bash
python3 -I .claude/skills/verification-en-aveugle/scripts/registre.py --ecrire revue/registre.tsv
python3 -I .claude/skills/verification-en-aveugle/scripts/fiches.py \
  --registre revue/registre.tsv --graine <date> --sortie revue/verification/<date>
python3 -I .claude/skills/niveau-de-preuve/scripts/preuves.py --racine .
python3 -I .claude/skills/revue-de-recherche/scripts/relecture.py --racine . --passe conformite
python3 -I .claude/skills/revue-de-recherche/scripts/relecture.py --racine . --passe citations
python3 -I .claude/skills/revue-de-recherche/scripts/relecture.py --racine . --passe langage
python3 -I .claude/skills/revue-de-recherche/scripts/relecture.py --racine . --passe securite
```

Le tirage est reproductible : même registre et même graine, même échantillon. La marche à suivre, y compris la
barrière d'aveuglement et le format du verdict, est dans les trois skills :
[revue-de-recherche](../.claude/skills/revue-de-recherche/SKILL.md),
[verification-en-aveugle](../.claude/skills/verification-en-aveugle/SKILL.md),
[niveau-de-preuve](../.claude/skills/niveau-de-preuve/SKILL.md).

## Deux choses à savoir avant de s'y fier

**Un identifiant d'affirmation change avec sa phrase.** Il est dérivé du texte : reformuler une
affirmation lui donne un nouvel identifiant, donc la sort du périmètre vérifié. C'est voulu, et
c'est ce qui permet de voir, d'un passage à l'autre, ce qui a bougé depuis sa vérification.

**Une affirmation vérifiée n'est pas une affirmation vraie.** La vérification dit que la source
porte bien ce que la phrase lui fait dire. Elle ne dit ni que la source a raison, ni qu'il ne
manque pas une étude décisive que personne n'a cherchée.
