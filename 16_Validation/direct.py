"""Contrôle algébrique indépendant des deux régressions sur les fenêtres extraites."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import numpy as np
import pandas as pd
import sys

def direct(data,domain,ref):
    cols=['x','time','d0','d1','d2']
    x=data[cols].to_numpy(dtype=float)
    path=np.abs(x[:,2:]).sum(axis=1)
    excess=path-np.abs(x[:,2:].sum(axis=1))
    np.testing.assert_allclose(data.path,path,atol=1e-12)
    np.testing.assert_allclose(data.excess,excess,atol=1e-12)
    x=np.column_stack([x,path,excess])
    y=data.y.to_numpy()
    a=data[['group','fold']].copy()
    for f in range(5):
        test=(a.fold==f).to_numpy()
        if set(a.group[test])&set(a.group[~test]):raise ValueError('overlap')
        train=x[~test]
        mean=train.mean(axis=0)
        scale=train.std(axis=0)
        scale[scale==0]=1
        z=(x-mean)/scale
        base=y[~test].mean()
        for k,key in [(5,'history'),(7,'enriched')]:
            t=z[~test,:k]
            beta=np.linalg.solve(t.T@t+np.eye(k),t.T@(y[~test]-base))
            a.loc[test,key]=np.abs(y[test]-base-z[test,:k]@beta)
    b=a.groupby(['group','fold']).mean()
    target=pd.read_csv(ref/f'{domain}_groups.csv').set_index(['group','fold'])
    e=(b-target[b.columns]).abs()
    np.testing.assert_allclose(b,target[b.columns],rtol=1e-8,atol=1e-10)
    print(domain,len(b),e.max().max(),flush=True)
if __name__=='__main__':
    cache,ref=map(Path,sys.argv[1:])
    for name in ['kit','erk']:
        direct(pd.read_csv(cache/f'{name}_windows.csv.gz'),name,ref)
