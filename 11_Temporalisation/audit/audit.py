import numpy as np
import csv
from pathlib import Path
N=2048; J=.6; T=20.; eps=.2

def run(D,dt,seed):
 rng=np.random.default_rng(seed)
 orig=np.repeat([0,1],N); z=np.repeat(np.array([[-1.,-1.],[1.,1.]]),N,axis=0)
 relaxcross=np.zeros(len(z),bool)
 for _ in range(round(T/dt)):
  z+=dt*(z-z**3+J*(z[:,::-1]-z))+np.sqrt(2*D*dt)*rng.normal(size=z.shape)
  relaxcross|=(z.sum(1)>0)!=orig
 labels=(z.sum(1)>0).astype(int); start=z.copy(); n=len(z)
 p=np.zeros((n,3)); t=np.zeros(n); warp=np.zeros(n); obs=np.full(n,np.nan); times=obs.copy(); wtimes=obs.copy(); crossed=np.zeros(n,bool); engaged=np.zeros(n,bool); final=np.full(n,-1); crossat=crossed.copy(); engageat=engaged.copy()
 for _ in range(round(50/dt)):
  idx=np.flatnonzero(np.isnan(obs))
  if not len(idx): break
  zz=z[idx]; pp=p[idx]; u,v=zz.T; rates=np.exp(np.column_stack([u,v,-u-v])); pn=pp+dt*rates
  hit=pn[:,0]>=eps; ids=idx[hit]; frac=(eps-pp[hit,0])/(dt*rates[hit,0]); obs[ids]=(pp[hit,2]+frac*dt*rates[hit,2])/eps
  times[ids]=t[ids]+frac*dt; wtimes[ids]=warp[ids]+frac*dt*(.3+np.exp(.5*u[hit])); crossat[ids]=crossed[ids]; engageat[ids]=engaged[ids]; final[ids]=(zz[hit].sum(1)>0)
  x=.05*np.exp(-pp); drift=zz-zz**3+J*(zz[:,::-1]-zz)+np.column_stack([x[:,0]**2-x[:,2]**2,x[:,1]**2-x[:,2]**2]); z[idx]=zz+dt*drift+np.sqrt(2*D*dt)*rng.normal(size=zz.shape)
  s=z[idx].sum(1); crossed[idx]|=(s>0)!=labels[idx]; engaged[idx]|=np.where(labels[idx]==0,s>=1.,s<=-1.)
  p[idx]=pn; t[idx]+=dt; warp[idx]+=dt*(.3+np.exp(.5*u))
 assert np.isfinite(obs).all()
 rows=[]
 for g in [0,1]:
  for group,m in [('initial',orig==g),('debut',labels==g),('sans_franchissement',(labels==g)&~crossat),('avec_franchissement',(labels==g)&crossat),('transition_engagee',(labels==g)&engageat)]:
   a=obs[m]; lo=hi=np.nan
   if len(a):
    boot=a[rng.integers(len(a),size=(1000,len(a)))].mean(1); lo,hi=np.quantile(boot,[.025,.975])
   rows.append([D,dt,seed,'AB'[g],group,len(a),a.mean() if len(a) else np.nan,lo,hi,float(np.mean(crossat[m])) if len(a) else np.nan,float(np.mean(engageat[m])) if len(a) else np.nan,float(np.mean(labels[orig==g]!=g)),float(np.mean(relaxcross[orig==g])),np.median(times[m]) if len(a) else np.nan,np.median(wtimes[m]) if len(a) else np.nan])
 return rows

def main():
 rows=[]
 for D,dt,seed in [(.1,.01,20261234),(.2,.01,20261236),(.2,.005,20261237)]:
  rows+=run(D,dt,seed)
 out=Path(__file__).with_name('audit.csv')
 with out.open('w') as f:
  w=csv.writer(f); w.writerow('D dt seed groupe classement n moyenne IC95_bas IC95_haut frac_franchissement frac_engagement frac_bassin_oppose_apres_relaxation frac_franchissement_relaxation mediane_t mediane_theta'.split()); w.writerows(rows)
 for r in rows: print(' '.join(str(round(x,5)) if isinstance(x,(float,np.floating)) else str(x) for x in r))
if __name__=='__main__': main()
