import numpy as np
import pandas as pd
from pathlib import Path
N=512; T=100.
def step(z,J,D,h,rng):
    return z+h*(z-z*z*z+J*(z[:,::-1]-z))+np.sqrt(2*D*h)*rng.normal(size=z.shape)
def centers(J):
    a=np.sqrt(max(0,1-2*J))
    return np.array([[-1,-1],[1,1]]+([[-a,a],[a,-a]] if J<1/3 else []))
def run_exit(J,D,dt,N,seed):
    rng=np.random.default_rng(seed); cs=centers(J); k=len(cs)
    z=np.repeat(cs,N,axis=0); origin=np.repeat(np.arange(k),N)
    hit=np.full((k*N,3),-1,dtype=np.int8); times=np.full((k*N,3),np.nan)
    for i in range(round(T/dt)):
        z=step(z,J,D,dt,rng)
        ds=(z[:,None,0]-cs[None,:,0])**2+(z[:,None,1]-cs[None,:,1])**2; ds[np.arange(k*N),origin]=np.inf
        dest=ds.argmin(axis=1); dist=np.sqrt(ds[np.arange(k*N),dest])
        for b,r in enumerate([.2,.3,.4]):
            mask=(hit[:,b]<0)&(dist<r); hit[mask,b]=dest[mask]; times[mask,b]=(i+1)*dt
    rows=[]
    for q in range(k):
        sl=slice(q*N,(q+1)*N)
        for b,r in enumerate([.2,.3,.4]):
            ev=hit[sl,b]>=0; m=int(ev.sum()); exposure=np.nansum(times[sl,b])+T*(N-m)
            rows.append([J,D,dt,N,q,r,m,exposure,*[int((hit[sl,b]==j).sum()) for j in range(4)]])
    return rows
def probe(J,D,dt,N,seed):
    rng=np.random.default_rng(seed); cs=centers(J); k=len(cs); z=np.repeat(cs,N,axis=0)
    for _ in range(round(20/dt)): z=step(z,J,D,dt,rng)
    ds=np.sum((z[:,None,:]-cs[None,:,:])**2,axis=2); labels=ds.argmin(axis=1); keep=ds.min(axis=1)<.45**2
    z=z[keep]; labels=labels[keep]; x=np.full((len(z),3),.05); x0=x.copy(); h=.1
    for _ in range(round(h/dt)):
        u,v=z.T; rates=np.exp(np.column_stack([u,v,-u-v])); xn=x*np.exp(-rates*dt)
        drift=z-z*z*z+J*(z[:,::-1]-z)+np.column_stack([x[:,0]**2-x[:,2]**2,x[:,1]**2-x[:,2]**2]); z=z+dt*drift+np.sqrt(2*D*dt)*rng.normal(size=z.shape); x=xn
    rates=-np.log(x/x0)/h
    out=[]
    for q in range(k):
        arr=rates[labels==q]; n=len(arr)
        if n==0: continue
        avg=arr.mean(0); ratio=avg[2]/avg[0]; boot=arr[rng.integers(n,size=(1000,n))].mean(1); lo,hi=np.quantile(boot[:,2]/boot[:,0],[.025,.975]); out.append([J,D,dt,q,n,*avg,ratio,lo,hi])
    return out
def main(out):
    ex=[]; pr=[]
    for i,(J,D) in enumerate([(j,d) for j in [.2,.25,.6] for d in [.03,.05,.1]]):
        ex+=run_exit(J,D,.02,N,20261221+i)
        pr+=probe(J,D,.01,1024,20262221+i)
    for i,(J,D) in enumerate([(.2,.05),(.25,.05),(.6,.1)]):
        ex+=run_exit(J,D,.01,N,20263221+i)
        pr+=probe(J,D,.005,1024,20264221+i)
    ex=pd.DataFrame(ex,columns='J D dt N origin radius events exposure to0 to1 to2 to3'.split())
    pr=pd.DataFrame(pr,columns='J D dt group n k1 k2 k3 ratio_k3_k1 lo95 hi95'.split())
    ex.to_csv(out/'sorties.csv',index=False); pr.to_csv(out/'h4.csv',index=False)
    return ex,pr
if __name__=='__main__':
    main(Path(__file__).resolve().parent)
