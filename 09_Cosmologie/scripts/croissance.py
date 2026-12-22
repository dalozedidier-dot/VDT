"""Test intégral de cohérence expansion-croissance, exclusivement synthétique."""
import numpy as np
from scipy.integrate import solve_ivp,cumulative_trapezoid
def residual(n,eps,constant=False):
    x=np.linspace(-1,0,4*n+1)
    def h(t):return np.sqrt(.3*np.exp(-3*t)+.7)
    def rhs(t,y):
        om=.3*np.exp(-3*t)/h(t)**2
        mu=1+eps*(1 if constant else np.exp(-((t+.2)/.08)**2))
        return y[1],1.5*om*mu*y[0]-(2-1.5*om)*y[1]
    sol=solve_ivp(rhs,(-5,0),[np.exp(-5)]*2,t_eval=x,rtol=1e-11,atol=1e-13)
    assert sol.success
    F=.8*sol.y[1]/sol.y[0,-1]
    def integral(v):return cumulative_trapezoid(v,x,initial=0)
    w=np.exp(-x)/h(x)
    X=np.stack([np.diff(integral(v)[::n]) for v in [w,w*integral(F)]],axis=1)
    Y=np.diff((np.exp(2*x)*h(x)*F)[::n])
    coef=np.linalg.solve(X[:2],Y[:2])
    return (Y[2:]-X[2:]@coef)/Y[2:]
for n in (100,200,400):
    for eps,c in [(0,False),(.1,True),(.1,False)]:
        r=residual(n,eps,c)
        print(n,eps,c,r)
        assert np.max(abs(r))<1e-4 if c or not eps else np.max(abs(r))>.01
