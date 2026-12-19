"""Two independent dust scale factors. No internal backreaction or Lambda."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import solve_triangular


def curves(z,models,step=.008):
    f,h,om,ratio = np.array(models).T
    mv = ratio*om
    mw = (om-f*mv)/(1-f)
    hv = (1-(1-f)*h)/f
    # Lookback time in H0^-1. Stop before shell collapse or turnaround.
    def rhs(t,state):
        v,w,p,r,chi = state.reshape(5,-1)
        return np.array([-p,-r,.5*mv/v**2,.5*mw/w**2,
                         (f*v**3+(1-f)*w**3)**(-1/3)]).ravel()
    # Separate integrations allow invalid models to stop independently.
    def stop(t,state):
        v,w,p,r,chi=state
        return min(v-.0001,w-.0001,(v*v*p*f[0]+w*w*r*(1-f[0]))-.0001,
                   (f[0]*v**3+(1-f[0])*w**3)**(1/3)-1/(1+max(z))+.00001)
    stop.terminal=True
    assert len(models)==1
    sol=solve_ivp(rhs,(0,1.5),[1,1,hv[0],h[0],0],events=stop,
                  rtol=2e-9,atol=1e-11,max_step=step)
    v,w,p,r,chi=sol.y
    a=(f*v**3+(1-f)*w**3)**(1/3)
    zs=1/a-1
    if np.any(np.diff(zs)<=0) or zs[-1]<max(z):
        return None
    from scipy.interpolate import CubicSpline
    return (CubicSpline(zs,chi)(z),
            CubicSpline(zs,(f*v*v*p+(1-f)*w*w*r)/a**3)(z))


def search(s,c,bao):
    z,y,cov=bao
    ix = np.flatnonzero(s.zHD<.5)
    d = s.iloc[ix]
    l = np.linalg.cholesky(c[np.ix_(ix,ix)])
    m = d.m_b_corr.to_numpy()-5*np.log10(1+d.zHEL.to_numpy())
    u = solve_triangular(l,np.ones(len(d)),lower=True)
    records = []
    failures = 0
    for f in [.7,.75,.8,.85,.9]:
        for h in [0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1.]:
            for om in [.25,.3,.35]:
                for ratio in [0,.2,.5]:
                    row = (f,h,om,ratio)
                    values = curves(np.r_[d.zHD.to_numpy(),z[:2]],[row])
                    if values is None:
                        failures+=1
                        continue
                    chi,e = values
                    b = solve_triangular(l,m-5*np.log10(chi[:-2]),lower=True)
                    b-=u*(b@u)/(u@u)
                    a=np.eye(len(y))[:2].copy()
                    a[np.arange(2),np.arange(2)+len(z)] = -chi[-2:]*e[-2:]
                    t=a@y
                    score=t@np.linalg.solve(a@cov@a.T,t)
                    records.append(dict(f=f,h=h,om=om,ratio=ratio,sn=b@b,bao=score,
                                    joint=b@b+score,q0=.5*om-2*(1-f)/f*(1-h)**2))
    return dict(valid=len(records),invalid=failures,
                accelerating=sum(r["q0"]<0 for r in records),
                sn_best=min(records,key=lambda r:r["sn"]),
                joint_best=min(records,key=lambda r:r["joint"]))
