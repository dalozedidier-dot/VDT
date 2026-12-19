"""Flat-space kinematic contrasts and conditional two-domain budgets."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from urllib.request import urlretrieve

import numpy as np
import pandas as pd
from scipy.linalg import solve_triangular
from scipy.optimize import minimize_scalar, brentq
from scipy.stats import norm

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/"scripts"))
from bao_test import read
from dust import search
from domains import scan, outside, full_test, local_test

URL = ("https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/"
       "82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES")
FILES = {"sn.dat": (".dat","1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8"),
         "sn.cov": ("_STAT%2BSYS.cov","abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc")}


def load(folder):
    folder.mkdir(exist_ok=True,parents=True)
    for name,(ext,digest) in FILES.items():
        path = folder/name
        if not path.exists():
            urlretrieve(URL+ext,path)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
    s = pd.read_csv(folder/"sn.dat",sep=r"\s+")
    raw = np.loadtxt(folder/"sn.cov")
    assert len(s)==raw[0]==1701
    c = raw[1:].reshape(len(s),len(s))
    assert np.max(abs(c-c.T))<1e-7
    return s,(c+c.T)/2


def bao():
    z,y,c = read()
    a = np.column_stack([-np.eye(len(z)),np.diag((1+z)*np.log1p(z))])
    residual = a@y
    se = np.sqrt(np.diag(a@c@a.T))
    score = residual/se
    return pd.DataFrame(dict(z=z,residual=residual,se=se,score=score,
                             p_corrected=np.minimum(1,6*norm.sf(score))))


def contrast(s,c,low,high):
    z = s.zHD.to_numpy()
    r = s.m_b_corr.to_numpy()-5*np.log10((1+s.zHEL)*np.log1p(z))
    counts = s.groupby("CID").CID.transform("size").to_numpy()
    def weights(bounds):
        keep = (z>=bounds[0])&(z<bounds[1])
        w = keep.astype(float)/counts
        if not w.sum():
            raise ValueError("Empty bin")
        return w/w.sum(),s.loc[keep,"CID"].nunique()
    a,n = weights(low)
    b,m = weights(high)
    w = b-a
    se = np.sqrt(w@c@w)
    delta = w@r
    return dict(near=n,far=m,delta=delta,se=se,score=delta/se,p=norm.sf(delta/se))


def profile(s,c,mode):
    z = s.zHD.to_numpy()
    l = np.linalg.cholesky(c)
    def white(x):
        return solve_triangular(l,x,lower=True,check_finite=False)
    m = s.m_b_corr.to_numpy()-5*np.log10(1+s.zHEL.to_numpy())
    unit = white(np.ones(len(z)))
    u,v = np.polynomial.legendre.leggauss(40)
    grid = (1+z[:,None]*(1+u)/2)**3-1
    def loss(p):
        if mode=="matter":
            d = z/2*((1+p*grid)**-.5@v)
        else:
            d = np.log1p(z) if p==0 else -np.expm1(-p*np.log1p(z))/p
        r = white(m-5*np.log10(d))
        r -= unit*(unit@r)/(unit@unit)
        return r@r
    lo,hi = ((.01,.99) if mode=="matter" else (-3,3))
    opt = minimize_scalar(loss,method="bounded",bounds=(lo,hi),options={"xatol":1e-10})
    def bound(p):
        return loss(p)-opt.fun-3.841459
    interval = [brentq(bound,opt.x,b) if bound(b)>0 else None for b in (lo,hi)]
    return dict(n=len(s),best=opt.x,ci95=interval,chi2=opt.fun,dof=len(s)-2,
                chi2_coast=loss(0) if mode=="q" else None)


def budget(f,wall,om,q):
    # wall = H_wall/H, with 0 <= wall <= 1
    required = 1.5*om-3*q
    supplied = 6*(1-f)/f*(1-wall)**2
    return dict(required=required,supplied=supplied,gap=required-supplied,
                critical_fraction=6*(1-wall)**2/(required+6*(1-wall)**2))


def report(folder):
    s,c = load(folder)
    keep = (s.IS_CALIBRATOR==0)&(s.zHD>=.023)
    def subset(mask):
        idx = np.flatnonzero(mask)
        return s.iloc[idx],c[np.ix_(idx,idx)]
    data,cov = subset(keep)
    case = {}
    for key,low,high in [
        ("reference",(.023,.1),(.2,.5)),("near04",(.04,.1),(.2,.5)),
        ("far03",(.023,.1),(.3,.6)),("far05",(.023,.1),(.5,1.)),
        ("within",(.1,.2),(.3,.5))]:
        case[key] = contrast(data,cov,low,high)
    for survey,g in data.groupby("IDSURVEY"):
        if (g.zHD.between(.1,.2,inclusive="left").sum()>=10 and
                g.zHD.between(.3,.5,inclusive="left").sum()>=10):
            case["within_"+str(survey)] = contrast(*subset(keep&(s.IDSURVEY==survey)),(.1,.2),(.3,.5))
    drops = {}
    for survey in data.IDSURVEY.unique():
        drops[str(survey)] = contrast(*subset(keep&(s.IDSURVEY!=survey)),(.023,.1),(.2,.5))
    q = {str(end):profile(*subset(keep&(s.zHD<end)),"q") for end in [.15,.3,.5,.8,1.5]}
    lcdm = profile(data,cov,"matter")
    om = lcdm["best"]
    grid = scan(data,cov,read())
    check = {name:outside(model,read()) for name,model in [
        ("best",grid["best"]),("fixed",grid["fixed"][1]),("static",grid["article"]),("flat_030",None)]}
    full = {key:full_test(data,cov,read(),mod) for key,mod in [
        ("matter",dict(matter=grid["matched"]["matter"]["value"])),
        ("growth2",dict(f0=.8,wall=grid["matched"]["growth2"]["value"],om=.30,k=2))]}
    local = local_test(.8,grid["matched"]["growth2"]["value"],.3,2)
    return dict(dust=search(data,cov,read()),local=local,full=full,domains=grid,external=check,contrasts=case,omit_survey=drops,bao=bao().to_dict("records"),
                constant_q=q,flat_lcdm=lcdm,q0=1.5*om-1,
                article=budget(.8,0,.30,-.55),
                conditional=[dict(f=f,wall=h,**budget(f,h,om,1.5*om-1))
                             for f in [.6,.7,.75,.8,.85,.9] for h in [0,.1,.25,.5]])


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache",type=Path)
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    out = report(args.cache)
    path = ROOT/"resultats.json"
    if args.check:
        def compare(a,b):
            if isinstance(a,dict):
                assert a.keys()==b.keys()
                for key in a:
                    compare(a[key],b[key])
            elif isinstance(a,list):
                for i,j in zip(a,b,strict=True):
                    compare(i,j)
            elif a is None:
                assert b is None
            else:
                np.testing.assert_allclose(a,b,rtol=1e-5,atol=1e-8)
        compare(out,json.loads(path.read_text()))
    else:
        path.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(out["contrasts"],out["flat_lcdm"],out["constant_q"])
