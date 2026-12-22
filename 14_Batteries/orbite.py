"""Extraction depuis le dossier cleaned_dataset ou analyse des indicateurs figés."""
from pathlib import Path
import sys
import pandas as pd
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

root=Path(__file__).parent
def extract(src):
    meta=pd.read_csv(src/'metadata.csv')
    rows=[]
    for b in ['B0005','B0006','B0007','B0018']:
        re=rct=cap=np.nan
        j=0
        for r in meta[meta.battery_id==b].itertuples():
            if r.type=='impedance' and pd.notna(r.Re) and pd.notna(r.Rct):
                re,rct=float(r.Re),float(r.Rct)
            if r.type!='discharge': continue
            j+=1
            a=pd.read_csv(src/'data'/r.filename)
            t=a.Time.to_numpy()
            i=-a.Current_measured.to_numpy()
            v=a.Voltage_measured.to_numpy()
            T=a.Temperature_measured.to_numpy()
            q=np.r_[0,np.cumsum(np.diff(t)*(i[1:]+i[:-1])/7200)]
            idx=np.where(abs(i-2)<.05)[0]
            vals=[b,j,r.filename,cap,re,rct]
            for u in [3.8,3.55,3.3]:
                k=np.where(v[idx]<=u)[0][0]
                assert k>0
                l,h=idx[k-1:k+1]
                vals.extend(x[l]+(x[h]-x[l])*(v[l]-u)/(v[l]-v[h]) for x in (q,T))
            rows.append(vals)
            cap=float(r.Capacity)
    return pd.DataFrame(rows,columns='cell cycle file capacity_prev Re Rct Q80 T80 Q55 T55 Q30 T30'.split())

if len(sys.argv)>1:
    extract(Path(sys.argv[1])).to_csv(root/'orbites.csv',index=False)
d=pd.read_csv(root/'orbites.csv').dropna().copy()
d['soc']=1-d.Q80/d.capacity_prev
d['dq']=d.Q55-d.Q80
d['dt']=d.T55-d.T80
d['heat']=d.T30-d.T55
d['charge']=d.Q30-d.Q55
base=['cycle','soc','capacity_prev','Re','Rct','T55','Q55']
for b in d.cell.unique():
    train=d.cell!=b
    for target in ['heat','charge']:
        err=[]
        for cols in [base,base+['dq','dt']]:
            fit=make_pipeline(StandardScaler(),Ridge(alpha=1)).fit(d.loc[train,cols],d.loc[train,target])
            err.append(np.mean(abs(fit.predict(d.loc[~train,cols])-d.loc[~train,target])))
        print(b,sum(~train),target,*np.round(err,5),round(100*(1-err[1]/err[0]),2))
