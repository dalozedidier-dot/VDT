"""TO-H6 étendu, sans réinitialisation ni forçage dépendant du temps."""
import numpy as np
from scipy.integrate import solve_ivp
def trial(alpha,r,start,tau,step):
    def rhs(t,state):
        z=state[:2]
        x=state[2:]
        rates=np.exp([*z,-z.sum()])
        dz=z-z**3+.6*(z[::-1]-z)+alpha*(x[:2]**2-x[2]**2)
        return np.r_[dz,(r*(1-x)-rates*x)/tau]
    t=np.linspace(0,200,4001)
    y=solve_ivp(rhs,[0,200],[start,start+.01,.05,.05,.05],t_eval=t,max_step=step,rtol=1e-8,atol=1e-10)
    assert y.success
    z=y.y[:2].mean(axis=0)
    hits=np.sign(z[(t>=50)&(abs(z)>.5)])
    return np.count_nonzero(np.diff(hits)),round(z.min(),3),round(z.max(),3)
for alpha,r,tau in [(0,.5,10),(5,0,10),(5,.5,1),(5,.5,10),(10,.5,10)]:
    for start in [-1,1]:
        a=trial(alpha,r,start,tau,.2)
        b=trial(alpha,r,start,tau,.1)
        assert a[0]==b[0]
        print(alpha,r,tau,start,*a,*b)
