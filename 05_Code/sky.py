import csv
import json
import hashlib
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
FIELDS = dict(gaia="source_id ra dec pmra pmdec phot_g_mean_mag",
              desi="targetid mean_fiber_ra mean_fiber_dec z",
              eu="object_id right_ascension declination position_angle ellipticity")


def download(folder):
    folder.mkdir(exist_ok=True, parents=True)
    for key, (url, query) in json.loads((ROOT/'04_Real_Data/queries.json').read_text()).items():
        params = urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=query))
        with urlopen(url+'?'+params, timeout=180) as response:
            data = response.read()
        if data.splitlines()[0].decode().split(',') != FIELDS['gaia' if key=='gaia3' else key].split():
            raise ValueError(key)
        (folder/(key+'.csv')).write_bytes(data)


def spatial(key, file, seed=805, B=999):
    with file.open(encoding='utf-8-sig', newline='') as f:
        rows = csv.reader(f)
        if next(rows) != FIELDS['gaia' if key=='gaia3' else key].split():
            raise ValueError('Colonnes')
        raw = sorted(rows)
    # Identifiants conservés en texte. Départage déterministe des doublons.
    unique = {r[0]:r[1:] for r in raw}
    x = np.asarray(list(unique.values()), float)
    if len(x)<30 or not np.isfinite(x).all() or '' in unique:
        raise ValueError('Catalogue incomplet')
    ra, dec = np.deg2rad(x[:,:2].T)
    xyz = np.column_stack([np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)])
    if len(np.unique(xyz,axis=0)) != len(x):
        raise ValueError('Positions identiques')
    nbr = cKDTree(xyz).query(xyz,k=2)[1][:,1]
    vals = x[:,2:4] if key=='gaia' else x[:,2:3]
    def score(v):
        diff = v-v[nbr]
        if key=='eu':
            return np.cos(2*np.deg2rad(diff)).mean()
        return -np.median(np.linalg.norm(diff,axis=1))
    obs = score(vals)
    result = dict(rows=len(raw), n=len(x), observed=obs, seed=seed, permutations=B,
                  sha256=hashlib.sha256(file.read_bytes()).hexdigest())
    rng = np.random.default_rng(seed)
    groups = (ra>np.median(ra)).astype(int) + 2*(dec>np.median(dec))
    if key=='gaia':
        groups += 4*(x[:,4]>np.median(x[:,4]))
    for mode, labels in [('global',np.zeros(len(x))), ('local',groups)]:
        blocks = [np.where(labels==i)[0] for i in np.unique(labels)]
        perm = vals.copy()
        null = []
        for _ in range(B):
            for idx in blocks:
                perm[idx] = vals[rng.permutation(idx)]
            null.append(score(perm))
        p = (1+int(np.sum(np.asarray(null)>=obs)))/(B+1)
        result[mode] = dict(null_mean=np.mean(null), p=p, bonferroni=min(1.,8*p))
    return result


def temporal(t, flux, sigma, seed=806, B=999):
    # Une seule bande et un seul objet, dates en jours.
    t, flux, sigma = map(lambda v: np.asarray(v,float), (t,flux,sigma))
    if (t.ndim!=1 or len(t)<12 or not np.isfinite([t,flux,sigma]).all()
            or np.any(np.diff(t)<=0) or np.any(sigma<=0)):
        raise ValueError('Série invalide')
    w = sigma**-2
    W = w.cumsum()[:-1]
    right = w.sum()-W
    def scan(f):
        left = (w*f).cumsum()[:-1]
        z = (left/W - ((w*f).sum()-left)/right)/np.sqrt(1/W+1/right)
        return abs(z[4:-4])
    z = scan(flux)
    rng = np.random.default_rng(seed)
    hits = sum(scan(rng.normal(size=len(t))*sigma).max()>=z.max() for _ in range(B))
    return dict(first_after=t[z.argmax()+5], peak=z.max(), p=(1+int(hits))/(B+1))


def paired(file):
    with file.open(encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    out = {}
    for survey in ['Roman','Rubin']:
        sub = [r for r in rows if r['survey']==survey]
        if len({(r['object_id'],r['band']) for r in sub})!=1:
            raise ValueError('Une cible et une bande par instrument')
        out[survey] = temporal(*[[r[k] for r in sub] for k in ('mjd','flux','sigma')])
    return out

