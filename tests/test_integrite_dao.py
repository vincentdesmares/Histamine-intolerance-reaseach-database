"""Cohérence des lectures, des recherches et des registres, sans accès réseau."""

import csv
import json
import unittest
from pathlib import Path

from scripts.recherche_dao import BASES
from scripts.sync_tables import render_essais


ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t" if name.endswith(".tsv") else ","))


class IntegriteDAOTests(unittest.TestCase):
    def test_decisions_et_totaux_du_journal(self):
        queries = json.loads((ROOT / "revue/requetes-dao.json").read_text(encoding="utf-8"))
        journal = rows("revue/journal-de-recherche.tsv")
        selection = rows("revue/selection-dao.tsv")
        trials = rows("revue/registres-dao.tsv")
        for key, name in BASES.items():
            with self.subTest(base=name):
                entries = [r for r in journal if r["base"] == name and r["requete"] == queries[key]]
                self.assertTrue(entries)
                count = (sum(r["origine"] == "requête" for r in trials) if key == "clinicaltrials"
                         else sum(int(r[key]) for r in selection))
                self.assertEqual(int(entries[-1]["notices_recues"]), count)
                self.assertEqual(int(entries[-1]["resultats_annonces"]), count)

    def test_reperes_relies_aux_verdicts_y_compris_historiques(self):
        history = {r["id"] for r in rows("revue/verifications.tsv")}
        seen = set()
        for row in rows("revue/lectures-cliniques.tsv"):
            self.assertIn(row["id"], history)
            self.assertNotIn(row["id"], seen)
            seen.add(row["id"])
            for field in ("portee", "repere", "constat"):
                self.assertTrue(row[field].strip(), (row["id"], field))

    def test_registres_retenus_dans_le_suivi(self):
        tracked = {r["nct_ou_registre"] for r in rows("data/essais-cliniques.csv")}
        for row in rows("revue/registres-dao.tsv"):
            if row["dao_orale"] == "1":
                self.assertIn(row["id"], tracked)

    def test_prepublication_seule_et_effectif_non_renseigne(self):
        trial = dict(rows("data/essais-cliniques.csv")[0], effectif="", type_effectif="NON_RENSEIGNE",
                     nct_ou_registre="ISRCTN00000001", url="https://www.isrctn.com/ISRCTN00000001",
                     publication="", prepublication="https://example.org/preprint", resultats_registre="Non")
        table = render_essais([trial])
        self.assertIn("| Non indiqué |", table)
        self.assertIn("| Non | [Prépublication](https://example.org/preprint) |", table)
        self.assertNotIn("[Article]", table)
