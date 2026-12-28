"""Contrôles exploratoires du codage non linéaire et du poids des trajectoires."""
from controls import *

def ablate(d,domain,out):
    x=features(d)
    y=d.y.to_numpy()
    errors=d[['group','unit']].copy()
    for f in range(5):
        test=(d.fold==f).to_numpy()
        if not test.any():raise ValueError(f)
        # Ridge reçoit une base non linéaire alternative sans indicateur VDT.
        alt=np.column_stack([x[:,:5],np.abs(x[:,2:5]),x[:,2:5]**2])
        for key,z in [('history',x[:,:5]),('path_only',x[:,:6]),('enriched',x),('alternative',alt),('trees',x[:,:5]),('trees_plus',x)]:
            errors.loc[test,key]=np.abs(predict(z,y,~test,test,key.startswith('trees'))-y[test])
    for unit,groups in [('window',errors.groupby('group').mean(numeric_only=True)),
                        ('track',errors.groupby(['group','unit']).mean().groupby(level=0).mean())]:
        groups['ridge_gain']=groups.history-groups.enriched
        groups['tree_gain']=groups.trees-groups.trees_plus
        groups.to_csv(out/f'{domain}_{unit}_control.csv')
        print(domain,unit,groups.mean(),flush=True)
if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    ablate(kit(root/'cells')[0],'kit',out)
    ablate(pd.read_csv(root/'erk_windows.csv.gz'),'erk',out)
