"""Extraction des six acquisitions de la seconde archive, sans ajustement local."""
from validation import *
import yaml

def extract(z,meta,n,stream,out):
    info=yaml.safe_load(z.read(meta))
    if info['seconds_per_timepoint']!=60:raise ValueError(meta)
    pulses=np.array(info['pulses'])/60
    if not np.all(np.diff(pulses)>0):raise ValueError('pulse order')
    folder=info['experiment']
    raw=pd.read_csv(stream,compression='gzip',usecols=['track_id','time_in_seconds','nuc_ERKKTR_intensity_mean','img_ERKKTR_intensity_mean'])
    raw['t']=raw.time_in_seconds/60
    name=folder+'/'+Path(n).name
    a,c=events(raw,pulses,name,-1)
    out.mkdir(exist_ok=True,parents=True)
    label=folder+'_'+Path(n).stem
    a.to_csv(out/(label+'.csv.gz'),index=False)
    pd.DataFrame([c],columns=['group','fold','tracks','pulsed','complete','isolated','used','retained']).to_csv(out/(label+'.txt'),index=False)
    print(c,flush=True)

def members(z):
    for meta in sorted(n for n in z.namelist() if n.endswith('/metadata.yaml')):
        for well in yaml.safe_load(z.read(meta))['wells']:
            yield meta,meta.rsplit('/',1)[0]+'/'+well['path_tracks']

def process(path,out):
    if digest(path,'md5')!='7bc501d2a9d5597c1fcb2e4c155337ac':raise ValueError('ERK2 MD5')
    with zipfile.ZipFile(path) as z:
        for meta,n in members(z):
            with z.open(n) as stream:extract(z,meta,n,stream,out)

def transfer(train,cache,out):
    a=pd.read_csv(train)
    obs=sorted(cache.glob('*.csv.gz'))
    if len(obs)!=48:raise ValueError(len(obs))
    b=pd.concat([pd.read_csv(x) for x in obs],ignore_index=True)
    c=pd.concat([pd.read_csv(x) for x in sorted(cache.glob('*.txt'))])
    if len(c)!=48 or len(b)!=c.used.sum() or c.group.nunique()!=48:raise ValueError('wells')
    c.to_csv(out/'transfer_counts.csv',index=False)
    x=np.vstack([features(a),features(b)])
    y=np.r_[a.y,b.y]
    mask=np.arange(len(y))<len(a)
    err=pd.DataFrame({'persistence':b.y.abs()})
    for key,k in [('present',2),('recent',3),('history',5),('enriched',7),('trees',5)]:
        err[key]=np.abs(predict(x[:,:k],y,mask,~mask,key=='trees')-b.y.to_numpy())
    wells=err.groupby(b.group).mean()
    wells['gain']=wells.history-wells.enriched
    wells.to_csv(out/'transfer_wells.csv')
    dates=wells.groupby(wells.index.str.split('/').str[0]).mean()
    dates.loc['mean']=dates.mean()
    print(dates)
    dates.to_csv(out/'transfer_dates.csv')

if __name__=='__main__':
    root=Path(sys.argv[1])
    process(root/'15282876.zip',root/'transfer')
    transfer(root/'erk_windows.csv.gz',root/'transfer',Path(sys.argv[2]))
