"""Contrôles exploratoires supplémentaires sur les paliers et les préparations."""

import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from kriukov import advance
from simulation import I, S, pair, run


def prepares(total, fraction):
    j = fraction * I
    a, b, _, pa, pb = pair(total - j, 200, 0.5, 34, 0, 1)
    np.testing.assert_allclose(pa, pb, atol=1e-12, rtol=0)
    for y in (a, b):
        y[2:] += [-j, 0, j]
        x, g, i, c, bound = y
        np.testing.assert_allclose(
            [x + c + bound, g + c, i + bound], [total, S, I], rtol=0, atol=1e-14
        )
    return a, b


def observations():
    d = pd.read_csv(Path(__file__).with_name("previsions.csv"))
    d = d[d.variante == 0].copy()
    starts = []
    for _, group in d.groupby("serie", sort=False):
        state = tuple(np.array([v]) for v in (0.0, 1e-4, 1e-6))
        for row in group.itertuples():
            starts.append([v.item() * 1e6 for v in state])
            state, trace = advance(
                state, np.array([row.rt]), row.Nd / 1000, int(row.duree * 60), 1e-6
            )
            np.testing.assert_allclose(trace[-301:-1].mean(), row.cinetique, atol=1e-7)
    d[["n0", "g0", "x0"]] = starts
    return d[d.retenu].copy()


def scores(d, threshold):
    features = ["cinetique", "n0", "x0", "Nd", "duree"]
    for name in d.serie.unique():
        train = d[d.serie != name]
        test = d[d.serie == name]
        values = []
        for cols in (features, features + ["couverture"]):
            model = make_pipeline(
                StandardScaler(), LogisticRegression(C=1, max_iter=500)
            )
            model.fit(train[cols], train.Tr >= threshold)
            p = model.predict_proba(test[cols])[:, 1]
            values.append(np.mean((p - (test.Tr >= threshold).astype(float)) ** 2))
        yield name, len(test), *values, values[0] - values[1]


class Audit(unittest.TestCase):
    def test_inhibition(self):
        for fraction in (0, 0.5, 1):
            hits = []
            for t in range(300, 601, 5):
                a, b = prepares(t / 1e5, fraction)
                u, v = [run(y, T=40).sol([20, 40])[0] * 1000 for y in (a, b)]
                self.assertTrue(np.all(np.isfinite([u, v])))
                if abs(v[0] - u[0]) > 10:
                    hits.append(t)
            print(fraction, hits)
            self.assertEqual(hits, list(range(415, 456, 5)))

    def test_state(self):
        d = observations()
        np.testing.assert_allclose(d.g0 + d.x0, 101, atol=1e-7)
        self.assertEqual(d.serie.nunique(), 3)
        for threshold in (15, 20, 25, 30):
            result = list(scores(d, threshold))
            self.assertEqual(sum(r[1] for r in result), len(d))
            self.assertTrue(all(0 <= b <= 1 for r in result for b in r[2:4]))
            print(threshold, np.mean([r[-1] for r in result]))
            expected = {
                15: -0.00281752,
                20: -0.00185667,
                25: -0.00153866,
                30: -0.00082834,
            }
            self.assertAlmostEqual(
                np.mean([r[-1] for r in result]), expected[threshold], delta=1e-6
            )
            if threshold == 20:
                print(result)


if __name__ == "__main__":
    unittest.main()
