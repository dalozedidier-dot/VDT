from mecanisme import *
from bornes import margin
import unittest
from pathlib import Path
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent

class Tests(unittest.TestCase):
    def test_equilibrium(self):
        for v in [(50,70,30,1,1,.001),(0,0,0,100,1,0),(0,80,0,10,5,0)]:
            t=totals(species(v))
            free,p=equilibrium(t,np.array(v)*.95)
            self.assertEqual(len(p),21)
            np.testing.assert_allclose(free,v,atol=1e-8)

    def test_stoichiometry(self):
        # Le résidu du bilan Ca publié diffère du comptage des atomes.
        p=species((10,20,5,15,3,.001))
        calcium=p[0]+p[6]+p[7]+2*p[8]+p[9]+p[10]+p[11]+p[12]
        self.assertAlmostEqual(totals(p)[0]-calcium,p[9]-p[8])
        self.assertGreater(abs(p[9]-p[8]),1e-5)

    def test_dilution(self):
        t=np.array([0,0,0,100,5,0])
        _,p=equilibrium(t)
        np.testing.assert_allclose(one(t,p,t,5),t,atol=1e-12)

    def test_integration(self):
        p=species((100,20,2,10,8,.0002))
        t=totals(p)
        passive=p[11]+p[13]+p[15]+p[16]
        start=[t[3]-passive,p[12],p[17],p[19]]
        r=solve_ivp(lambda _,y:reaction(y)-y/300,(0,1),start,rtol=1e-12,atol=1e-14)
        expected=r.y[0,-1]+passive*exp(-1/300)
        self.assertAlmostEqual(one(t,p,np.zeros(6),5)[3],expected,places=9)

    def test_bounds(self):
        self.assertAlmostEqual(margin(.78,.75,0),.143)
        self.assertLess(margin(.78,.76,.06),0)

    def test_actual(self):
        a=pd.read_csv(HERE / 'trajectoires.csv')
        self.assertEqual(len(a),35)
        self.assertLess(abs(a.delta).max(),1e-7)
        self.assertLess(abs(a.balance_error).max(),1e-9)
        np.testing.assert_allclose(a.full-a.reduced,a.delta,atol=1e-12)

    def test_split(self):
        b=pd.read_csv(HERE / 'brier.csv')
        self.assertTrue(((b.ntrain+b.ntest)==33).all())
        self.assertEqual(b.groupby('threshold').ntest.sum().tolist(),[33]*4)
        self.assertAlmostEqual(b[b.threshold==20].gain.mean(),-.001856665,places=8)
        np.testing.assert_allclose(b.full,b.reduced,atol=1e-9,rtol=0)

    def test_wash(self):
        a=pd.read_csv(HERE / 'panel_retour.csv')
        self.assertFalse(a.duplicated(['wash_min','rt_min','dose_mM']).any())
        self.assertEqual(len(a),1224)
        np.testing.assert_allclose(a.nd_uM,1000*(-np.expm1(-30/a.rt_min))*np.exp(-a.wash_min/a.rt_min),atol=1e-10)
        self.assertLess(a.groupby(['rt_min','dose_mM']).naive.std().max(),1e-8)

    def test_equivalence_legacy(self):
        a=pd.read_csv(HERE / 'panel_retour.csv').query('wash_min==30')
        b=pd.read_csv(BASE/'kriukov12B.csv')
        d=a[a.dose_mM==1].sort_values('rt_min')
        np.testing.assert_allclose(d.tr_uM,b.tr90,atol=1e-7)
        np.testing.assert_array_equal((d.deviation<=1)&(d.drift<=.1),b.retour)
        np.testing.assert_allclose(a[a.dose_mM!=1].assign(hit=lambda r:r.exposed>=20).groupby('rt_min').hit.mean(),b.couverture)

    def test_panel(self):
        a=pd.read_csv(HERE / 'panel_retour.csv')
        s=pd.read_csv(HERE / 'sensibilite_retour.csv')
        self.assertEqual(len(s),48)
        for r in s.itertuples():
            d=a[(a.wash_min==r.wash_min)&(a.deviation<=r.tolerance)&(a.drift<=.1)]
            self.assertEqual(len(d),r.pairs)
            self.assertEqual(((d.exposed>=r.threshold)!=(d.naive>=r.threshold)).sum(),r.changed)
            self.assertEqual(((d.nd_reset>=r.threshold)!=(d.naive>=r.threshold)).sum(),r.changed_after_reset)
        self.assertEqual(s[s.threshold==20].changed.sum(),0)
