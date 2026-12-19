"""Pantheon+ x DESIVAST. Run from 09_Cosmologie, with a work directory."""
import argparse
import hashlib
from pathlib import Path
from urllib.request import urlretrieve
import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.integrate import quad
from scipy.linalg import solve_triangular
from scipy.stats import norm

SN = ("https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/"
      "82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES")
VF = "https://data.desi.lbl.gov/public/dr1/vac/dr1/desivast/v1.0/DESIVAST_BGS_VOLLIM_VoidFinder_"
ZOB = VF.replace("VoidFinder","V2_ZOBOV")
FILES = {
    "ZNGC.fits": (ZOB+"NGC.fits","70ddfe3fcc7183597435d62c75651c96271a0a7c364b4bb439ba1f9507f91c37"),
    "ZSGC.fits": (ZOB+"SGC.fits","acbc1551ed64e38cfc489763939240844b18521095e9d667632ed1c7d5f8ed8a"),
    "sn.dat": (SN+".dat", "1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8"),
    "sn.cov": (SN+"_STAT%2BSYS.cov", "abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc"),
    "NGC.fits": (VF+"NGC.fits", "c69f2f7b2b1fed4554527475dd96584169b1ead5bbcd0c152164200e6a2f34c8"),
    "SGC.fits": (VF+"SGC.fits", "47c43b9b446f4bcb47cbc023115ac5297f9afb0045aea96d853649a80d7219c1")}


def fetch(root):
    root.mkdir(exist_ok=True, parents=True)
    for name, (url, digest) in FILES.items():
        path = root/name
        if not path.exists():
            urlretrieve(url, path)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch: {path}")


def distance(z, om=.315):
    return 2997.92458*quad(lambda x: (om*(1+x)**3+1-om)**-.5, 0, z)[0]


def chords(u, centers, radii, limit):
    t = centers @ u
    h2 = radii**2 - (np.einsum("ij,ij->i", centers, centers)-t*t)
    hit = h2 > 0
    h = np.sqrt(h2[hit])
    lo = np.maximum(0, t[hit]-h)
    hi = np.minimum(limit, t[hit]+h)
    merged = []
    for a, b in sorted(zip(lo, hi)):
        if a >= b:
            continue
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(b, merged[-1][1])
        else:
            merged.append([a,b])
    return merged


def spheres(root):
    arrays = []
    for cap in ("NGC", "SGC"):
        with fits.open(root/(cap+".fits")) as f:
            m, h = f["MAXIMALS"].data, f["HOLES"].data
            inner = m["VOID"][m["EDGE"] == 0]
            for tab, mask in [(h,np.isin(h["VOID"], inner)),(m,m["EDGE"] == 0)]:
                arrays.append(np.column_stack([tab[k][mask] for k in ("X","Y","Z","RADIUS")]))
    return [np.ascontiguousarray(np.vstack(arrays[i::2])) for i in range(2)]


def trace(sn, catalog):
    records = []
    for r in sn.drop_duplicates("CID").itertuples():
        a, b = np.radians([r.RA,r.DEC])
        u = np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)])
        d = distance(r.zHD)
        limit = min(677.4,d)
        row = dict(CID=r.CID, limit=limit)
        for tag, table in zip(("holes","cores"),catalog):
            seg = chords(u, table[:,:3], table[:,3], limit)
            widths = [v-w for w,v in seg]
            row[tag+"_total"] = sum(widths)/limit
            row[tag+"_long"] = max(widths, default=0)/limit
            row[tag+"_n"] = len(seg)
            row[tag+"_weight"] = sum(((v*v-w*w)/2-(v**3-w**3)/(3*d))
                                     for w,v in seg)/limit**2
        records.append(row)
    return pd.DataFrame(records)

