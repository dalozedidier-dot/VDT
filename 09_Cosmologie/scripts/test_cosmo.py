import json
import unittest
import numpy as np
import bao_test as b
from history_check import summary


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z, cls.y, cls.c = b.read()
        cls.results = b.report()
        cls.rows = np.loadtxt(next(b.BASE.glob("*mean*")), dtype=str, skiprows=1)
        cls.raw = np.loadtxt(next(b.BASE.glob("*cov*")))

    def test_alignment(self):
        self.assertAlmostEqual(self.y[5], 38.988973961958784)
        self.assertAlmostEqual(self.y[-1], 8.631545674846294)
        self.assertAlmostEqual(self.c[5, 5], self.raw[-1, -1])

    def test_permutation(self):
        p = np.random.default_rng(42).permutation(13)
        for actual, expected in zip(b.arrange(self.rows[p], self.raw[np.ix_(p,p)]),
                                    (self.z, self.y, self.c)):
            np.testing.assert_array_equal(actual, expected)

    def test_duplicate(self):
        rows = self.rows.copy()
        rows[-1] = rows[1]
        with self.assertRaises(ValueError):
            b.arrange(rows, self.raw)

    def test_bad_covariance(self):
        for x in (np.nan, -1, 0):
            c = self.raw.copy()
            c[0,0] = x
            with self.assertRaises((ValueError,np.linalg.LinAlgError)):
                b.arrange(self.rows, c)

    def test_asymmetry(self):
        c = self.raw.copy()
        c[1,2] += .01
        with self.assertRaises(ValueError):
            b.arrange(self.rows, c)

    def test_linear_exact(self):
        z = self.z
        for method in self.results:
            np.testing.assert_allclose(b.operator(z, method)@np.r_[z*z+z,2*z+1],0,atol=1e-12)

    def test_shared_endpoints(self):
        a = b.operator(self.z, "trap")
        self.assertLess((a@self.c@a.T)[0,1], 0)

    def test_article(self):
        for method, q, p in [('trap',2.72,.743),('natural',2.37,.795)]:
            self.assertAlmostEqual(self.results[method]['chi2'],q,2)
            self.assertAlmostEqual(self.results[method]['p'],p,3)

    def test_noise(self):
        for r in self.results.values():
            self.assertLess(abs(r['mc_p']-r['p']),.008)
            self.assertLess(abs(r['false_positive']-.05),.004)

    def test_power(self):
        for r in self.results.values():
            self.assertTrue(.06 < r['power80_fraction'] < .08)

    def test_bias(self):
        for method, bias in [('trap',2.05),('natural',.35)]:
            self.assertAlmostEqual(self.results[method]['quadrature_bias_percent']['0.3'][-1],bias,2)

    def test_omissions(self):
        for r in self.results.values():
            self.assertEqual(len(r['omit_redshift_p']),6)
            self.assertGreater(min(r['omit_redshift_p'].values()),.4)

    def test_archives(self):
        def compare(x, y):
            if isinstance(x,dict):
                self.assertEqual(x.keys(), y.keys())
                for k in x:
                    compare(x[k], y[k])
            else:
                np.testing.assert_allclose(x,y,atol=1e-9,rtol=1e-8)
        history = summary()
        self.assertGreater(history['0']['reduced']['mean'],.6)
        self.assertLess(abs(history['0']['full']['mean']),.01)
        self.assertGreater(history['1']['full']['mean'],.3)
        for row in history.values():
            self.assertLess(abs(row['shuffled']['mean']),.01)
        for name, result in [('controle', self.results), ('histoire',history)]:
            compare(result,json.loads((b.BASE.parent/(name+'.json')).read_text('utf-8-sig')))
