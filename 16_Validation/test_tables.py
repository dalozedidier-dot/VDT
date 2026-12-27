"""Contrôles des seules sorties publiées, sans réutiliser les fonctions de calcul."""
import unittest
from pathlib import Path
import numpy as np
import pandas as pd

class Audit(unittest.TestCase):
    def csv(self,name):
        return pd.read_csv(Path(__file__).parent/'results'/f'{name}.csv')

    def test_group_means(self):
        for k in ['erk','kit']:
            a=self.csv(k+'_groups')
            ref=self.csv(k+'_scores').set_index('fold')
            for split in range(5):
                block=a[a.fold==split]
                for col in ['history','enriched','trees','gain']:
                    self.assertAlmostEqual(block[col].sum()/len(block),ref.loc[str(split),col])
            self.assertAlmostEqual((a.history-a.enriched).sum()/len(a),ref.loc['mean','gain'])

    def test_counts(self):
        a=self.csv('erk_counts')
        for x,y in [('pulsed','complete'),('complete','isolated'),('isolated','used'),('tracks','retained')]:
            self.assertTrue((a[x]>=a[y]).all())
        self.assertEqual(len(a),81)
        self.assertEqual(a.used.sum(),468321)
        np.testing.assert_array_equal(a.fold,np.arange(len(a))%5)
        # L'ordre du ZIP inclut les r�pertoires, pas seulement les noms courts.
        def relative(name):
            family=('binary_encoding' if name.startswith('binary') else
                    'interval_encoding' if name.startswith('min3_') else
                    'interval_encoding_with_minimal_gap')
            return family+'/'+name+'.csv'
        paths=[relative(n) for n in a.group]
        self.assertEqual(paths,sorted(paths))

    def test_programs(self):
        a=self.csv('kit_counts')
        g=self.csv('kit_groups')
        self.assertEqual(set(a.group),set(range(1,77)))
        self.assertTrue((g.fold==g.group%5).all())
        self.assertEqual(a.used.gt(0).sum(),195)
        self.assertEqual(a.used.sum(),3113)

    def test_pairs(self):
        a=self.csv('konza_pairs')
        self.assertEqual(set(a.block),{1,3})
        np.testing.assert_allclose(a.difference,a['1']-a['0'],atol=1e-10)

    def test_resampling(self):
        for k in ['kit','erk']:
            a=self.csv(k+'_groups')
            v=(a.history-a.enriched).to_numpy()
            r=np.random.default_rng(2026)
            gains=[v[r.integers(len(v),size=len(v))].mean() for _ in range(2000)]
            np.testing.assert_allclose(np.percentile(gains,[2.5,97.5]),self.csv(k+'_interval').iloc[0],atol=1e-10)

    def test_control(self):
        a=self.csv('null')
        self.assertEqual(len(a),50)
        self.assertEqual(len(set(a.seed)),50)
        self.assertAlmostEqual((a.history-a.enriched).mean(),a.gain.mean())

    def test_other_groups(self):
        a=self.csv('erk_stress_groups')
        self.assertEqual(set(a.family),{'binary','gap','interval'})
        self.assertEqual(a.group.nunique(),81)
        self.assertEqual(len(a),81)

    def test_comparison(self):
        from compare import verify
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            a=Path(tmp)/'a'
            b=Path(tmp)/'b'
            a.mkdir()
            b.mkdir()
            (a/'x.csv').write_text('x\n1\n')
            with self.assertRaises(ValueError):verify(a,b)
            (b/'x.csv').write_text('x\n2\n')
            with self.assertRaises(AssertionError):verify(a,b)

    def test_transfer_groups(self):
        a=self.csv('transfer_counts')
        self.assertEqual(len(a),48)
        self.assertEqual(a.group.nunique(),48)
        self.assertTrue((a.used<=a.isolated).all())
        self.assertTrue((a.retained<=a.tracks).all())
        self.assertTrue((a.used>0).all())
        dates=a.group.str.split('/').str[0]
        self.assertEqual(dates.nunique(),6)
        self.assertTrue((dates.value_counts()==8).all())

    def test_transfer_estimate(self):
        a=self.csv('transfer_wells')
        b=self.csv('transfer_dates')
        self.assertEqual(set(a.group),set(self.csv('transfer_counts').group))
        estimates=a.groupby(a.group.str.split('/').str[0]).mean(numeric_only=True)
        for key in ['persistence','present','recent','history','enriched','trees','gain']:
            np.testing.assert_allclose(estimates[key],b[key].iloc[:-1])
            self.assertAlmostEqual(estimates[key].mean(),b[key].iloc[-1])
        np.testing.assert_allclose(a.history-a.enriched,a.gain,atol=1e-12)