def galaxy_controls(sn, tracks, root):
    """Count BGS tracers in finite cylinders, independent of supernova brightness."""
    from scipy.spatial import cKDTree
    samples = []
    for cap in ("NGC","SGC"):
        with fits.open(root/("Z"+cap+".fits")) as f:
            g = f["GALZONE"].data
            samples.append(np.column_stack([g[k][g["OUT"]==0] for k in ("X","Y","Z","EDGE")]))
    gal = np.vstack(samples)
    tree = cKDTree(gal[:,:3])
    pos = sn.drop_duplicates("CID").set_index("CID")
    data = []
    for row in tracks[tracks.holes_n>0].itertuples():
        s = pos.loc[row.CID]
        a,b = np.radians([s.RA,s.DEC])
        u = np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)])
        # Exact candidate superset via balls at most 10 Mpc/h apart.
        grid = np.linspace(0,row.limit,int(np.ceil(row.limit/10))+1)
        ids = np.unique(np.concatenate(tree.query_ball_point(grid[:,None]*u,21))).astype(int)
        xyz = gal[ids,:3]
        t = xyz@u
        rp2 = np.sum(xyz*xyz,axis=1)-t*t
        rec = dict(CID=row.CID)
        for radius in (5,10,20):
            ok = (t>0)&(t<row.limit)&(rp2<radius**2)
            volume = np.pi*radius**2*row.limit
            rec["density"+str(radius)] = ok.sum()/volume
            if radius == 10:
                rec["edge"] = gal[ids[ok],3].mean()
                q = t[ok]/distance(s.zHD)
                rec["weighted"] = np.sum(q*(1-q))/volume
        data.append(rec)
    return tracks.merge(pd.DataFrame(data),on="CID",how="left",validate="one_to_one")

\
def fit(s, cov, tag="holes", om=.315, redshift="zHD", extra=(), diagonal=False):
    # Residualize the longest segment against the other columns in whitened space.
    z = s[redshift].to_numpy()
    mu = 25 + 5*np.log10((1+s.zHEL.to_numpy()) *
                          np.array([distance(x, om) for x in z])/.7)
    response = s.m_b_corr.to_numpy()-mu
    idx = s.index.to_numpy()
    c = cov[np.ix_(idx,idx)]
    if diagonal:
        c = np.diag(c.diagonal())
    l = np.linalg.cholesky(c)
    survey = pd.get_dummies(s.IDSURVEY,dtype=float).to_numpy()
    base = np.column_stack([survey, np.log(z), s[tag+"_total"], *[s[k] for k in extra]])
    target = s[tag+"_long"].to_numpy()/.1
    w = solve_triangular(l,np.column_stack([base,target,response]),lower=True)
    b, x, y = w[:,:-2],w[:,-2],w[:,-1]
    xr = x-b@np.linalg.lstsq(b,x,rcond=None)[0]
    dof = len(s)-np.linalg.matrix_rank(w[:,:-1])
    if xr@xr < 1e-10 or dof < 2:
        raise ValueError("Insufficient independent information")
    se = 1/np.linalg.norm(xr)
    slope = (xr@y)*se**2
    res = y-w[:,:-1]@np.linalg.lstsq(w[:,:-1],y,rcond=None)[0]
    return dict(n=len(s), dof=dof, mag_per_10pp=slope, se=se, lo=slope-1.96*se,
                hi=slope+1.96*se, p=2*norm.sf(abs(slope/se)), chi2=res@res,
                power80_approx=2.802*se, information_ratio=xr@xr/(x@x))


def load(root):
    fetch(root)
    sn = pd.read_csv(root/"sn.dat",sep=r"\s+")
    if sn.groupby("CID")[["RA","DEC","zHD"]].nunique().max().max()!=1:
        raise ValueError("Ambiguous sightline")
    raw = np.loadtxt(root/"sn.cov")
    if raw[0] != len(sn):
        raise ValueError("Covariance dimension")
    c = raw[1:].reshape(len(sn),len(sn))
    if abs(c-c.T).max()>1e-7:
        raise ValueError("Covariance symmetry")
    return sn,(c+c.T)/2


