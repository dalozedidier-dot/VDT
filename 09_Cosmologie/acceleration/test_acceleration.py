import unittest
import numpy as np
from scipy.integrate import solve_ivp
from acceleration import budget, read
from domains import expansion, outside


class Consistency(unittest.TestCase):
    def test_article(self):
        r = budget(.8,0,.30,-.55)
        np.testing.assert_allclose([r["required"],r["supplied"],r["gap"]],[2.1,1.5,.6])

    def test_solution(self):
        # Integrate the ODE directly without the integrating factor.
        for f0,h,om in [(.74,.30,.25),(.8,.15,.3),(.8,0,.3),(.96,.8,.35)]:
            x = np.linspace(0,np.log1p(.706),32001)
            def rhs(t,state):
                f,e = state
                return [-3*(1-h)*(1-f), (2-4*(1-f)/f*(1-h)**2)*e+om*np.exp(3*t)]
            ref = solve_ivp(rhs,[0,x[-1]],[f0,1.],rtol=1e-11,atol=1e-13,t_eval=x)
            np.testing.assert_allclose(expansion(x,f0,h,om),ref.y,rtol=1e-5)

    def test_breakdown(self):
        with self.assertRaises(ValueError):
            expansion(np.array([0,np.log(2)]),.8,0,.3)

    def test_coasting(self):
        z,y,c = read()
        test = outside({"q":0},(z,y,c))
        r = np.c_[np.eye(6),-np.diag((1+z)*np.log1p(z))]
        np.testing.assert_allclose([v["score"] for v in test["tests"]],
                                   r@y/np.sqrt((r@c@r.T).diagonal()),atol=1e-6)

    def test_resolution(self):
        for h in [0,.15,.3]:
            model = dict(wall=h,om=.3,f0=.8)
            values = [outside(model,read(),n)["tests"][1]["cumulative_chi2"]
                      for n in (8000,32000)]
            np.testing.assert_allclose(*values,rtol=1e-4)

    def test_growth(self):
        from domains import local_test
        x = np.linspace(0,np.log(3.33),16001)
        f,e = expansion(x,.8,0,.3,2)
        a = np.exp(-x)
        v = (a*(f/.8)**(1/3))
        wall = (a*((1-f)/.2)**(1/3))
        test = local_test(.8,0,.3,2)
        self.assertAlmostEqual(test["void"],.3125)
        for radius,region in [(v,"void"),(wall,"wall")]:
            vel = -np.sqrt(e)*np.gradient(radius,x,edge_order=2)
            acc = -np.sqrt(e)*np.gradient(vel,x,edge_order=2)/radius
            self.assertAlmostEqual(acc[0],test[region],delta=.002)

    def test_homogeneous_dust(self):
        from dust import curves
        z = np.linspace(.023,.706,80)
        chi,e = curves(z,[(.8,1.,1.,1.)])
        np.testing.assert_allclose(chi,2*(1-(1+z)**(-.5)),atol=1e-7)
        np.testing.assert_allclose(e,(1+z)**1.5,atol=1e-7)

    def test_step(self):
        from dust import curves
        for model in [(.85,0,.35,0),(.7,.3,.3,0)]:
            z = np.linspace(.023,.706,80)
            np.testing.assert_allclose(curves(z,[model]),curves(z,[model],.002),
                                       rtol=2e-6,atol=1e-7)
