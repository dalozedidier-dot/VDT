"""Independent geometry and GLS audit. Use after sightlines.py."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from sightlines import load, spheres, distance


def audit(root, out):
    sn,c = load(root)
    t = pd.read_csv(out/"trajets.csv")
    s = sn.join(t.set_index("CID"),on="CID")
    holes = spheres(root)[0]
    tree = cKDTree(holes[:,:3])
    max_radius = holes[:,3].max()
    # Broad-phase search using balls around sampled ray points, then cross products.
    for r in s.drop_duplicates("CID").itertuples():
        a,b = np.radians([r.RA,r.DEC])
        u = np.array([np.cos(a)*np.cos(b), np.sin(a)*np.cos(b), np.sin(b)])
        grid = np.linspace(0,r.limit,int(np.ceil(r.limit/20))+1)
        ix = np.unique(np.concatenate(tree.query_ball_point(grid[:,None]*u,max_radius+11))).astype(int)
        xyz = holes[ix,:3]
        mid = xyz@u
        h2 = holes[ix,3]**2-np.sum(np.cross(xyz,u)**2,axis=1)
        half = np.sqrt(np.maximum(h2,0))
        left = np.clip(mid-half,0,r.limit)
        right = np.clip(mid+half,0,r.limit)
        ok = right>left
        events = sorted([(v,1) for v in left[ok]]+[(v,-1) for v in right[ok]],
                        key=lambda e:(e[0],-e[1]))
        depth = 0
        widths = []
        for v,change in events:
            if depth==0:
                start = v
            depth += change
            if depth==0:
                widths.append(v-start)
        np.testing.assert_allclose([len(widths),sum(widths),max(widths,default=0)],
                                   [r.holes_n,r.holes_total*r.limit,r.holes_long*r.limit],
                                   rtol=0,atol=1e-6)
    report = pd.read_csv(out/"ajustements.csv",index_col=0)
    for name,cut in [("background",.24),("extended",.023)]:
        sub = s[(s.zHD>cut)&(s.holes_n>0)]
        idx = sub.index.to_numpy()
        y = sub.m_b_corr-25-5*np.log10((1+sub.zHEL)*sub.zHD.map(distance)/.7)
        for key in ["reference","density10"]:
            x = np.column_stack([pd.get_dummies(sub.IDSURVEY,dtype=float),np.log(sub.zHD),
                                 sub.holes_total,sub.holes_long*10])
            if key=="density10":
                x = np.column_stack([x,sub.density10])
            precision = np.linalg.inv(c[np.ix_(idx,idx)])
            vcov = np.linalg.inv(x.T@precision@x)
            beta = vcov@x.T@precision@y.to_numpy()
            np.testing.assert_allclose([beta[sub.IDSURVEY.nunique()+2],
                                       np.sqrt(vcov.diagonal()[sub.IDSURVEY.nunique()+2])],
                                      report.loc[name+"_"+key,["mag_per_10pp","se"]],atol=1e-8)
    print("Verified 1543 rays and four GLS fits")
    for filename in ["trajets.csv","ajustements.csv","prediction.csv"]:
        expected = pd.read_csv(Path(__file__).resolve().parents[1]/filename)
        pd.testing.assert_frame_equal(pd.read_csv(out/filename),expected,atol=1e-9,rtol=1e-7)


if __name__=="__main__":
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
