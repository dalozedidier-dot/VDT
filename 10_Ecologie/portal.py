"""Portal rodent surveys. Forecast detection, never infer extinction from a zero."""
from pathlib import Path
import argparse
import hashlib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parent
REV = "18698ae96b0b2d47a88fdb3e0116af0aac75f834"
FILES = ["Rodents/Portal_rodent.csv","Rodents/Portal_rodent_trapping.csv",
         "Rodents/moon_dates.csv","SiteandMethods/Portal_plots.csv"]
SPECIES = ["DM","DO","PB","PP","OT","PM"]


def panel(root):
    frames = []
    for path in FILES:
        raw = (root/path).read_bytes().replace(b"\r\n",b"\n")
        expected = (ROOT/"sources.sha256").read_text().splitlines()[len(frames)].split()[0]
        if hashlib.sha256(raw).hexdigest()!=expected:
            raise ValueError(path)
        frames.append(pd.read_csv(root/path, low_memory=False))
    r,t,m,p = frames
    keys = ["period","plot"]
    t = t.query("period>0 and sampled==1 and effort==49 and qcflag==1").copy()
    t = t.merge(m.dropna(subset=["period"])[["period","newmoonnumber"]],on="period",validate="many_to_one")
    t = t.merge(p,on=["plot","year","month"],validate="many_to_one")
    t = t[t.treatment=="control"]
    r = r[(r.period>0)&r.period.isin(t.period)&r["plot"].isin(t["plot"])].copy()
    r[keys] = r[keys].astype(int)
    bad = r[r.note1.isin([4,5,6,10,14,18])][keys].drop_duplicates()
    t = t.merge(bad,on=keys,how="left",indicator=True).query("_merge=='left_only'")
    r = r[r.species.isin(SPECIES)&~r.note1.isin([7,8,9,11,13,15,17])]
    counts = r.groupby(keys+["species"]).size().unstack(fill_value=0)
    t = t.join(counts,on=keys).sort_values(["plot","newmoonnumber"])
    t[SPECIES] = t[SPECIES].fillna(0)
    rows = []
    for plot,g in t.groupby("plot"):
        moon = g.newmoonnumber.to_numpy()
        if np.any(np.diff(moon)<=0):
            raise ValueError("Duplicated census")
        for i in np.flatnonzero(moon[7:]-moon[:-7]==7):
            a = g.iloc[i:i+8]
            for species in SPECIES:
                past = a[species].to_numpy()
                rows.append([plot,moon[i],a.year.iloc[0],a.year.iloc[-1],
                             a.month.iloc[-2],species,*past[:-1],int(past[-1]>0)])
    return pd.DataFrame(rows,columns=["plot","moon","first","year","month","species",
                                      *["x"+str(i) for i in range(7)],"y"])


def forecast(d,cut):
    y = d.y.to_numpy()
    plot = d["plot"].to_numpy()
    angle = d.month.to_numpy()*np.pi/6
    h = d[["x"+str(i) for i in range(7)]].to_numpy()
    current = h[:,-1]
    old = h[:,:-1]
    base = np.column_stack([np.sin(angle),np.cos(angle),np.log1p(current),current>0])
    memory = np.column_stack([base,np.log1p(old.mean(axis=1)),(old>0).mean(axis=1)])
    ret = ((h[:,:-2]>0)&(h[:,1:-1]==0)&(h[:,2:]>0)).sum(axis=1)
    ordered = np.column_stack([memory,np.log1p(old[:,-1]),old[:,-1]>0,ret])
    placebo = np.column_stack([base,np.random.default_rng(413).normal(size=(len(d),2))])
    recent = np.column_stack([base,np.log1p(old[:,-1]),old[:,-1]>0])
    rich = np.column_stack([recent,memory[:,-2:]])
    pred = []
    for k in np.unique(plot[d["first"]>=cut]):
        train = (plot!=k)&(d.year.to_numpy()<cut)
        test = (plot==k)&(d["first"].to_numpy()>=cut)
        if len(np.unique(y[train]))<2:
            raise ValueError("No class contrast")
        out = d.loc[test,["plot","moon","year","species","x6","y"]].copy()
        for name,x in zip(["current","history","order","placebo","recent","rich"],[base,memory,ordered,placebo,recent,rich]):
            model = LogisticRegression(C=1,solver="lbfgs",max_iter=1000,tol=1e-9)
            model.fit(x[train],y[train])
            out[name] = model.predict_proba(x[test])[:,1]
        pred.append(out)
    return pd.concat(pred)


def scores(d,cut,name):
    losses = d[["current","history","order","placebo","recent","rich"]].sub(d.y,axis=0)**2
    delta = losses.current-losses.history
    boot = []
    for key in ["plot","year"]:
        by = delta.groupby(d[key]).agg(["sum","size"]).to_numpy()
        rng = np.random.default_rng(723)
        totals = by[rng.integers(len(by),size=(5000,len(by)))].sum(axis=1)
        boot.extend(np.quantile(totals[:,0]/totals[:,1],[.025,.975]))
    return [cut,name,len(d),d["plot"].nunique(),d.year.nunique(),d.y.mean(),
            *losses.mean(),(losses.recent-losses.rich).mean(),(losses.rich-losses.order).mean(),delta.mean(),(losses.history-losses.order).mean(),*boot]


def run(root):
    data = panel(root)
    rows = []
    for cut in [2005,2010,2015]:
        parts = []
        for sp in SPECIES:
            pred = forecast(data[data.species==sp],cut)
            parts.append(pred)
            rows.append(scores(pred,cut,sp))
        allpred = pd.concat(parts,ignore_index=True)
        for label,subset in [("all",allpred),("absent",allpred[allpred.x6==0]),
                             ("detected",allpred[allpred.x6>0])]:
            rows.append(scores(subset,cut,label))
        spaced = []
        for _,g in allpred.groupby(["species","plot"]):
            last = -100
            for i,moon in g.moon.items():
                if moon >= last+8:
                    spaced.append(i)
                    last = moon
        rows.append(scores(allpred.loc[spaced],cut,"spaced"))
    return pd.DataFrame(rows,columns=["cut","species","n","plots","years","frequency",
        "current","history","order","placebo","recent","rich","older_gain","return_gain","gain","order_gain","plot_lo","plot_hi","year_lo","year_hi"])


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    result = run(args.source)
    print(result[result.cut==2010].round(5).to_string(index=False))
    path = ROOT/"portal.csv"
    if args.check:
        pd.testing.assert_frame_equal(result,pd.read_csv(path),rtol=1e-5,atol=1e-7)
    else:
        result.to_csv(path,index=False,float_format="%.10g")
