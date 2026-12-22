'''Diagnostic post hoc : séparer les erreurs de l'initialisation et de la dynamique apprise. Les états exacts ne servent qu'à ce contrôle oracle, pas à l'entraînement.''' 
import numpy as np,pandas as pd
import toh6_indirect as a
import toh6_reference as m
from pathlib import Path
O=Path(__file__).parent
rows=[]
for sig in [.01,.05]:
 P,Z=a.sim(96,106020,T=80);y=P+sig*np.random.default_rng(106021).normal(size=P.shape);zh,xh=a.causal(y);z,x=Z[:,-1],np.exp(-P[:,-1]);r=np.load(O/f'indirect_{sig}.npz')['oracle_p']
 P,_=a.sim(512,106000,True);yy=P+sig*np.random.default_rng(106001).normal(size=P.shape);data=a.train_data(yy,True)
 for name,fit in [('partiel',m.fit_partial),('generique',m.fit_generic),('oracle',None)]:
  if fit is not None:
   f,_,_=fit(*data);D=float(pd.read_csv(O/f'indirect_parametres_{sig}.csv').query('apprentissage=="int" and modele==@name').D_validation.iloc[0])
  else:f,D=m.true,m.D
  for initial,z0,x0 in [('exact',z,x),('reconstruit',zh,xh)]:
   pred=[];clips=0
   for j in range(2):
    d=np.broadcast_to(np.eye(2)[j]*.25,(len(z),2));p,_,c=a.prop(z0,x0,d,f,D,.01,128,106040+j);q,_,e=a.prop(z0,x0,-d,f,D,.01,128,106040+j);pred.append((p-q)/.5);clips+=c+e
   rm=a.score(np.stack(pred,-1),r)
   for h,v in zip(a.H,rm):rows.append([sig,name,initial,h,v,D,clips])
pd.DataFrame(rows,columns='sigma modele initial horizon_t rmse_progression D clips'.split()).to_csv(O/'indirect_diagnostic.csv',index=False);print(pd.DataFrame(rows,columns='sigma modele initial horizon_t rmse_progression D clips'.split()).query('horizon_t==.5').to_string(index=False))
