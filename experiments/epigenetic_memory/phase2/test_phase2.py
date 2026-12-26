import unittest
from pathlib import Path

import numpy as np
import pandas as pd

import prospective as p
from regions import groups


class Tests(unittest.TestCase):
    def setUp(self):
        self.d = pd.DataFrame(
            np.random.default_rng(42).normal(size=(32, 4)),
            columns=["etat", "histoire", "chromatine", "variation"],
        )
        self.d["unite"] = range(32)
        self.d["serie"] = np.repeat(range(4), 8)
        self.d["defi_a"] = [0, 1] * 16
        self.d["defi_b"] = [1, 1, 0, 0] * 8
        self.d["issue"] = [1, 0, 0, 1] * 8
        self.d["temps_panel"] = 1
        self.d["temps_cible"] = 2

    def test_externe(self):
        a = p.nested(self.d)
        self.assertEqual(len(a), 160)
        self.d.loc[:7, ["issue", "defi_a", "defi_b"]] = 0
        b = p.nested(self.d)
        np.testing.assert_allclose(a.proba[a.serie == 0], b.proba[b.serie == 0])

    def test_unites(self):
        self.d.loc[1, "unite"] = 0
        self.assertRaises(ValueError, p.nested, self.d)

    def test_temps(self):
        self.d.loc[0, "temps_panel"] = 2
        self.assertRaises(ValueError, p.nested, self.d)

    def test_absence(self):
        self.d["defi_a"] = 0
        self.assertRaises(ValueError, p.nested, self.d)

    def test_equivalence(self):
        self.assertTrue(p.equivalence([0, 1, 2], [0, 1, 2], 3)[2])
        self.assertFalse(p.equivalence([0, 1, 2], [0, 1, 2], 0.1)[2])

    def test_variance(self):
        self.assertRaises(ValueError, p.equivalence, [1, 1], [1, 1], 1)

    def test_maintien(self):
        self.assertTrue(np.isnan(p.history([[1, 1, 1]], 0.5)[2]))

    def test_retour(self):
        self.assertEqual(p.history([[1, 0, 1], [1, 0, 0], [1, 1, 1]], 0.5), (2, 1, 0.5))

    def test_censure(self):
        self.assertRaises(ValueError, p.history, [[1, np.nan, 1]], 0.5)

    def test_chevauchement(self):
        b = pd.DataFrame(
            {"Type": ["Long-term", "Short-term", "Long-term"], "id": [1, 1, 2]}
        )
        self.assertEqual(groups(b, "id")["durable"], {2})

    def test_resultats(self):
        root = Path(__file__).parent / "results"
        d = pd.read_csv(root / "distances.csv")
        self.assertTrue((d.loc[d.groupe == "J30", "D2_corrige"] < 0).all())
        c = pd.read_csv(root / "permutations.csv")
        self.assertEqual(
            c.loc[c.classe == "difference", "extremes_sur_36"].tolist(), [4, 4, 12]
        )