def analyze(sn, tracks, c):
    s = sn.join(tracks.set_index("CID"),on="CID",validate="many_to_one")
    if s.limit.isna().any():
        raise ValueError("Missing sightline")
    cases = {}
    for label, cut in [("background",.24),("extended",.023)]:
        sample = s[(s.holes_n>0)&(s.zHD>cut)]
        variants = dict(reference={}, diagonal=dict(diagonal=True),
                        omega27=dict(om=.27),omega36=dict(om=.36),
                        cmb=dict(redshift="zCMB"), position=dict(extra=["holes_weight"]),
                        hosts=dict(extra=["HOST_LOGMASS","c","x1","MWEBV"]))
        for radius in (5,10,20):
            variants["density"+str(radius)] = dict(extra=["density"+str(radius)])
        variants["weighted"] = dict(extra=["weighted","holes_weight"])
        variants["edge"] = dict(extra=["density10","edge"])
        for key, kw in variants.items():
            cases[label+"_"+key] = fit(sample,c,**kw)
        for key, sub in [("multiple",sample[sample.holes_n>1]),
                         ("survey1",sample[sample.IDSURVEY==1]),
                         ("cores",s[(s.cores_n>0)&(s.zHD>cut)])]:
            cases[label+"_"+key] = fit(sub,c,tag="cores" if key=="cores" else "holes")
        for cid in sample.CID.unique():
            cases[label+"_drop_"+str(cid)] = fit(sample[sample.CID!=cid],c)
        # Omit whole 10-degree sky sectors, with RA wrapped around zero.
        sectors = ((sample.RA+5)%360//10).astype(int)
        for sector in sectors.unique():
            sub = sample[sectors!=sector]
            if len(sub)>8:
                cases[label+"_sector_"+str(sector)] = fit(sub,c)
    return pd.DataFrame.from_dict(cases,orient="index").rename_axis("case")


def blocked(sn, tracks, c):
    """Assess out-of-sector prediction in the single survey with adequate counts."""
    s = sn.join(tracks.set_index("CID"),on="CID")
    s = s[(s.holes_n>0)&(s.zHD>.023)&(s.IDSURVEY==1)]
    idx = s.index.to_numpy()
    cov = c[np.ix_(idx,idx)]
    z = s.zHD.to_numpy()
    y = s.m_b_corr.to_numpy()-25-5*np.log10((1+s.zHEL.to_numpy())*
                                            np.array([distance(x) for x in z])/.7)
    base = np.column_stack([np.ones(len(s)),np.log(z),s.holes_total,s.density10])
    full = np.column_stack([base,s.holes_long])
    out = []
    for width,offset in [(10,5),(10,0),(5,0),(5,2.5)]:
        sector = ((s.RA.to_numpy()+offset)%360//width).astype(int)
        operators = []
        for x in (base,full):
            op = np.eye(len(y))
            for k in np.unique(sector):
                train,test = sector!=k,sector==k
                factor = np.linalg.cholesky(cov[np.ix_(train,train)])
                w = np.linalg.inv(factor)
                if np.linalg.matrix_rank(x[train]) != x.shape[1]:
                    raise ValueError("Singular training design")
                op[np.ix_(test,train)] = -x[test]@np.linalg.pinv(w@x[train])@w
            operators.append(op)
        # Both operators annihilate any common null mean in the baseline span.
        if any(np.max(abs(op@base))>1e-8 for op in operators):
            raise ValueError("Invalid prediction operator")
        r0,r1 = [op@y for op in operators]
        gain = np.mean(r0**2-r1**2)
        sims = np.linalg.cholesky(cov)@np.random.default_rng(20261219).normal(size=(len(s),20000))
        null = np.mean((operators[0]@sims)**2-(operators[1]@sims)**2,axis=0)
        out.append(dict(width=width,offset=offset,n=len(y),folds=len(np.unique(sector)),
                        rmse_base=np.sqrt(np.mean(r0**2)),rmse_full=np.sqrt(np.mean(r1**2)),
                        mse_gain=gain,p_one_sided=(1+np.sum(null>=gain))/(1+len(null))))
    return pd.DataFrame(out)


\
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    parser.add_argument("--out",type=Path,default=Path("."))
    args = parser.parse_args()
    sn,c = load(args.cache)
    tracks = galaxy_controls(sn,trace(sn,spheres(args.cache)),args.cache)
    report = analyze(sn,tracks,c)
    args.out.mkdir(exist_ok=True,parents=True)
    tracks.to_csv(args.out/"trajets.csv",index=False,float_format="%.12g")
    report.to_csv(args.out/"ajustements.csv",float_format="%.12g")
    blocked(sn,tracks,c).to_csv(args.out/"prediction.csv",index=False,float_format="%.12g")
    print(report.loc[["background_reference","extended_reference"]].to_string())


if __name__=="__main__":
    main()
