"""Contrôles sans réseau, y compris les résultats négatifs du dossier."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from kriukov import advance
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from selection import bounds
from simulation import D, I, S, cases, pair, run

ROOT = Path(__file__).resolve().parent


def read(name):
    return pd.read_csv(ROOT / (name + ".csv"))


class Selection(unittest.TestCase):
    def test_troncature(self):
        self.assertEqual(
            bounds([{"survie": "1", "temps": "12", "rupture": "1"}], 6), (6, 6)
        )

    def test_censure(self):
        self.assertEqual(
            bounds([{"survie": "1", "temps": "2", "rupture": "0"}, {"survie": "0"}], 6),
            (1, 3),
        )

    def test_inconnue(self):
        self.assertEqual(bounds([{"survie": "?"}], 10), (0, 10))

    def test_absence(self):
        with self.assertRaises(ValueError):
            bounds([], 2)

    def test_temps(self):
        for v in [-1, np.nan, np.inf]:
            with self.subTest(v=v), self.assertRaises(ValueError):
                bounds([{"survie": "1", "temps": v, "rupture": "0"}], 2)

    def test_horizon(self):
        for t in (0, -1, np.nan, np.inf):
            with self.subTest(t=t), self.assertRaises(ValueError):
                bounds([{"survie": "0"}], t)

    def test_kong(self):
        for s in [0.75, 0.76]:
            self.assertGreater(s * 0.9, 1 - 0.78 * 0.6)

    def test_invalides(self):
        for r in [{"survie": "2"}, {"survie": "1", "temps": "2", "rupture": "x"}]:
            with self.assertRaises(ValueError):
                bounds([r], 3)


class Chimie(unittest.TestCase):
    def test_grille(self):
        for name, args in cases.items():
            for A in np.linspace(0.003, 0.006, 61):
                with self.subTest(scenario=name, A=A):
                    a, b, f, p, q = pair(A, *args)
                    self.assertTrue(0.01 < f <= 1)
                    self.assertLess(abs(p - q), 1e-12)
                    for y in [a, b]:
                        self.assertGreaterEqual(y.min(), 0)
                        self.assertAlmostEqual(y[0] + y[3], A)
                        self.assertAlmostEqual(y[1] + y[3], S * args[-1])
                        self.assertEqual(y[2], I)

    def test_invalide(self):
        for arg in [{"k": 0}, {"K": 0.01}, {"r": -0.1}, {"T": 0}, {"cat": np.inf}]:
            with self.assertRaises(ValueError):
                run([0] * 5, **arg)

    def test_etat(self):
        for v in [[0] * 4, [0] * 4 + [-1], [0] * 4 + [np.nan]]:
            with self.assertRaises(ValueError):
                run(v)

    def test_impossible(self):
        self.assertIsNone(pair(0.004, 200, 0.170001, 34, 0, 1))

    def test_energie(self):
        a, b, f, p, _q = pair(0.0043, *cases["base"])
        self.assertAlmostEqual(f, 0.39192576843, 9)
        self.assertAlmostEqual(p, -0.276153932154, 10)
        self.assertLess(run(a).y[0, -1], 0.001)
        self.assertGreater(run(b).y[0, -1], 0.07)

    def test_inhibiteur_total(self):
        for r in (0, 0.0296, 1, 10):
            y = pair(0.0043, *cases["base"])[1]
            t = np.linspace(0, 4, 50)
            x, g, i, c, j = run(y, r=r, T=4).sol(t)
            np.testing.assert_allclose(
                i + j, 0.008 + (I - 0.008) * np.exp(-D * t), atol=1e-10
            )
            np.testing.assert_allclose(
                x + g + 2 * c + j,
                0.16 + (y[0] + y[1] + 2 * y[3] + y[4] - 0.16) * np.exp(-D * t),
                atol=1e-9,
            )

    def test_solveurs(self):
        for y in pair(0.0043, *cases["base"])[:2]:
            t = [0, 0.01, 0.25, 1, 2, 20]
            for m in ["BDF", "LSODA"]:
                np.testing.assert_allclose(
                    run(y, method=m).sol(t), run(y, method="Radau").sol(t), atol=2e-8
                )

    def test_production(self):
        d = read("flux")
        self.assertTrue((d.sigma_J_m3_K_h >= 0).all())
        np.testing.assert_allclose(
            d.sigma_J_m3_K_h,
            8.314462618 * (d.b_mM_h - d.u_mM_h) * np.log(d.b_mM_h / d.u_mM_h),
        )
        self.assertTrue((d.groupby("A_uM").log_ratio.prod() < 0).all())

    def test_plages(self):
        d = read("sensibilite")
        self.assertEqual(len(d), 1159)
        self.assertFalse(d.duplicated(["scenario", "A_uM"]).any())
        self.assertTrue(np.isfinite(d.iloc[:, 1:]).all().all())
        for label, g in d.groupby("scenario"):
            np.testing.assert_allclose(g.A_uM, np.linspace(3, 6, 61))
            np.testing.assert_allclose(g.k2, g.k1 * g.KM - g.kcat)
            np.testing.assert_allclose(g.xA20_uM, g.xA40_uM, atol=1e-6)
            np.testing.assert_allclose(g.xB20_uM, g.xB40_uM, atol=1e-6)
            self.assertEqual(
                (g.delta20_uM.abs() > 10).sum(),
                read("plages").set_index("scenario").loc[label, "n"],
            )

    def test_dependance(self):
        d = read("plages").set_index("scenario")
        self.assertEqual(
            list(d.loc[["k100", "base", "k400", "k1000", "off10"], "n"]),
            [26, 9, 4, 2, 0],
        )

    def test_panel(self):
        p = read("panel")
        self.assertEqual(len(p), 945)
        np.testing.assert_array_equal(p.succes30, p.x_min_15min >= 30)
        self.assertTrue((p.x_min_15min <= p.x_uM + 1e-9).all())

    def test_attente(self):
        d = read("attente")
        self.assertEqual(d.discordances.tolist(), [0, 0, 6, 19, 0, 0, 0])
        self.assertTrue((d.discordances >= abs(d.succes_A - d.succes_B)).all())


class Ions(unittest.TestCase):
    def test_sans_nd(self):
        z = np.zeros(3)
        s, x = advance((z, z + 0.0001, z + 5e-6), np.array([2, 5, 12]), 0, 60)
        np.testing.assert_allclose(x, 5)
        np.testing.assert_equal(s[0], z)

    def test_bilan(self):
        rt = np.array([2, 6, 12])
        z = np.zeros(3)
        s, x = advance((z, z + 0.0001, z + 5e-6), rt, 0.001, 80)
        np.testing.assert_allclose(s[0], 0.001 * (1 - np.exp(-80 / (rt * 60))))
        np.testing.assert_allclose(s[1] + s[2], 0.000105)
        self.assertTrue(np.all(x >= 0))

    def test_integration_independante(self):
        # Résoudre la spéciation par bracketing et la conversion par intégration numérique.
        for n in [0.00001, 0.0003, 0.001]:
            g = 0.0001
            x = 5e-6
            k = 1 / 300
            a = brentq(
                lambda v, g=g, x=x, n=n: (
                    v
                    + g
                    * (118000 * v + 1.76e9 * v * v)
                    / (1 + 118000 * v + 8.8e8 * v * v)
                    + x * 12000 * v / (1 + 12000 * v)
                    - n
                ),
                0,
                n,
                xtol=1e-17,
            )
            ga = g * (1 + 110000 * a) / (1 + 118000 * a + 8.8e8 * a * a)
            xa = x * 12000 * a / (1 + 12000 * a)
            y = solve_ivp(
                lambda t, w, k=k: [
                    -k * w[0] - 180 * w[0] * w[1],
                    -k * w[1] + 180 * w[0] * w[1],
                ],
                (0, 1),
                [ga, xa],
                atol=1e-16,
                rtol=1e-12,
            ).y[:, -1]
            s, _ = advance(tuple(np.array([v]) for v in (n, g, x)), np.array([5]), 0, 1)
            self.assertAlmostEqual(s[2][0], y[1] + x - xa * np.exp(-k), 13)

    def test_continuite(self):
        z = np.zeros(1)
        rt = z + 5
        y = (z, z + 0.0001, z + 5e-6)
        a, _ = advance(y, rt, 0.001, 100)
        b, _ = advance(a, rt, 0.001, 200)
        c, _ = advance(y, rt, 0.001, 300)
        np.testing.assert_allclose(b, c)

    def test_invalides(self):
        for rt, nd, t in [(0, 0, 10), (5, -1, 10), (5, 0, 0)]:
            with self.assertRaises(ValueError):
                advance(None, rt, nd, t)

    def test_impulsions(self):
        d = read("kriukov12B")
        self.assertEqual(d.rt_min.nunique(), 51)
        self.assertEqual(len(d[d.lot == "test"]), 17)
        z = d[(d.lot == "test") & d.retour]
        self.assertEqual(len(z), 3)
        self.assertEqual(z.y.sum(), 0)
        np.testing.assert_allclose(d.minimum2, d.pred_kin, atol=1e-8)

    def test_fausse_archive(self):
        with tempfile.TemporaryDirectory() as t:
            path = Path(t) / "invalid.opju"
            path.write_bytes(b"wrong")
            result = subprocess.run(
                [sys.executable, str(ROOT / "extraire.py"), str(path)],
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"OPJU inattendu", result.stderr)


class Previsions(unittest.TestCase):
    def test_exclusions(self):
        d = read("previsions")
        np.testing.assert_array_equal(d.retenu, d.valides >= 0.8 * d.attendues)
        self.assertTrue(d.loc[~d.retenu, "y"].isna().all())
        self.assertEqual(len(d[d.serie != "aller_retour"]), 18)
        for _, g in d[d.serie == "aller_retour"].groupby("variante"):
            self.assertEqual(g.retenu.sum(), 15)
            self.assertEqual(g.y.sum(), 5)

    def test_scores(self):
        d = read("previsions")
        for m in ["3", "4"]:
            self.assertTrue(d["p" + m].between(0, 1).all())
            np.testing.assert_allclose(d["B" + m], (d["p" + m] - d.y) ** 2, atol=1e-12)
        np.testing.assert_allclose(d.gain, d.B3 - d.B4, atol=1e-12)

    def test_rotation(self):
        d = read("rotation")
        self.assertEqual(len(d), 9)
        self.assertTrue((d.n_train + d.n_test == 33).all())
        self.assertAlmostEqual(d[d.variante == 0].gain.mean(), -0.001887, 6)

    def test_seuils(self):
        d = read("robustesse_scores")
        self.assertEqual(len(d), 12)
        self.assertTrue((d[d.seuil == 25].gain < 0).all())
        self.assertTrue(
            (d.retrait_min <= d.gain).all() and (d.gain <= d.retrait_max).all()
        )

    def test_calibration_sans_fuite(self):
        from sklearn.linear_model import LogisticRegression
        from sklearn.preprocessing import StandardScaler

        d = read("previsions")
        a = d[d.serie != "aller_retour"]
        b = d[d.serie == "aller_retour"]
        for target, cols in [
            ("p3", ["cinetique"]),
            ("p4", ["cinetique", "couverture"]),
        ]:
            scale = StandardScaler().fit(a[cols])
            fit = LogisticRegression(max_iter=500).fit(scale.transform(a[cols]), a.y)
            np.testing.assert_allclose(
                fit.predict_proba(scale.transform(b[cols]))[:, 1], b[target], atol=1e-6
            )
