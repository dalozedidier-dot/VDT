"""Extraction chronologique et validation externe groupée."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[key]='1'
import hashlib, io, re, sys, tarfile, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def digest(path, algorithm):
    with open(path,'rb') as f:
        return hashlib.file_digest(f,algorithm).hexdigest()

def windows(x,t,group,unit,fold):
    x=np.asarray(x,float)
    a=pd.DataFrame({'x':x,'time':np.asarray(t,float),'group':group,'unit':unit,'fold':fold})
    for j in range(3):
        a[f'd{j}']=a.x.diff().shift(j)
    a['path']=a[['d0','d1','d2']].abs().sum(axis=1)
    a['excess']=a.path-(a.x-a.x.shift(3)).abs()
    a['y']=a.x.shift(-1)-a.x
    return a

def kit(path):
    if digest(path,'sha256')!='5bb11e1a1d3eb5d8a13585bf32a9cfefcf34b94a488b5e0727994861f98d272e':
        raise ValueError('KIT SHA256')
    with tarfile.open(path) as t:
        b=t.extractfile(next(m for m in t if m.name.endswith('/cell_eocv2.zip'))).read()
    output=[]; counts=[]
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        for name in sorted(z.namelist()):
            k=int(re.search(r'_P(\d+)_',name)[1])
            if not 1<=k<=76:continue
            raw=pd.read_csv(z.open(name),sep=';',usecols=['cyc_condition','cyc_charged','num_cycles_checkup','timestamp_s','cap_aged_est_Ah'])
            v=raw.query('cyc_condition==2 and cyc_charged==0')
            g=v.groupby('num_cycles_checkup').median()
            g=g.reindex(range(int(g.index.min()),int(g.index.max())+1))
            a=windows(g.cap_aged_est_Ah,g.index,k,name,k%5).dropna()
            if not g.timestamp_s.dropna().is_monotonic_increasing:raise ValueError(name)
            counts.append((name,k,len(v),len(g),len(a)))
            output.append(a)
    if len(output)!=228:raise ValueError(len(output))
    return pd.concat(output,ignore_index=True),pd.DataFrame(counts,columns=['unit','group','checks','grid','used'])

def features(d):
    keys=['x','time','d0','d1','d2','path','excess']
    return d[keys].to_numpy(float)

def predict(x,y,train,test,trees=False):
    model=(HistGradientBoostingRegressor(max_iter=100,random_state=2026,early_stopping=False)
           if trees else make_pipeline(StandardScaler(),Ridge(alpha=1.)))
    return model.fit(x[train],y[train]).predict(x[test])

def scores(d):
    if d.groupby('group').fold.nunique().max()!=1:raise ValueError('overlap')
    rng=np.random.default_rng(2026)
    x=features(d); y=d.y.to_numpy()
    shuffled=x.copy()
    swap=rng.random(len(y))<.5
    shuffled[swap,3:5]=x[swap,3:5][:,::-1]
    result=d[['group','unit','fold','time','y']].copy()
    result['persistence']=0.
    for f in range(5):
        test=(d.fold==f).to_numpy(); train=~test
        if not test.any():raise ValueError('empty fold')
        for label,z in [('present',x[:,:2]),('recent',x[:,:3]),('history',x[:,:5]),('enriched',x),('trees',x[:,:5]),('swapped',shuffled)]:
            result.loc[test,label]=predict(z,y,train,test,label=='trees')
    return result

def summarize(r):
    errors=r.iloc[:,5:].sub(r.y,axis=0).abs()
    if not np.isfinite(errors).all().all():raise ValueError('nonfinite')
    g=errors.groupby([r.group,r.fold]).mean()
    g['gain']=g.history-g.enriched
    g['gain_vs_trees']=g.trees-g.enriched
    g['gain_order']=g.swapped-g.enriched
    g['n']=r.groupby(['group','fold']).size()
    folds=g.drop(columns='n').groupby(level='fold').mean()
    folds.loc['mean']=g.drop(columns='n').mean()
    boot=np.random.default_rng(2026).choice(g.gain.to_numpy(),(2000,len(g))).mean(axis=1)
    print(len(g),len(r),r.unit.nunique(),folds.round(8).to_string(),np.quantile(boot,[.025,.975]))
    return g,folds,np.quantile(boot,[.025,.975])

def save(d,c,domain,out):
    out.mkdir(exist_ok=True,parents=True)
    r=scores(d)
    g,f,ci=summarize(r)
    for k,obj in [('counts',c),('groups',g.reset_index()),('scores',f.reset_index()),('interval',pd.DataFrame([ci],columns=['low','high']))]:
        obj.to_csv(out/f'{domain}_{k}.csv',index=False,float_format='%.12g')
    return r

def events(raw,pulses,name,fold):
    raw=raw.sort_values(['track_id','t'])
    ids=raw.track_id.to_numpy()
    t=raw.t.to_numpy()
    if raw.duplicated(['track_id','t']).any():raise ValueError(name)
    x=raw.nuc_ERKKTR_intensity_mean.div(raw.img_ERKKTR_intensity_mean.replace(0,np.nan)).to_numpy()
    # Fast path for one-minute sampling. Endpoints prefer exact, then earlier ties.
    p=np.flatnonzero(np.isin(t,pulses))
    total=len(p)
    p=p[p>=4]
    p=p[(ids[p-4]==ids[p])&(t[p]-t[p-4]==4)]
    if not np.all(t==np.floor(t)):raise ValueError('grid')
    index=pd.MultiIndex.from_arrays([ids,t])
    end=np.full(len(p),-1)
    for lag in (10,9,11,8,12):
        missing=end<0
        end[missing]=index.get_indexer(pd.MultiIndex.from_arrays([ids[p[missing]],t[p[missing]]+lag]))
    valid=end>=0
    p,end=p[valid],end[valid]
    single=np.searchsorted(pulses,t[end],side='right')==np.searchsorted(pulses,t[p],side='right')
    p,end=p[single],end[single]
    a=windows(x,t,name,name,fold).iloc[p-1].copy()
    a['unit']=[name+'/'+str(k) for k in ids[p]]
    a['y']=x[end]-x[p-1]
    a=a.replace([np.inf,-np.inf],np.nan).dropna()
    return a,(name,fold,raw.track_id.nunique(),total,int(valid.sum()),len(p),len(a),a.unit.nunique())

def erk(path):
    if digest(path,'md5')!='4aef737b263424dbdb06e15f827ccad2':raise ValueError('ERK MD5')
    records=[]; counts=[]
    with zipfile.ZipFile(path) as z:
        names=sorted(n for n in z.namelist() if n.endswith('.csv'))
        for i,n in enumerate(names):
            raw=pd.read_csv(z.open(n),usecols=['track_id','time_in_minutes','is_light_pulse','nuc_ERKKTR_intensity_mean','img_ERKKTR_intensity_mean']).rename(columns={'time_in_minutes':'t'})
            if raw.groupby('t').is_light_pulse.nunique().max()!=1:raise ValueError(n)
            pulses=np.unique(raw.t[raw.is_light_pulse==1])
            a,c=events(raw,pulses,Path(n).stem,i%5)
            records.append(a);counts.append(c)
            print(i, c, flush=True)
    return pd.concat(records,ignore_index=True),pd.DataFrame(counts,columns=['group','fold','tracks','pulsed','complete','isolated','used','retained'])

if __name__=='__main__':
    domain,path,out=sys.argv[1:]
    d,c={'erk':erk,'kit':kit}[domain](Path(path))
    tmp=Path(path).parent/(domain+'_windows.csv.gz')
    d.to_csv(tmp,index=False)
    save(d,c,domain,Path(out))
