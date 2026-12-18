"""Tests H1-H7 sur tableaux statistiques anonymisés ou simulés."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SCHEMA = {
    'H1':'growth history lag',
    'H2':'state environment resource ancestry trace placebo y',
    'H3':'baseline regime deficit later_loss',
    'H4':'verified controls randomized treated reference',
    'H5':'previous current forcing next',
    'H6':'state environment resource ancestry trace cp mean placebo y',
    'H7':'state environment resource ancestry trace cp updated lost renewed t_measure t_start y'
}


def interval(values, margin=.01, seed=802):
    v = np.asarray(values,float)
    if v.ndim!=1 or len(v)<30 or not np.isfinite(v).all() or not margin>0:
        raise ValueError('Contrast requires at least 30 independent units')
    rng = np.random.default_rng(seed)
    means = [rng.choice(v,(50,len(v))).mean(1) for _ in range(40)]
    lo,hi = np.quantile(np.concatenate(means),[.025,.975])
    return dict(estimate=v.mean(),lo=lo,hi=hi,margin=margin,
                position='above' if lo>margin else 'below' if hi<margin else 'uncertain')


def evaluate(h,rows):
    fields = SCHEMA[h].split()
    if not rows or len(set(r['unit'] for r in rows))!=len(rows) or any(not r['unit'].strip() for r in rows):
        raise ValueError('One row per independent unit')
    d = {k:np.array([float(r[k]) for r in rows]) for k in fields}
    if not all(np.isfinite(v).all() for v in d.values()):
        raise ValueError('Missing data')
    for key in set(fields)&{'y','regime','verified','controls','randomized','lost','renewed'}:
        if not np.isin(d[key],[0,1]).all():
            raise ValueError(key)
    for key in set(fields)&{'cp','mean'}:
        if np.any((d[key]<0)|(d[key]>1)):
            raise ValueError(key)
    if h=='H4':
        if not all(d[k].all() for k in ['verified','controls','randomized']):
            return dict(status='indeterminate',reason='design')
        result = interval(d['treated']-d['reference'],.1)
        result['equivalent'] = bool(-.1<result['lo'] and result['hi']<.1)
        return result
    split = np.array([r['split'] for r in rows])
    train,test = split=='dev',split=='test'
    if not (train|test).all() or min(train.sum(),test.sum())<30:
        raise ValueError('Invalid split')
    if h in ['H1','H6','H7']:
        a,b = [{r['challenge'] for r in rows if r['split']==s} for s in ['dev','test']]
        if a&b or '' in a|b:
            raise ValueError('Challenge leakage')
    def err(target,columns):
        X = np.column_stack([d[k] for k in columns.split()])
        y = d[target]
        logistic = target=='y'
        model = make_pipeline(StandardScaler(),LogisticRegression() if logistic else LinearRegression())
        model.fit(X[train],y[train])
        prediction = model.predict_proba(X[test])[:,1] if logistic else model.predict(X[test])
        return (prediction-y[test])**2

    def gain(target,base,extra):
        return interval(err(target,base)-err(target,base+' '+extra))

    base = 'state environment resource ancestry'
    if h=='H1':
        if (d['lag']<0).any():
            raise ValueError('Negative lag')
        return gain('lag','growth','history')
    if h=='H2':
        return dict(trace=gain('y',base,'trace'),control=gain('y',base,'placebo'))
    if h=='H3':
        if len(set(d['regime'][train]))<2 or len(set(d['regime'][test]))<2:
            raise ValueError('Missing regime')
        return dict(regime=gain('deficit','baseline','regime'),
                    deficit=gain('later_loss','baseline regime','deficit'))
    if h=='H5':
        d['cube'] = d['current']**3
        full = err('next','current previous forcing cube')
        return {key:interval(err('next',cols)-full) for key,cols in
                [('relaxation','current'),('forcing','current forcing'),
                 ('memory','current previous forcing')]}
    base += ' trace'
    if h=='H6':
        improved = err('y',base+' cp')
        return {name:interval(err('y',base+addon)-improved)
                for name,addon in [('M3',''),('mean',' mean'),('placebo',' placebo')]}
    if (d['t_measure']>=d['t_start']).any() or (d['renewed']>d['lost']).any():
        raise ValueError('Invalid renewal or timing')
    return gain('y',base+' cp updated lost','renewed')


def synthetic(signal=True,seed=810):
    rng = np.random.default_rng(seed)
    n = 1200
    data = {k:rng.normal(size=n) for k in 'growth history state environment resource ancestry trace baseline previous current forcing updated placebo'.split()}
    d = data
    d['regime'],d['lost'] = rng.binomial(1,.5,(2,n))
    d['renewed'] = d['lost']*rng.binomial(1,.5,n)
    panel = rng.uniform(size=(n,8))
    d['cp'],d['mean'] = (panel>=.75).mean(1),panel.mean(1)
    d['lag'] = np.maximum(0,6-d['growth']+signal*d['history']+rng.normal(size=n))
    d['deficit'] = d['baseline']+signal*d['regime']+rng.normal(size=n)
    d['later_loss'] = d['baseline']+signal*d['deficit']+rng.normal(size=n)
    d['reference'] = rng.normal(size=n)
    d['treated'] = d['reference']+signal*.3+rng.normal(0,.3,n)
    d['next'] = .6*d['current']+.4*d['forcing']-.12*signal*d['current']**3+rng.normal(0,.2,n)
    for k in ['verified','controls','randomized','t_measure']:
        d[k] = np.ones(n)
    d['t_start'] = np.full(n,2)
    result = {}
    for h,fields in SCHEMA.items():
        term = {'H2':d['trace'],'H6':8*(d['cp']-.25),'H7':2*d['renewed']-d['lost']}.get(h,0)
        score = .4*d['state']+signal*term
        d['y'] = rng.binomial(1,1/(1+np.exp(-score)))
        rows = [dict(unit=str(i),split='dev' if i<800 else 'test',
                     challenge='early' if i<800 else 'reserved',
                     **{k:d[k][i] for k in fields.split()}) for i in range(n)]
        result[h] = evaluate(h,rows)
    return result


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--hypothesis',choices=SCHEMA)
    p.add_argument('--csv',type=Path)
    args = p.parse_args()
    if bool(args.csv)!=bool(args.hypothesis):
        p.error('Provide both --hypothesis and --csv')
    if args.csv:
        with args.csv.open(encoding='utf-8-sig',newline='') as f:
            report = dict(source='external',hypothesis=args.hypothesis,
                          result=evaluate(args.hypothesis,list(csv.DictReader(f))))
    else:
        report = dict(source='synthetic',signal=synthetic(),null=synthetic(False))
    print(json.dumps(report,indent=2,allow_nan=False))
