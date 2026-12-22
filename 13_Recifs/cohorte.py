from pathlib import Path
import pandas as pd,numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from threadpoolctl import threadpool_limits
threadpool_limits(1)
s=Path(__file__).parent
d=pd.read_csv(s/'suivi.csv',dtype={'REEF_ID':str})
p=d.pivot(index='REEF_ID',columns='REPORT_YEAR',values='MEAN_LIVE_CORAL')
out=[]
for drop in [.2,.3,.4]:
 rows=[]
 for y in range(1985,2019):
  for reef,v in p.reindex(columns=range(y-2,y+4)).dropna().iterrows():
   past,b,a,*z=v
   if b>0 and 1-a/b>=drop: rows.append([reef,b,a,1-a/b,y,past,*[int(t>=.8*b) for t in z]])
 df=pd.DataFrame(rows)
 ids=np.unique(df[0])
 x=df.iloc[:,1:6].to_numpy(float)
 for seed in range(20):
  fold=df[0].map({k:i%5 for i,k in enumerate(np.random.default_rng(20261219+seed).permutation(ids))}).to_numpy()
  for h in range(1,4):
   target=df[h+5].to_numpy()
   errs=[]
   for n in [4,5]:
    prob=np.zeros(len(df))
    for k in range(5):
     tr=fold!=k
     model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,tol=1e-8))
     model.fit(x[tr,:n],target[tr])
     prob[~tr]=model.predict_proba(x[~tr,:n])[:,1]
    errs.append(np.mean((target-prob)**2))
   out.append([drop,h,len(rows),len(ids),seed,*errs,errs[0]-errs[1]])
q=pd.DataFrame(out,columns='perte ans episodes recifs partition base histoire gain'.split())
import sys
if '--check' in sys.argv:
 pd.testing.assert_frame_equal(q,pd.read_csv(s/'cohorte.csv'),rtol=1e-5,atol=1e-7)
else:
 q.to_csv(s/'cohorte.csv',index=False)
print(q.groupby(['perte','ans','episodes','recifs']).gain.agg(['min','median','max',lambda t:(t>0).sum()]))
