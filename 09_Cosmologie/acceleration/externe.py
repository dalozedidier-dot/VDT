"""External distance and differential age checks with fixed shapes."""
from pathlib import Path
import sys
import hashlib
from urllib.request import urlretrieve
import pandas as pd
import numpy as np
from scipy.integrate import cumulative_trapezoid
from scipy.linalg import cho_factor,cho_solve
from acceleration import FILES,URL
from domains import expansion

BASE = "https://raw.githubusercontent.com/des-science/DES-SN5YR/c9a4fcafc4cbd19bd750dee47fc76194a45c181f/4_DISTANCES_COVMAT/"
sources = {
"des.csv":(BASE+"DES-Dovekie_HD.csv","2f57019d783eaa976df80a41b0054171a2d994ee9808d715ce850c2df5720aaf"),
"des.npz":(BASE+"STAT+SYS.npz","ffd3124b32148b1372bd95fda9299269f0352a9f8eee02d416c610e38495463b"),
"hz.csv":("https://raw.githubusercontent.com/zhangskt/cosmic-chronometers-H-z-data/5c057912548b546d17a3b05e2dd765d420f4cb32/Hz_data_32points.csv","b21d7f4cad7d9a52e2f0569406aada72bb3611777598268a15b36bde9479ed7f"),
"sn.dat":(URL+".dat",FILES["sn.dat"][1])}


def run(folder):
    folder.mkdir(exist_ok=True,parents=True)
    for name,(url,digest) in sources.items():
        path=folder/name
        if not path.exists():
            urlretrieve(url,path)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
    des=pd.read_csv(folder/"des.csv",sep=r"\s+",comment="#")
    pan=pd.read_csv(folder/"sn.dat",sep=r"\s+")
    cc=pd.read_csv(folder/"hz.csv")
    overlap=des.CID.isin(pan.CID)
    n=len(des)
    matrix=np.load(folder/"des.npz")
    assert n==matrix["nsn"][0]==1820
    prec=np.zeros((n,n))
    prec[np.triu_indices(n)]=matrix["cov"]
    prec+=np.triu(prec,1).T
    cov=cho_solve(cho_factor(prec),np.eye(n))
    np.testing.assert_allclose(prec@cov,np.eye(n),atol=1e-8)
    x=np.linspace(0,np.log(3),20001)
    shapes={"coasting":np.exp(x),"lcdm325":np.sqrt(1+.325*np.expm1(3*x)),
            "growth2":np.sqrt(expansion(x,.8,0,.3,2)[1])}
    rows=[]
    for group,mask in [("all",des.zHD>0),("des",des.IDSURVEY==10),
                       ("des_distinct",(des.IDSURVEY==10)&~overlap),
                       ("only_distinct",~overlap)]:
        ix=np.flatnonzero(mask)
        s=des.iloc[ix]
        c=cov[np.ix_(ix,ix)]
        l=cho_factor(c)
        u=cho_solve(l,np.ones(len(s)))
        for model,e in shapes.items():
            chi=cumulative_trapezoid(np.exp(x)/e,x,initial=0)
            r=s.MU.to_numpy()-5*np.log10((1+s.zHEL.to_numpy())*np.interp(np.log1p(s.zHD),x,chi))
            offset=u@r/u.sum()
            d=r-offset
            score=d@cho_solve(l,d)
            if group=="all":
                np.testing.assert_allclose(score,d@prec@d,rtol=1e-8)
            rows.append([group,len(s),model,offset,score])
    for name,sub in [("clocks_diag",cc),("clocks_flag_no",cc[cc.Correlated=="No"])]:
        for model,e in shapes.items():
            t=np.interp(np.log1p(sub.z),x,e)/sub.sigma_Hz.to_numpy()
            y=(sub.Hz/sub.sigma_Hz).to_numpy()
            h=t@y/(t@t)
            rows.append([name,len(sub),model,h,np.sum((y-h*t)**2)])
    return pd.DataFrame(rows,columns=["sample","n","shape","offset_or_H0","chi2"])


if __name__=="__main__":
    result=run(Path(sys.argv[1]))
    path=Path(__file__).with_name("externe.csv")
    print(result.to_string(index=False))
    if "--check" in sys.argv:
        pd.testing.assert_frame_equal(result,pd.read_csv(path),rtol=1e-6,atol=1e-7)
    else:
        result.to_csv(path,index=False,float_format="%.10g")
