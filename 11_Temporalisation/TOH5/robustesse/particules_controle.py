import numpy as np
import robustesse as m
# Same number of particles as the refined structural filter, with independent log-rate random walks.
m.P=768
_,pv=m.truth(m.NOM,2026122210,64);_,p=m.truth(m.NOM,2026122211); rows=[]
for j,sig in enumerate([.01,.05]):
 yv=pv+np.random.default_rng(2026122230+j).normal(0,sig,pv.shape);y=p+np.random.default_rng(2026122240+j).normal(0,sig,p.shape);grid=[.005,.02,.08,.2,.5]; es=np.stack([m.err(m.rate_pf(yv,sig,q,837),m.target(pv)).mean(0) for q in grid]); qs=[grid[i] for i in es.argmin(0)]; pred=m.by_channel(lambda q:m.rate_pf(y,sig,q,2026122260+j),qs); rm=np.sqrt(m.err(pred,m.target(p)).mean(0));row=[sig,*qs,*rm];rows.append(row);print(row,flush=True)
m.save('particules_768.csv','sigma param_p2 param_p3 rmse_p2 rmse_p3',rows)
