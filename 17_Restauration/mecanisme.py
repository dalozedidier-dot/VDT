"""Contrôle du système 12B de Kriukov et al. Unités internes µM et seconde."""
from pathlib import Path
from math import exp
import numpy as np
import pandas as pd
from scipy.optimize import root
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

BASE=Path(__file__).resolve().parents[1]/'15_Enzymes'

def species(v):
    c,n,l,g,x,s=v
    a,b=.000040*c,.008*n
    u,w,z=.0063*c,.110*n,.750*l
    return (c,n,l,x,g,s,a*g,u*g,a*u*g,a*w*g,a*z*g,b*u*g,
            .00012*c*x,b*g,w*g,b*w*g,b*z*g,.012*n*x,z*g,.00075*l*x,1000*x*s)

def totals(p):
    # Indices MATLAB à partir de 1. Conserver les coefficients du fichier 12B.
    q=(0,)+p
    return (q[1]+q[7]+q[8]+q[9]+2*q[10]+q[11]+q[12]+q[13],
            q[2]+q[14]+2*q[16]+q[12]+q[17]+q[15]+q[10]+q[18],
            q[3]+q[17]+q[11]+q[19]+q[20],
            sum(q[i] for i in [5,7,8,9,10,11,12,14,15,16,17,19]),
            q[4]+q[13]+q[18]+q[20]+q[21],q[6]+q[21])

def equilibrium(t,guess=None):
    def residual(v):
        return np.subtract(totals(species(v)),t)
    sol=root(residual,t if guess is None else guess,tol=1e-11)
    free=np.maximum(sol.x,0)
    if not np.all(np.isfinite(free)) or np.max(np.abs(residual(free)))>1e-8:
        raise ValueError((t,sol.message))
    return free,species(free)

def reaction(y):
    g,c,n,l=y
    a,b,d=g*c*20e-6,g*n*180e-6,g*l*400e-6
    return np.array([-a-b-d,a,b,d])

def one(t,p,inflow,rt,parts=1):
    if rt<=0 or parts<1:raise ValueError('duration')
    passive=p[11]+p[13]+p[15]+p[16]
    y=np.array([t[3]-passive,p[12],p[17],p[19]])
    # Dilution exacte, intégration RK4 du terme catalytique en temps transformé.
    k=1/(60*rt)
    e=exp(-k)
    h=(1-e)/k/parts
    for _ in range(parts):
        a=reaction(y)
        b=reaction(y+a*h/2)
        c=reaction(y+b*h/2)
        d=reaction(y+c*h)
        y=y+(a+2*b+2*c+d)*h/6
    result=e*np.array(t)+(1-e)*np.array(inflow)
    gain=e*(t[3]-passive-y[0])
    result[3]-=gain
    result[4]+=gain
    return result

def curves(data,parts=1):
    records=[]
    for label,series in data.groupby('serie',sort=False):
        t=np.array([0.,0.,0.,100.,1.,0.])
        guess=t.copy()
        for row in series.itertuples():
            start=t.copy()
            trace=[]
            for _ in range(int(row.duree*60)):
                guess,p=equilibrium(t,guess)
                trace.append(t[4])
                t=one(t,p,[0,row.Nd*1000,0,100,1,0],row.rt,parts)
            records.append((label,row.palier,start[1],start[4],np.mean(trace[-300:]),row.cinetique,t[3]+t[4]-101))
    return pd.DataFrame(records,columns=['serie','palier','n0','x0','full','reduced','balance_error'])

def validate(d):
    rows=[]
    for level in [15,20,25,30]:
        for label in d.serie.unique():
            a=d[d.serie!=label]
            b=d[d.serie==label]
            losses=[]
            for key in ['reduced','full']:
                cols=[key,'n0','x0','Nd','duree']
                for extra in [[],['couverture']]:
                    x=cols+extra
                    model=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=500))
                    model.fit(a[x],a.Tr>=level)
                    pred=model.predict_proba(b[x])[:,1]
                    losses.append(np.mean((pred-(b.Tr>=level).astype(float))**2))
            rows.append((level,label,len(a),len(b),*losses,losses[2]-losses[3]))
    return pd.DataFrame(rows,columns=['threshold','test','ntrain','ntest','reduced','reduced_plus','full','full_plus','gain'])

def main():
    a=pd.read_csv(BASE/'previsions.csv').query('variante==0')
    b=curves(a)
    b['delta']=b.full-b.reduced
    b.to_csv('trajectoires.csv',index=False)
    d=a.merge(b,on=['serie','palier'],validate='one_to_one')
    scores=validate(d[d.retenu])
    scores.to_csv('brier.csv',index=False)
    print(b.delta.abs().max(),b.balance_error.abs().max(),scores.groupby('threshold').gain.mean())
if __name__=='__main__':main()
