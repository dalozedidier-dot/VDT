from pathlib import Path
import sys
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

root=Path(__file__).parent
d=pd.read_csv(root/"suivi.csv",dtype={"REEF_ID":str})
assert not d.duplicated(["REEF_ID","REPORT_YEAR"]).any()
p=d.pivot(index="REEF_ID",columns="REPORT_YEAR",values="MEAN_LIVE_CORAL")
rows=[]
for horizon in [1,2,3]:
    for yr in range(1985,2022-horizon):
        for reef,values in p.reindex(columns=[yr-2,yr-1,yr,yr+horizon]).dropna().iterrows():
            past,before,now,later=values
            rows.append([reef,yr,horizon,past,before,now,later,1-now/before,int(later>=.8*before)])
events=pd.DataFrame(rows,columns="reef year horizon past before now later loss recovered".split())
results=[]
for horizon in (1,2,3):
    for drop in (.2,.3,.4):
        s=events[(events.horizon==horizon)&(events.loss>=drop)].copy()
        ids=sorted(s.reef.unique())
        np.random.default_rng(20261219).shuffle(ids)
        fold=s.reef.map({k:i%5 for i,k in enumerate(ids)})
        for model,cols in [("base",["before","now","loss","year"]),("history",["before","now","loss","year","past"])]:
            for k in range(5):
                train,test=fold!=k,fold==k
                assert not set(s.reef[train]).intersection(s.reef[test])
                fit=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,tol=1e-8))
                fit.fit(s.loc[train,cols],s.recovered[train])
                s.loc[test,model]=fit.predict_proba(s.loc[test,cols])[:,1]
        a=(s.recovered-s.base)**2
        b=(s.recovered-s.history)**2
        results.append([horizon,drop,len(s),len(ids),s.recovered.mean(),a.mean(),b.mean(),(a-b).mean()])
out=pd.DataFrame(results,columns="years loss events reefs recovery base history gain".split())
print(out.round(5).to_string(index=False))
if "--check" in sys.argv:
    pd.testing.assert_frame_equal(out,pd.read_csv(root/"reprise.csv"),atol=1e-7,rtol=1e-5)
else:
    out.to_csv(root/"reprise.csv",index=False,float_format="%.10g")

# At t+1 the recovery flag is known. Assess a new observation at t+2.
r=events[(events.horizon==1)&(events.loss>=.30)].copy()
r["future"]=[p.loc[i,y+2] if y+2 in p.columns else np.nan for i,y in zip(r.reef,r.year)]
r=r.dropna().reset_index(drop=True)
r["held"]=(r.future>=.8*r.before).astype(int)
r["ratio"]=r.later/r.before
r["trend"]=r.before/r.past-1
r["deficit"]=1-r.ratio
ids=sorted(r.reef.unique())
np.random.default_rng(20261219).shuffle(ids)
fold=r.reef.map({k:i%5 for i,k in enumerate(ids)})
from sklearn.linear_model import Ridge
checks=[]
for name,target,base,extra in [
    ("regime","deficit",["year","before","now","loss"],"trend"),
    ("deficit","held",["year","before","now","loss","trend"],"deficit"),
    ("return","held",["year","before","now","loss","later","ratio"],"recovered")]:
    losses=[]
    for cols in [base,base+[extra]]:
        pred=np.zeros(len(r))
        for k in range(5):
            train,test=fold!=k,fold==k
            cont=target=="deficit"
            fit=make_pipeline(StandardScaler(),Ridge() if cont else LogisticRegression(max_iter=1000,tol=1e-8))
            fit.fit(r.loc[train,cols],r.loc[train,target])
            pred[test]=fit.predict(r.loc[test,cols]) if cont else fit.predict_proba(r.loc[test,cols])[:,1]
        losses.append(np.mean((pred-r[target])**2))
    checks.append([name,len(r),len(ids),*losses,losses[0]-losses[1]])
follow=pd.DataFrame(checks,columns="test events reefs base extended gain".split())
print(follow.to_string(index=False))
if "--check" in sys.argv:
    pd.testing.assert_frame_equal(follow,pd.read_csv(root/"suite.csv"),atol=1e-7,rtol=1e-5)
else:
    follow.to_csv(root/"suite.csv",index=False,float_format="%.10g")
