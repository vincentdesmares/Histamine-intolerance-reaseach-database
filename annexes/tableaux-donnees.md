# Tableaux de données structurées

> Généré automatiquement depuis `data/*.csv` par `scripts/sync_tables.py`. Pour modifier une ligne, éditer le fichier CSV correspondant puis relancer `make sync`.

## Vue synthétique

- **Essais cliniques suivis (`data/essais-cliniques.csv`)** : 13 essais (`COMPLETED` : 6, `RECRUITING` : 3, `UNKNOWN` : 2, `NOT_YET_RECRUITING` : 1, `TERMINATED` : 1)
- **Études clés structurées (`data/etudes.csv`)** : 8 études (`A-RCT-humain` : 2, `B-cohorte-humain` : 1, `C-cas-temoin-ou-serie` : 1, `D-ex-vivo-humain` : 2, `E-animal-ou-in-vitro` : 2)
- **Audit pharmacologique (`data/medicaments.csv`)** : 10 molécules/classes

---

## 1. Essais cliniques suivis

| Registre | Étude | Pays | Statut | Promoteur | n | Fin estimée | Résultats | Fiches |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| [ISRCTN64888465](https://www.isrctn.com/ISRCTN64888465) | Régime pauvre en histamine et DAO (animale ou végétale) | Espagne | `RECRUITING` | DR Healthcare | 300 | 2027-06-07 | Non | [07-essais-en-cours](../synthese-clinique/07-essais-en-cours.md), [18-solidite-de-la-litterature](../dossier-de-recherche/18-solidite-de-la-litterature.md) |
| [NCT07934953](https://clinicaltrials.gov/study/NCT07934953) | DAO avant provocation orale à l’histamine (croisé double aveugle) | Espagne | `RECRUITING` | DR Healthcare | 60 | 2027-06 | Non | [07-essais-en-cours](../synthese-clinique/07-essais-en-cours.md), [18-solidite-de-la-litterature](../dossier-de-recherche/18-solidite-de-la-litterature.md) |
| [NCT07835776](https://clinicaltrials.gov/study/NCT07835776) | DAO orale sur symptômes digestifs | États-Unis | `NOT_YET_RECRUITING` | Radicle Science | 550 | 2027-10 | Non | [07-essais-en-cours](../synthese-clinique/07-essais-en-cours.md) |
| [NCT07765979](https://clinicaltrials.gov/study/NCT07765979) | Régime méditerranéen vs pauvre en histamine (urticaire adolescents) | Turquie | `RECRUITING` | Académique | 63 | 2027-01 | Non | [07-essais-en-cours](../synthese-clinique/07-essais-en-cours.md) |
| [NCT07397962](https://clinicaltrials.gov/study/NCT07397962) | Mélange de six probiotiques dans la HIT (Hohenheim) | Allemagne | `COMPLETED` | Université de Hohenheim | 54 | 2025-07 | Non (non trouvés) | [07-essais-en-cours](../synthese-clinique/07-essais-en-cours.md), [07-bacteries](../dossier-de-recherche/07-bacteries.md), [04-traitements](../synthese-clinique/04-traitements.md) |
| [NCT06139744](https://clinicaltrials.gov/study/NCT06139744) | DAO orale dans le syndrome de l’intestin irritable (Nankin) | Chine | `UNKNOWN` | Hôpital de Nankin | 150 | — | Non (non trouvés) | [07-essais-en-cours](../synthese-clinique/07-essais-en-cours.md) |
| [NCT02418221](https://clinicaltrials.gov/study/NCT02418221) | DAO avant provocation par des amines biogènes | Autriche | `COMPLETED` | Académique / Industriel | 72 | 2015-04 | Non (jamais publié) | [07-essais-en-cours](../synthese-clinique/07-essais-en-cours.md), [18-solidite-de-la-litterature](../dossier-de-recherche/18-solidite-de-la-litterature.md) |
| [NCT03298568](https://clinicaltrials.gov/study/NCT03298568) | DAOsin — cinétique de l’activité DAO sérique après prise orale | Autriche | `COMPLETED` | Sciotec | 30 | 2017-12 | Non (jamais déposé) | [18-solidite-de-la-litterature](../dossier-de-recherche/18-solidite-de-la-litterature.md) |
| [NCT06873516](https://clinicaltrials.gov/study/NCT06873516) | EVO756 (antagoniste oral MRGPRX2) — urticaire chronique spontanée | États-Unis / International | `TERMINATED` | Evommune | — | 2026-06 | Oui (négatif — arrêt développement CSU) | [09-degranulation-sans-ige](../dossier-de-recherche/09-degranulation-sans-ige.md) |
| [NCT06603220](https://clinicaltrials.gov/study/NCT06603220) | EVO756 (antagoniste oral MRGPRX2) — urticaire chronique inductible | États-Unis / International | `COMPLETED` | Evommune | — | 2025-09 | Oui (93 % réponse à S4 — EADV 2025) | [09-degranulation-sans-ige](../dossier-de-recherche/09-degranulation-sans-ige.md) |
| [NCT07006558](https://clinicaltrials.gov/study/NCT07006558) | Cinétique de doses croissantes de DAO (4,2 à 67,2 mg) | Espagne | `COMPLETED` | AB Biotek / DR Healthcare | — | 2024 | Partiel (critère DAO sérique) | [18-solidite-de-la-litterature](../dossier-de-recherche/18-solidite-de-la-litterature.md) |
| [NCT07027943](https://clinicaltrials.gov/study/NCT07027943) | DAO orale et troubles du sommeil / insomnie | Espagne | `UNKNOWN` | DR Healthcare / AB Biotek | — | — | Non | [18-solidite-de-la-litterature](../dossier-de-recherche/18-solidite-de-la-litterature.md) |
| [NCT06710366](https://clinicaltrials.gov/study/NCT06710366) | Dépistage du déficit en DAO chez 200 nouveau-nés | Espagne | `COMPLETED` | DR Healthcare / AB Biotek | 200 | 2024-06 | Non (non trouvés) | [18-solidite-de-la-litterature](../dossier-de-recherche/18-solidite-de-la-litterature.md) |

---

## 2. Études clés par niveau de preuve

| Année | Étude | Identifiant | Voie | Cohorte | Résultat clé | Niveau de preuve | Fiches |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 2026 | Atlas mastocytaire 2026 (International) | [PMID:42627518](https://pubmed.ncbi.nlm.nih.gov/42627518/) | Substance P / MRGPRX2 | Atlas pan-organe | Dans les mastocytes humains conjonctifs et duraux, MRGPRX2 est exprimé et NK1R indétectable | `D-ex-vivo-humain` | [09-degranulation-sans-ige](../dossier-de-recherche/09-degranulation-sans-ige.md) |
| 2025 | Équipe Gut 2025 (International) | [PMID:39988359](https://pubmed.ncbi.nlm.nih.gov/39988359/) | MRGPRX2 / TRPV1 | Patients SII vs témoins | Mastocytes coliques MRGPRX2+ hyper-réactifs sensibilisant TRPV1 sans IgE ni aliment | `D-ex-vivo-humain` | [09-degranulation-sans-ige](../dossier-de-recherche/09-degranulation-sans-ige.md) |
| 2024 | Étude variants AOC1 (International) | [DOI:10.3390/nu16081142](https://doi.org/10.3390/nu16081142) | Génétique AOC1 | Patients vs témoins | Variants retrouvés chez 79 % des patients vs 72 % des témoins | `C-cas-temoin-ou-serie` | [05-genetique](../dossier-de-recherche/05-genetique.md) |
| 2024 | Essai régime suédois (Suède) | [PMC11300302](https://pmc.ncbi.nlm.nih.gov/articles/PMC11300302/) | Alimentation | 18 | Amélioration sous régime pauvre en histamine | `A-RCT-humain` | [04-traitements](../synthese-clinique/04-traitements.md), [05-alimentation](../synthese-clinique/05-alimentation.md) |
| 2023 | Cohorte suédoise (Suède) | [PMID:37447214](https://pubmed.ncbi.nlm.nih.gov/37447214/) | DAO sérique | 1051 | 44 % des adultes sous la normale sans lien avec des symptômes | `B-cohorte-humain` | [01-ou-la-recherche-est-bloquee](../dossier-de-recherche/01-ou-la-recherche-est-bloquee.md), [04-dosage-sanguin-dao](../dossier-de-recherche/04-dosage-sanguin-dao.md) |
| 2023 | Série Munich (Allemagne) | [PMID:37648152](https://pubmed.ncbi.nlm.nih.gov/37648152/) | Provocation orale | 59 | 37/59 réagissent au placebo contre 4 à l’histamine seule | `A-RCT-humain` | [01-ou-la-recherche-est-bloquee](../dossier-de-recherche/01-ou-la-recherche-est-bloquee.md) |
| 2022 | Karer (Autriche) | [PMC8989821](https://pmc.ncbi.nlm.nih.gov/articles/PMC8989821/) | DAO / HNMT | Souris AOC1 KO | Souris DAO-KO pas plus sensibles à l’histamine orale même avec blocage HNMT | `E-animal-ou-in-vitro` | [01-ou-la-recherche-est-bloquee](../dossier-de-recherche/01-ou-la-recherche-est-bloquee.md), [03-resultat-qui-casse-le-modele](../dossier-de-recherche/03-resultat-qui-casse-le-modele.md) |
| 2015 | McNeil (États-Unis) | [PMID:25517090](https://pubmed.ncbi.nlm.nih.gov/25517090/) | MRGPRX2 | Modèles murins/humains | Identification de MRGPRX2 comme récepteur des réactions anaphylactoïdes non-IgE | `E-animal-ou-in-vitro` | [09-degranulation-sans-ige](../dossier-de-recherche/09-degranulation-sans-ige.md) |

---

## 3. Audit pharmacologique (DAO, HNMT, MRGPRX2, barrière)

| Molécule | Classe | Mécanisme | Cible | IC50/Ki (µM) | Conc. plasma (µM) | Conc. luminale est. (µM) | Clinique humaine | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Isoniazide** | Antituberculeux | Inhibition DAO (antagoniste PLP/B6) | DAO | <10 | 20-60 | ~8000 (300 mg/250 mL) | Oui (intoxications scombroïdes documentées) | `Solide` |
| **Morphine** | Opioïde | Dégranulation mastocytaire directe | MRGPRX2 | ~5-50 | 0.05-0.5 | Variable | Oui (prurit, flush, hypotension) | `Solide` |
| **Vancomycine** | Antibiotique glycopeptide | Dégranulation mastocytaire directe | MRGPRX2 | ~10-100 | 10-30 (IV) | N/A (IV) | Oui (vancomycin infusion reaction) | `Solide` |
| **Ciprofloxacine** | Fluoroquinolone | Dégranulation mastocytaire directe | MRGPRX2 | ~20-100 | 3-10 | ~6000 (500 mg/250 mL) | Oui (réactions pseudo-allergiques) | `Solide` |
| **Rocuronium** | Curare non dépolarisant | Dégranulation mastocytaire directe | MRGPRX2 | ~50-200 | 2-15 (IV) | N/A (IV) | Oui (anaphylaxie peropératoire non-IgE) | `Modéré` |
| **Aspirine / AINS** | Anti-inflammatoire non stéroïdien | Déviation 5-LOX + perméabilité intestinale | COX-1 / barrière | N/A | 10-100 | ~11000 (500 mg/250 mL) | Oui (exacerbations cutanées/digestives) | `Solide` |
| **Alcool / Acétaldéhyde** | Toxique / boisson | Compétition ALDH + perméabilité + apport amines | ALDH / barrière | N/A | 10000-20000 | Élevée | Oui (flush, céphalées) | `Solide` |
| **Amodiaquine** | Antipaludéen | Inhibition compétitive HNMT | HNMT | 0.02 | 0.05-0.2 | ~4000 | Non évalué dans HIT | `Préclinique-solide` |
| **Acétylcystéine** | Mucolytique | Inhibition DAO supposée | DAO | >1000 | 10-30 | ~14000 (600 mg/250 mL) | Non démontré en essai contrôlé | `Faible-in-vitro` |
| **Vérapamil** | Inhibiteur calcique | Inhibition DAO supposée | DAO | ~100-500 | 0.02-0.1 | ~1000 (120 mg/250 mL) | Non démontré en essai contrôlé | `Faible-in-vitro` |
