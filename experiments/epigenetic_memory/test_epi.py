import unittest

import analyse as a
import numpy as np
import pandas as pd
import vdt as v


class Tests(unittest.TestCase):
    def test_H1(self):
        self.assertTrue(v.equivalent(-0.1, 0.09, 0.11))
        self.assertFalse(v.equivalent(-0.1, 0.09, 0.1))
        self.assertRaises(ValueError, v.equivalent, 1, -1, 0.2)

    def test_H2(self):
        self.assertAlmostEqual(
            v.divergence([1] * 11 + [0] * 5, [1] * 5 + [0] * 6 + [1] * 5, 0.5), 0.6875
        )
        self.assertTrue(np.isnan(v.divergence([0], [0], 0.1)))
        self.assertRaises(ValueError, v.divergence, [1], [1, 1], 0.5)

    def test_H3(self):
        self.assertEqual(len(list(a.partitions(8, 4))), 70)
        self.assertEqual(len(list(a.partitions(6, 3))), 20)
        x = np.array([[0, 0, 1, 1]])
        self.assertAlmostEqual(a.permutation(x, [0, 0, 1, 1])[-1], 1 / 3)

    def test_H4(self):
        self.assertEqual(v.outcome("HLHLH"), "retour")
        self.assertEqual(v.outcome("HLHL"), "perte")
        self.assertRaises(ValueError, v.outcome, "HLDH")

    def setUp(self):
        self.d = pd.DataFrame(
            np.random.default_rng(42).random((24, 5)),
            columns=["etat", "histoire", "chromatine", "dynamique", "couverture"],
        )
        self.d["unite"] = range(24)
        self.d["serie"] = np.repeat([1, 2, 3], 8)
        self.d["issue"] = [0, 1] * 12

    def test_H5(self):
        scores = v.benchmark(self.d)
        self.assertEqual(len(scores), 15)
        self.assertTrue(all(0 <= x[0] <= 1 for x in scores.values()))
        self.assertEqual(v.predictive_gain(-0.1, 0.01, 0.02), "insuffisant")
        self.assertEqual(v.predictive_gain(-0.1, 0.03, 0.02), "indéterminé")
        self.assertEqual(v.predictive_gain(0.03, 0.04, 0.02), "utile")

    def test_leak(self):
        self.d.loc[12, "unite"] = 0
        self.assertRaises(ValueError, v.benchmark, self.d)

    def test_missing(self):
        self.d.loc[2, "etat"] = np.nan
        self.assertRaises(ValueError, v.benchmark, self.d)

    def test_H6(self):
        self.assertEqual(v.outcome("HHH"), "maintien")
        self.assertEqual(v.outcome("HLHD"), "rupture")
        self.assertEqual(v.coverage([0.5, 0.4], 0.5, [1, 3]), 0.25)

    def test_bad_weights(self):
        for w in [[1], [0, 0], [-1, 1], [np.inf, 0]]:
            self.assertRaises(ValueError, v.coverage, [1, 0], 0.5, w)

    def test_bad_probabilities(self):
        for x in [[], [np.nan], [-1], [1.1]]:
            self.assertRaises(ValueError, v.probabilities, x)

    def test_headers(self):
        self.assertRaises(ValueError, a.bw, b"")
        self.assertRaises(ValueError, a.verify, b"bad", "abc")

    def test_counts(self):
        self.assertRaises(ValueError, a.logcpm, np.zeros((2, 4)))
        self.assertRaises(ValueError, a.logcpm, np.ones((3, 2)))
        x = np.arange(1, 13).reshape(3, 4)
        np.testing.assert_allclose(a.logcpm(x)[0], a.logcpm(x * 3)[0])

    def test_sources(self):
        s = a.sources()
        self.assertEqual(len(s), len({r["file"] for r in s}))
        self.assertTrue(
            all(
                r["url"].startswith("https://ftp.ncbi.nlm.nih.gov/")
                and len(r["sha256"]) == 64
                for r in s
            )
        )

    def test_results(self):
        r = a.ROOT / "results"
        corr = pd.read_csv(r / "concordance.csv")
        self.assertTrue((corr.rho < 0).all())
        self.assertEqual(corr.query("seuil_CPM==1").lignes.item(), 10867)
        s = pd.read_csv(r / "series.csv").set_index("serie")
        self.assertEqual(s.loc["GSE316762", "commun_316619"], 12)
        self.assertEqual(s.loc["GSE300005", "commun_300050"], 8)
        self.assertEqual(s.loc["GSE299177", "commun_300050"], 19)
