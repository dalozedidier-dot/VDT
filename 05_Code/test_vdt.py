import unittest
from itertools import product
import numpy as np
from model import coverage, examples, reach
from sky import temporal, paired, ROOT
from panel import compare, simulate
from conjectures import audit


class Tests(unittest.TestCase):
    def test_examples(self):
        for row, expected in zip(examples().values(),[[.5,1,.7,.8,.49,.73,1],[1,1,.9,0,.81,.81,.99]]):
            np.testing.assert_allclose(list(row.values()),expected)

    def test_enumeration(self):
        rng = np.random.default_rng(42)
        for _ in range(10):
            P = rng.dirichlet([1,1,1],3)
            for n in range(5):
                enum = sum(np.prod([P[i,j] for i,j in zip((0,)+seq,seq)])
                           for seq in product([0,1],repeat=n) if not seq or seq[-1]==0)
                path = reach(P,[0],[0],n)[0]
                end = reach(P,[0,1],[0],n)[0]
                alive = reach(P,[0,1],[0,1],n)[0]
                self.assertAlmostEqual(enum,end)
                self.assertTrue(0<=path<=end<=alive<=1+1e-12)

    def test_actions(self):
        np.testing.assert_equal(reach([np.eye(2),np.eye(2)[::-1]],[0,1],[1],1),[1,1])

    def test_exit(self):
        np.testing.assert_equal(reach([[0,1],[1,0]],[0],[0,1],1),[0,0])

    def test_bad_kernel(self):
        for P in [[[1.1,-.1],[0,1]],[[.8]],[[np.nan]]]:
            with self.assertRaises(ValueError):
                reach(P,[0],[0],1)

    def test_threshold(self):
        self.assertEqual(coverage([.5,.4],[3,1],.5),.75)
        for p in (0,-1,1.1):
            with self.assertRaises(ValueError):
                coverage([1],[1],p)

    def test_decision(self):
        for x,label in [(0,'en dessous'),(.125,'incertain'),(.25,'au-dessus')]:
            self.assertEqual(compare(np.full(20,x),.125,7)['position'],label)

    def test_predictors(self):
        r = simulate()
        self.assertGreater(r['signal']['contrasts']['M3-M4']['gain'],.01)
        self.assertLess(r['null']['contrasts']['M3-M4']['gain'],.01)

    def test_conjecture(self):
        self.assertEqual(audit()['Gorgonia']['positive_bounds'],[6,7])

    def test_time(self):
        r = paired(ROOT/'03_Synthetic/series.csv')
        self.assertLess(r['Roman']['p'],.01)
        self.assertGreater(r['Rubin']['p'],.05)

    def test_dates(self):
        with self.assertRaises(ValueError):
            temporal([1]*14,[1]*14,[1]*14)
