import numpy as np
import csv
from pathlib import Path
N=2048; J=.6; thresholds=np.array([.05,.2,.5]); T=20.
def run(D,dt,seed):
    rng=np.random.default_rng(seed)
    z=np.repeat(np.array([[-1.,-1.],[1.,1.]]),N,axis=0)
    for _ in range(round(T/dt)):
        z+=dt*(z-z**3+J*(z[:,::-1]-z))+np.sqrt(2*D*dt)*rng.normal(size=z.shape)
    labels=(z.sum(1)>0).astype(int); n=len(z)
    p=np.zeros((n,3)); t=np.zeros(n); warped=np.zeros(n)
    obs=np.full((n,len(thresholds)),np.nan); times=obs.copy(); wtimes=obs.copy(); switched=np.zeros(n,bool); crossed=np.zeros_like(obs,dtype=bool)
    for _ in range(round(50/dt)):
        idx=np.flatnonzero(np.isnan(obs[:,-1]))
        if not len(idx): break
        zz=z[idx]; pp=p[idx]; u,v=zz.T; rates=np.exp(np.column_stack([u,v,-u-v])); pn=pp+dt*rates
        speed=.3+np.exp(.5*u); dw=dt*speed*(1+t[idx])
        for k,e in enumerate(thresholds):
            hit=np.isnan(obs[idx,k])&(pn[:,0]>=e)
            ids=idx[hit]; frac=(e-pp[hit,0])/(dt*rates[hit,0]); obs[ids,k]=(pp[hit,2]+frac*dt*rates[hit,2])/e
            times[ids,k]=t[ids]+frac*dt; wtimes[ids,k]=warped[ids]+frac*dw[hit]; crossed[ids,k]=switched[ids]
        x=.05*np.exp(-pp); drift=zz-zz**3+J*(zz[:,::-1]-zz)+np.column_stack([x[:,0]**2-x[:,2]**2,x[:,1]**2-x[:,2]**2]); z[idx]=zz+dt*drift+np.sqrt(2*D*dt)*rng.normal(size=zz.shape)
        switched[idx]|=((z[idx].sum(1)>0).astype(int)!=labels[idx]); p[idx]=pn; t[idx]+=dt; warped[idx]+=dw
    rows=[]
    for k,e in enumerate(thresholds):
        for g in [0,1]:
            m=(labels==g)&np.isfinite(obs[:,k]); a=obs[m,k]; boot=a[rng.integers(len(a),size=(1000,len(a)))].mean(1); lo,hi=np.quantile(boot,[.025,.975]); q05,q95=np.quantile(a,[.05,.95]); rows.append([D,dt,e,'AB'[g],int((labels==g).sum()),len(a),a.mean(),lo,hi,q05,q95,np.median(times[m,k]),np.median(wtimes[m,k]),crossed[m,k].mean()])
    return rows
def main():
    rows=[]
    for i,(D,dt) in enumerate([(0,.01),(.03,.01),(.05,.01),(.1,.01),(.1,.005),(.2,.01)]): rows+=run(D,dt,20261231+i)
    out=Path(__file__).with_name('resultats.csv');
    with out.open('w') as f:
        w=csv.writer(f); w.writerow('D dt epsilon groupe n_initial n_complet moyenne IC95_bas IC95_haut q05 q95 temps_median horloge_alternative_mediane fraction_recroisement'.split()); w.writerows(rows)
    for r in rows:
        if r[2]==.2: print(' '.join(str(round(x,5)) if isinstance(x,(float,np.floating)) else str(x) for x in r))
if __name__=='__main__': main()
