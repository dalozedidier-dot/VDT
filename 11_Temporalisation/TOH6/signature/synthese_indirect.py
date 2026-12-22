import pandas as pd,numpy as np
from pathlib import Path
O=Path(__file__).parent
rows=[]
for sig in [.01,.05]:
 a=np.load(O/f'indirect_{sig}.npz');r=a['oracle_p']; ix=np.random.default_rng(106100).integers(len(r),size=(3000,len(r)))
 for train in ['obs','int']:
  x=((a[train+'_partiel_p']-r)**2).mean((2,3));y=((a[train+'_generique_p']-r)**2).mean((2,3));g=1-np.sqrt(x.mean(0)/y.mean(0));b=1-np.sqrt(x[ix].mean(1)/y[ix].mean(1));lo,hi=np.quantile(b,[.025,.975],axis=0)
  for i,h in enumerate([.05,.2,.5]):rows.append([sig,train,h,g[i],lo[i],hi[i]])
pd.DataFrame(rows,columns='sigma apprentissage horizon_t gain lo hi'.split()).to_csv(O/'indirect_comparaisons.csv',index=False)
