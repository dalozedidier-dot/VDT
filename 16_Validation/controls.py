"""Contrôles supplémentaires. Les décisions figurent dans le rapport."""
from validation import *

def families(d):
    return np.select([d.group.str.startswith('binary'),d.group.str.startswith('min3_')],['binary','interval'],default='gap')

def stress(d,domain,out):
    labels=(families(d) if domain=='erk' else d.group.to_numpy()%5)
    x=features(d)
    y=d.y.to_numpy()
    errors=pd.DataFrame({'group':d.group,'family':labels})
    for label in sorted(set(labels)):
        sel=labels==label
        for model,k in [('recent',3),('history',5),('enriched',7),('trees',5)]:
            pred=predict(x[:,:k],y,~sel,sel,model=='trees')
            errors.loc[sel,model]=np.abs(pred-y[sel])
    g=errors.groupby(['family','group']).mean()
    g['gain']=g.history-g.enriched
    g.to_csv(out/f'{domain}_stress_groups.csv')
    print(g.groupby(level=0).mean())

def null(out):
    rows=[]
    for seed in range(50):
        rng=np.random.default_rng(seed)
        x=rng.normal(size=(500,4))
        d=np.diff(x,axis=1)[:,::-1]
        path=np.abs(d).sum(axis=1)
        z=np.column_stack([x[:,-1],rng.uniform(size=500),d,path,path-np.abs(d.sum(axis=1))])
        y=rng.normal(size=500)-x[:,-1]
        test=np.arange(500)>=400
        errs=[np.mean(abs(y[test]-predict(z[:,:k],y,~test,test))) for k in (2,5,7)]
        rows.append([seed,*errs,errs[1]-errs[2]])
    a=pd.DataFrame(rows,columns=['seed','present','history','enriched','gain'])
    a.to_csv(out/'null.csv',index=False)
    print(a.gain.mean(),(a.gain>0).sum())

if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    null(out)
    stress(pd.read_csv(root/'erk_windows.csv.gz'),'erk',out)
