"""Contrôles des calculs descriptifs à partir des publications."""

import csv
import io
import unittest
from contextlib import redirect_stdout

from scripts import quantifier as q


class DueloTests(unittest.TestCase):
    def setUp(self):
        with q.TABLEAU_4.open(encoding="utf-8", newline="") as fichier:
            self.lignes = list(csv.DictReader(fichier))

    def test_comptage_par_personne_et_par_site(self):
        self.assertEqual(len(self.lignes), 18)
        for groupe, attendus, limites, somme in (
            ("patients", {0: 75, 1: 15, 2: 10}, (25, 26), 36),
            ("temoins", {0: 92, 1: 7, 2: 1}, (8, 8), 9),
        ):
            with self.subTest(groupe=groupe):
                nombres, marges = q.compter(self.lignes, groupe)
                self.assertEqual(nombres, attendus)
                n4 = q.TT_RS1049742[groupe]
                self.assertEqual(q.bornes(nombres, n4), limites)
                self.assertEqual(sum(m[2] for m in marges.values()) + n4, somme)

    def test_unique_divergence_entre_tableaux(self):
        ecarts = {}
        for groupe, reference in q.TABLEAU_3.items():
            _, marges = q.compter(self.lignes, groupe)
            for site, valeurs in marges.items():
                if valeurs != reference[site]:
                    ecarts[groupe, site] = valeurs, reference[site]
        self.assertEqual(ecarts, {("temoins", "rs10156191"): ((60, 36, 4), (61, 35, 4))})

    def test_rejette_une_transcription_invalide(self):
        for lignes in (self.lignes[1:], self.lignes + self.lignes[:1],
                       [dict(self.lignes[0], rs1049793="TT")] + self.lignes[1:]):
            with self.assertRaises(ValueError):
                q.compter(lignes, "patients")


class BentTests(unittest.TestCase):
    def test_wilson(self):
        bas, haut = q.wilson(4, 59)
        self.assertAlmostEqual(bas, 0.026678619)
        self.assertAlmostEqual(haut, 0.161755244)
        self.assertAlmostEqual(q.wilson(0, 10)[0], 0)
        self.assertAlmostEqual(q.wilson(10, 10)[1], 1)
        for cas, total in ((0, 0), (3, 2), (-1, 10)):
            with self.assertRaises(ValueError):
                q.wilson(cas, total)

    def test_projection_et_limites(self):
        with redirect_stdout(io.StringIO()) as sortie:
            q.main()
        self.assertIn("443 personnes", sortie.getvalue())
        self.assertIn("en moyenne", sortie.getvalue())
        self.assertIn("Écart pour rs10156191", sortie.getvalue())


class InsomnieTests(unittest.TestCase):
    def test_strates_et_effectifs_arrondis(self):
        for groupe, attendus in {"DAO": [17, 16], "placebo": [19, 18]}.items():
            self.assertEqual([q.retrouver_effectif(*ligne) for ligne in q.ISI_J28[groupe]], attendus)

    def test_pourcentage_impossible_ou_ambigu(self):
        for n, taux in [(0, "0"), (10, "-1"), (8, "101"), (3, "25"), (500, "50")]:
            with self.subTest(n=n, taux=taux), self.assertRaises(ValueError):
                q.retrouver_effectif(n, taux)

    def test_difference_et_perdus_de_vue(self):
        bras, (ecart, bas, haut), (minimum, maximum) = q.insomnie()
        self.assertEqual(bras, {"DAO": (33, 50), "placebo": (37, 51)})
        self.assertAlmostEqual(ecart, 33 / 50 - 37 / 51)
        self.assertAlmostEqual(bas, -0.23828024)
        self.assertAlmostEqual(haut, 0.11222791)
        scenarios = [(33 + a - 37 - b) / 54 for a in range(5) for b in range(4)]
        self.assertEqual((minimum, maximum), (min(scenarios), max(scenarios)))

    def test_inversion_des_groupes(self):
        d, bas, haut = q.difference_proportions(1, 5, 0, 3)
        inverse, b, h = q.difference_proportions(0, 3, 1, 5)
        self.assertAlmostEqual(d, -inverse)
        self.assertAlmostEqual(bas, -h)
        self.assertAlmostEqual(haut, -b)
