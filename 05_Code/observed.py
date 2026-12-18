from datetime import datetime
import csv
import hashlib
import json
import numpy as np
from scipy.spatial import cKDTree
from sky import ROOT, temporal

DATA = ROOT/'cache/observations'


def match(ref, pos, radius):
    distances, index = cKDTree(pos).query(ref,k=2)
    back = cKDTree(ref).query(pos)[1]
    return np.where((distances[:,0]<=radius) & (distances[:,1]>2*radius)
                    & (back[index[:,0]]==np.arange(len(ref))),index[:,0],-1)


def roman(radius):
    with (DATA/'roman.csv').open(encoding='utf8') as f:
        times = {r['visit_id'][5:]:datetime.fromisoformat(r['start_utc']).timestamp()
                 for r in csv.DictReader(f) if r['filters'].startswith('F146')}
    files = sorted(DATA.glob('*.parquet.csv'))
    if len(files)!=24:
        raise ValueError('24 visits expected')
    arrays, stamps, counts = [],[],[]
    for file in files:
        stamp = file.name.split('_')[2][1:]
        stamps.append(times[stamp])
        x = np.loadtxt(file,delimiter=',',skiprows=1)
        counts.append(len(x))
        good = np.isfinite(x).all(1) & (x[:,4:]==0).all(1) & (x[:,3]>0) & (x[:,2]>20*x[:,3])
        arrays.append(x[good])
    if not np.all(np.diff(stamps)>0):
        raise ValueError('Visit order')
    def coords(x):
        return (x[:,:2]-[250.33,36.35])*[3600*np.cos(np.deg2rad(36.35)),3600]
    ref = coords(arrays[0])
    idx = np.array([match(ref,coords(x),radius) for x in arrays])
    ok = (idx>=0).all(0)
    if ok.sum()<30:
        raise ValueError('Too few matches')
    f = np.stack([x[i,2] for x,i in zip(arrays,idx[:,ok])])
    relative = f/np.median(f,axis=0)
    scale = np.median(relative,axis=1)
    corrected = relative/scale[:,None]
    mad = np.median(abs(corrected-np.median(corrected,axis=0)),axis=0)
    change = np.median(corrected[12:],axis=0)/np.median(corrected[:12],axis=0)-1
    # Permuter les visites entières conserve les dépendances entre sources.
    rng = np.random.default_rng(814)
    null = []
    for _ in range(499):
        x = corrected[rng.permutation(24)]
        null.append(np.median(abs(np.median(x[12:],axis=0)/np.median(x[:12],axis=0)-1)))
    return dict(radius_arcsec=radius,visits=len(files),detections=sum(counts),
                permuted_median=float(np.median(null)),
                permutation_p=(1+int(np.sum(np.asarray(null)>=np.median(abs(change)))))/500,
                valid_per_visit=list(map(len,arrays)),complete=int(ok.sum()),
                duration_min=(stamps[-1]-stamps[0])/60,
                cadence_sec=np.median(np.diff(stamps)),relative_scale=scale.tolist(),
                median_relative_MAD=np.median(mad),median_absolute_shift=np.median(abs(change)),
                fraction_above_2pct=float(np.mean(abs(change)>.02)))


def scan(t,y,s):
    res = temporal(t,y,s,B=1999)
    res['p8'] = min(1.,8*res['p'])
    return res


def rubin():
    raw = json.loads((DATA/'rubin.json').read_text())
    if not all(str(r['r:diaObjectId'])=='313761043604045880' for r in raw):
        raise ValueError('Object mismatch')
    seen = set()
    groups = {}
    for r in raw:
        sid = r['r:diaSourceId']
        if sid in seen:
            raise ValueError('Duplicate detection')
        seen.add(sid)
        v = [r['r:'+k] for k in ('midpointMjdTai','psfFlux','psfFluxErr','reliability')]
        if (r['r:psfFlux_flag'] is False and None not in v and np.isfinite(v).all()
                and v[2]>0 and v[3]>=.9 and v[0]<=61389.1573267083):
            groups.setdefault(r['r:band'],[]).append(v[:3])
    if set(groups)!=set('griz'):
        raise ValueError('Band selection changed')
    result = dict(raw=len(raw),bands={})
    for band, records in sorted(groups.items()):
        t,y,s = np.array(sorted(records)).T
        days = t.astype(int)
        daily = []
        for day in np.unique(days):
            mask = days==day
            daily.append([int(day),np.median(y[mask]),max(np.median(s[mask]),np.std(y[mask]))])
        # Contrôle sans hypothèse gaussienne, sous échangeabilité des jours.
        series = np.array(daily)[:,1]
        def jump(v):
            k = np.arange(5,len(v)-4)
            part = np.cumsum(v)[k-1]
            return np.max(abs(part/k-(v.sum()-part)/(len(v)-k)))
        rng = np.random.default_rng(815)
        obs = jump(series)
        hits = sum(jump(rng.permutation(series))>=obs for _ in range(1999))
        result['bands'][band] = dict(n=len(t),days=len(daily),start=t.min(),stop=t.max(),
            daily_medians=daily,day_permutation_p4=min(1.,4*(1+int(hits))/2000),
            detections=scan(t,y,s),daily=scan(*np.array(daily).T))
    return result


def observed():
    return dict(Roman=[roman(r) for r in [.15,.1,.2]],Rubin=rubin(),
                sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest()
                        for f in sorted(DATA.iterdir()) if not f.name.endswith('.parquet.csv')})


if __name__=='__main__':
    (ROOT/'06_Results/observations.json').write_text(json.dumps(observed(),indent=2,allow_nan=False)+'\n')
