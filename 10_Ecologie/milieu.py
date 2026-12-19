"""Past weather and satellite proxies aligned to the seventh survey."""
from portal import panel,SPECIES
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import sys


def environment(root):
    d=panel(root)
    moon=pd.read_csv(root/"Rodents/moon_dates.csv")
    dates=pd.to_datetime(moon.set_index("newmoonnumber").censusdate)
    d["date"]=(d.moon+6).map(dates)
    w=pd.read_csv(root/"Weather/Portal_weather.csv",usecols=["timestamp","airtemp","precipitation"])
    w["date"]=pd.to_datetime(w.timestamp).dt.normalize()
    w=w.drop_duplicates("timestamp").set_index("date")
    daily=w[["airtemp","precipitation"]].resample("D").agg(["mean","count"])
    climate=pd.DataFrame({"temp":daily.airtemp["mean"],"rain":daily.precipitation["mean"]*24})
    climate=climate.where((daily.airtemp["count"]>=22)&(daily.precipitation["count"]>=22),np.nan)
    climate=climate.rolling(60,min_periods=57).mean().shift(1)
    d=d.join(climate,on="date")
    veg=pd.read_csv(root/"NDVI/ndvi.csv")
    # Use one sensor only and leave 30 days for the composite observation.
    v=veg[veg.sensor=="MODIS"].copy()
    v["date"]=pd.to_datetime(v.date)+pd.Timedelta(days=30)
    d=pd.merge_asof(d.sort_values("date"),v[["date","ndvi"]].sort_values("date"),
                    on="date",direction="backward",tolerance=pd.Timedelta(days=45))
    return d


def run(root):
    data=environment(root)
    rows=[]
    for controls in [[],["temp","rain"],["temp","rain","ndvi"]]:
        d=data.dropna(subset=controls)
        for cut in [2010,2015]:
            if controls and "ndvi" in controls and cut>2010:
                continue
            parts=[]
            for sp in SPECIES:
                s=d[d.species==sp]
                z=np.log1p(s.x6.to_numpy())
                season=s.month.to_numpy()*np.pi/6
                x=np.column_stack([z,z>0,np.sin(season),np.cos(season),s[controls]])
                old=s[["x"+str(i) for i in range(6)]].to_numpy()
                mem=np.column_stack([x,np.log1p(old.mean(axis=1)),(old>0).mean(axis=1)])
                cubic=np.column_stack([mem,z*z,z**3])
                for plot in s.loc[s["first"]>=cut,"plot"].unique():
                    train=(s.year<cut)&(s["plot"]!=plot)
                    test=(s["first"]>=cut)&(s["plot"]==plot)
                    if s.y[train].nunique()!=2:
                        raise ValueError("Missing contrast")
                    loss=[]
                    for a in [x,mem,cubic]:
                        fit=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,tol=1e-8))
                        fit.fit(a[train],s.y[train])
                        loss.append((fit.predict_proba(a[test])[:,1]-s.y[test].to_numpy())**2)
                    parts.append(pd.DataFrame(np.array(loss).T,columns=["base","past","poly"]).assign(sp=sp))
            losses=pd.concat(parts)
            for key,sub in [("all",losses)]+list(losses.groupby("sp")):
                b,h,p=sub[["base","past","poly"]].mean()
                rows.append(["+".join(controls) or "season",cut,key,len(sub),b,h,p,b-h,h-p])
    return pd.DataFrame(rows,columns="controls cut species n base history polynomial history_gain polynomial_gain".split())


if __name__=="__main__":
    result=run(Path(sys.argv[1]))
    path=Path(__file__).with_name("milieu.csv")
    print(result.query("species=='all'").to_string(index=False))
    if "--check" in sys.argv:
        pd.testing.assert_frame_equal(result,pd.read_csv(path),rtol=1e-5,atol=1e-7)
    else:
        result.to_csv(path,index=False,float_format="%.10g")
