import unittest
from pathlib import Path
from validation import *
from controls import families

HERE = Path(__file__).resolve().parent

class Chronology(unittest.TestCase):
    def trace(self):
        return pd.DataFrame(dict(track_id=1,t=np.arange(20),nuc_ERKKTR_intensity_mean=np.arange(20.),img_ERKKTR_intensity_mean=1.))

    def event(self,data,pulses=(5,)):
        return events(data,np.array(pulses),'trial',0)[0]

    def test_exact(self):
        d=self.event(self.trace())
        self.assertEqual(d.y.item(),11)
        self.assertEqual(d.time.item(),4)
        self.assertEqual(d.path.item(),3)
        self.assertEqual(d.excess.item(),0)

    def test_nonmonotone(self):
        a=windows([1,2,1,2,3],range(5),1,'a',1)
        self.assertEqual(a.excess.iloc[3],2)

    def test_no_postpulse_features(self):
        d=self.trace()
        a=self.event(d)
        d.loc[d.t>=5,'nuc_ERKKTR_intensity_mean']+=50
        b=self.event(d)
        np.testing.assert_array_equal(features(a),features(b))
        self.assertNotEqual(a.y.item(),b.y.item())

    def test_multiple_pulses(self):
        self.assertTrue(self.event(self.trace(),(5,15)).empty)

    def test_lost(self):
        self.assertTrue(self.event(self.trace().iloc[:12]).empty)

    def test_tie(self):
        self.assertEqual(self.event(self.trace().drop(15)).y.item(),10)

    def test_missing_past(self):
        self.assertTrue(self.event(self.trace().drop(3)).empty)

    def test_tracks(self):
        a=self.trace()
        a.loc[a.t>8,'track_id']=2
        self.assertTrue(self.event(a).empty)

    def test_duplicates(self):
        d=self.trace()
        with self.assertRaises(ValueError):self.event(pd.concat([d,d]))

    def test_gap(self):
        a=windows([0,1,np.nan,2,3,4,5,6],range(8),0,'test',0)
        self.assertEqual(len(a.dropna()),1)

    def test_leakage(self):
        with self.assertRaises(ValueError):scores(pd.DataFrame({'group':[1,1],'fold':[0,1]}))

    def test_family(self):
        d=pd.DataFrame({'group':['min3_mean30','min30_optmean_rep1','binary_rep1_pos01_period3']})
        self.assertEqual(list(families(d)),['interval','gap','binary'])

    def test_equal_weight(self):
        r=pd.DataFrame({'group':[0,0,1],'unit':[0,1,2],'fold':[0,0,1],'time':0,'y':0.,
                        'history':[1.,1.,3.],'enriched':0.,'trees':0.,'swapped':0.})
        self.assertEqual(summarize(r)[1].loc['mean','gain'],2.)

class Tables(unittest.TestCase):
    def test_outputs(self):
        for k in ['kit','erk']:
            with self.subTest(k=k):
                g=pd.read_csv(HERE / f'results/{k}_groups.csv')
                c=pd.read_csv(HERE / f'results/{k}_counts.csv')
                s=pd.read_csv(HERE / f'results/{k}_scores.csv')
                self.assertEqual(g.n.sum(),c.used.sum())
                self.assertEqual(g.group.nunique(),len(g))
                self.assertEqual(set(g.fold),set(range(5)))
                self.assertAlmostEqual(g.gain.mean(),s.gain.iloc[-1])
                np.testing.assert_allclose(g.gain,g.history-g.enriched,atol=1e-10)
    def test_kit(self):
        c=pd.read_csv(HERE / 'results/kit_counts.csv')
        self.assertEqual(len(c),228)
        self.assertTrue((c.groupby('group').size()==3).all())
        self.assertTrue((c.used<=c.checks).all())
    def test_konza(self):
        h=pd.read_csv(HERE / 'results/konza_design.csv')
        self.assertEqual(h.plots.sum(),24)
        self.assertTrue((h.groupby('halfblock').size()==1).all())

if __name__=='__main__':unittest.main()
