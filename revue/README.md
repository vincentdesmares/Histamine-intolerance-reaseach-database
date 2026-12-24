# Revue du dossier

Ce dossier porte la relecture du travail de recherche : ce qui a été vérifié, comment, par qui, et
ce qui reste ouvert. Il existe parce qu'un dossier entièrement sourcé peut être faux — les liens
tiennent, les identifiants existent, les auteurs sont les bons, et les phrases concluent plus que
les études.

La [relecture du 24 décembre](2026-12-24-relecture.md) actualise plusieurs conclusions du 23. Le verdict et les fiches du premier passage restent des archives datées. Les tableaux à la racine de ce dossier suivent la version courante.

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
