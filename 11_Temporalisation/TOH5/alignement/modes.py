"""Post-hoc diagnostics: separate within-basin fluctuations from basin discrimination."""
import numpy as np,pandas as pd
from pathlib import Path
from sklearn.metrics import balanced_accuracy_score
import alignement as a
O=Path(__file__).parent
r=np.load(O/'alignement_donnees.npz');t=r['z'][:,6:-1];truth=t.reshape(-1,2);label=(truth.sum(1)>0);rows=[];bootrows=[]
for j in range(len(r['g'])):
 g=r['g'][j][:,5:];m=r['o'][j][:,5:];rg=r['reg_coef'];ri=r['reg_intercept']
 for name,est in [('direct',a.inverse(g)),('affine',g@rg.T+ri),('phys',m),('naive',a.naive(r['y'])[:,5:])]:
  pred=est.reshape(-1,2);ba=balanced_accuracy_score(label,pred.sum(1)>0);delta=np.stack([truth.sum(1),truth[:,1]-truth[:,0]],1);hat=np.stack([pred.sum(1),pred[:,1]-pred[:,0]],1);wd=delta.copy();wh=hat.copy()
  for group in [False,True]:
   sel=label==group;wd[sel]-=wd[sel].mean(0);wh[sel]-=wh[sel].mean(0)
  corr=[np.corrcoef(delta[:,k],hat[:,k])[0,1] for k in range(2)];within=[np.corrcoef(wd[:,k],wh[:,k])[0,1] for k in range(2)];rows.append([j,name,ba,*corr,*within,*np.sqrt(np.mean((hat-delta)**2,axis=0))]);
  err=(est-t)**2;rng=np.random.default_rng(998+j);ix=rng.integers(len(t),size=(3000,len(t)));rm=np.sqrt(err.mean(1)[ix].mean(1));lo,hi=np.quantile(rm,[.025,.975],axis=0);bootrows.append([j,name,*lo,*hi])
pd.DataFrame(rows,columns='seed methode BA r_sum r_difference within_sum within_difference rmse_sum rmse_difference'.split()).to_csv(O/'modes.csv',index=False)
pd.DataFrame(bootrows,columns='seed methode lo_u lo_v hi_u hi_v'.split()).to_csv(O/'alignement_ic.csv',index=False)
print(pd.read_csv(O/'modes.csv').to_string(index=False))
# Paired trajectory bootstrap, averaged squared errors over the two fixed filter seeds.
g=r['g'][:,:,5:];o=r['o'][:,:,5:];rng=np.random.default_rng(9981);n=t.shape[0];ix=rng.integers(n,size=(3000,n));eo=((o-t)**2).mean((0,2));rows=[]
for name,est in [('direct',a.inverse(g)),('affine',g@r['reg_coef'].T+r['reg_intercept'])]:
 eg=((est-t)**2).mean((0,2));gain=1-np.sqrt(eo.mean(0)/eg.mean(0));b=1-np.sqrt(eo[ix].mean(1)/eg[ix].mean(1));lo,hi=np.quantile(b,[.025,.975],axis=0);rows.append([name,*gain,*lo,*hi])
pd.DataFrame(rows,columns='reference gain_u gain_v lo_u lo_v hi_u hi_v'.split()).to_csv(O/'gain_reconstruction.csv',index=False)
