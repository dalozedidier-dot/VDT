import csv
import json
import unittest
import numpy as np
from catalogue import ROOT, RULES, summary, mask
from observed import match, scan
from hypotheses import synthetic, evaluate, interval


class Hypotheses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a,cls.b = synthetic(),synthetic(False)

    def test_h1(self):
        self.assertGreater(self.a['H1']['lo'],0)
        self.assertLess(self.b['H1']['hi'],.01)

    def test_h2(self):
        self.assertGreater(self.a['H2']['trace']['lo'],self.a['H2']['control']['hi'])

    def test_h3(self):
        for k in ['regime','deficit']:
            self.assertGreater(self.a['H3'][k]['lo'],.01)
            self.assertLess(self.b['H3'][k]['lo'],.01)

    def test_h4(self):
        self.assertTrue(self.b['H4']['equivalent'])
        self.assertFalse(self.a['H4']['equivalent'])
        row = dict(unit='0',verified=0,controls=1,randomized=1,treated=3,reference=1)
        self.assertEqual(evaluate('H4',[row])['status'],'indeterminate')

    def test_h5(self):
        self.assertGreater(self.b['H5']['relaxation']['lo'],.01)
        self.assertLess(self.b['H5']['forcing']['hi'],.01)
        self.assertGreater(self.a['H5']['memory']['lo'],.01)

    def test_h6(self):
        self.assertGreater(self.a['H6']['M3']['lo'],.01)
        self.assertLess(self.b['H6']['M3']['hi'],.01)

    def test_h7(self):
        self.assertGreater(self.a['H7']['lo'],.01)
        self.assertLess(self.b['H7']['hi'],.01)

    def test_invalid_timing(self):
        rows = [dict(unit=str(i),split='dev' if i<30 else 'test',challenge=str(i),
                     state=0,environment=0,resource=0,ancestry=0,trace=0,cp=.5,
                     updated=0,lost=0,renewed=0,t_measure=2,t_start=2,y=i%2) for i in range(60)]
        with self.assertRaisesRegex(ValueError,'timing'):
            evaluate('H7',rows)

    def test_leakage(self):
        rows = [dict(unit=str(i),split='dev' if i<30 else 'test',challenge='X',
                     growth=0,history=1,lag=1) for i in range(60)]
        with self.assertRaisesRegex(ValueError,'leakage'):
            evaluate('H1',rows)
        with self.assertRaisesRegex(ValueError,'independent'):
            evaluate('H1',rows+rows)

    def test_nan(self):
        with self.assertRaises(ValueError):
            interval([np.nan]*40)


class Sources(unittest.TestCase):
    def test_register(self):
        with (ROOT/'06_Results/catalogue.csv').open() as f:
            rows = list(csv.DictReader(f))
        for key in ['id','sha256']:
            self.assertEqual(len(set(r[key] for r in rows)),270)
        for k in RULES:
            self.assertTrue(all(len(r[k])==3 and set(r[k])<=set('01') for r in rows))
        self.assertEqual(sum(summary(rows)[k]['groups'][3] for k in RULES),11)

    def test_mask(self):
        self.assertEqual(mask('lost renewal later','H7'),'111')
        self.assertEqual(mask('lossless','H7'),'000')

    def test_ambiguity(self):
        ref = np.array([[0,0],[1,1]])
        pos = np.array([[0,0],[.03,.01],[1.01,1]])
        np.testing.assert_equal(match(ref,pos,.15),[-1,2])

    def test_observed(self):
        d = json.loads((ROOT/'06_Results/observations.json').read_text())
        self.assertEqual(len(d['sha256']),26)
        for x in d['Roman']:
            self.assertEqual(x['visits'],24)
            self.assertLessEqual(x['complete'],min(x['valid_per_visit']))
        for b in d['Rubin']['bands'].values():
            r = scan(*np.array(b['daily_medians']).T)
            self.assertAlmostEqual(r['peak'],b['daily']['peak'])
            self.assertEqual(r['p'],b['daily']['p'])
