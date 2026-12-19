import hashlib
from pathlib import Path
import sys
import pandas as pd
import numpy as np
from scipy.stats import spearmanr
from urllib.request import urlretrieve

ROOT=Path(__file__).resolve().parent
BASE="https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/1dcc2bf5f955cc1224a3e1307256e1fe86b68dae/csv/agridat/"


def trial(name,raw):
    d=raw.rename(columns={"site":"loc"}).dropna(subset=["yield","loc","gen"]).copy()
    if "year" not in d:
        d["year"]=0
    d=d.groupby(["loc","year","gen"],as_index=False)["yield"].mean()
    g=d.groupby(["loc","year"])["yield"]
    d["relative"]=d["yield"]/g.transform("mean")
    d=d[g.transform("size")>=4].copy()
    rows=[]
    for threshold in (.9,1.,1.1):
        d["hit"]=(d.relative>=threshold).astype(float)
        for loc in sorted(d["loc"].unique()):
            train=d[d["loc"]!=loc]
            history=train.groupby("gen").agg(n=("relative","size"),avg=("relative","mean"),
                                              coverage=("hit","mean"))
            test=d[d["loc"]==loc].join(history[history.n>=3],on="gen").dropna()
            for year,v in test.groupby("year"):
                if len(v)<4 or min(v.coverage.nunique(),v.avg.nunique(),v.relative.nunique())<2:
                    continue
                a=spearmanr(v.relative,v.avg).statistic
                b=spearmanr(v.relative,v.coverage).statistic
                rows.append([name,threshold,loc,year,len(v),a,b,b-a])
    return rows


def run(folder):
    folder.mkdir(exist_ok=True,parents=True)
    data={}
    for line in (ROOT/"sources.sha256").read_text().splitlines():
        digest,file=line.split()
        path=folder/file
        if not path.exists():
            urlretrieve(BASE+file,path)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(file)
        data[path.stem]=pd.read_csv(path)
    pairs=[]
    for name,keys in [("payne.wheat",["rotation","year"]),("gomez.multilocsplitplot",["loc"])]:
        table=data.pop(name).pivot_table(index=keys,columns="nitro",values="yield",aggfunc="mean")
        for dose in table.columns[1:]:
            delta=(table[dose]-table[0]).dropna()
            pairs.append([name,dose,len(delta),delta.mean(),delta.median(),(delta>0).sum()])
    rows=[]
    for name,d in data.items():
        rows.extend(trial(name,d))
    return {"sites":pd.DataFrame(rows,columns="dataset threshold site year n mean_rank coverage_rank difference".split()),
            "contrastes":pd.DataFrame(pairs,columns="dataset dose pairs mean_delta median_delta positive".split())}


if __name__=="__main__":
    for key,t in run(Path(sys.argv[1])).items():
        path=ROOT/(key+".csv")
        if "--check" in sys.argv:
            pd.testing.assert_frame_equal(t,pd.read_csv(path),atol=1e-8,rtol=1e-6)
        else:
            t.to_csv(path,index=False,float_format="%.10g")
        if key=="sites":
            print(t.groupby(["dataset","threshold"]).difference.agg(["size","mean"]))
        else:
            print(t)
