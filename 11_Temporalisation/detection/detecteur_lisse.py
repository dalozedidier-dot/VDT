"""Exploratory causal window aggregation; no hidden-state labels used in fitting.
Independent train and test paths. Event matching tolerance is in reference-progression windows, not physical time.
"""
import numpy as np
import pandas as pd
from detecteur import simulate, train, predict, metrics, ci_cluster, EPS, SIGMAS
from pathlib import Path

def aggregate(I,k):
    z=np.concatenate((np.zeros((len(I),1)),np.cumsum(I,axis=1)),axis=1)
    return (z[:,k:]-z[:,:-k])/k

def event_match(pred,truth,tol):
    # Match direction as well as time, at most one prediction per true event.
    a=np.diff(pred.astype(int),axis=1); b=np.diff(truth.astype(int),axis=1)
    ntrue=np.count_nonzero(b); npr=np.count_nonzero(a); hits=0; delays=[]
    for pp,tt in zip(a,b):
        unused=set(np.flatnonzero(tt))
        for i in np.flatnonzero(pp):
            c=[j for j in unused if abs(j-i)<=tol and pp[i]==tt[j]]
            if c:
                j=min(c,key=lambda j:(abs(j-i),j)); unused.remove(j); hits+=1; delays.append(i-j)
    return ntrue,npr,hits,hits/npr if npr else np.nan,hits/ntrue if ntrue else np.nan,np.median(delays) if delays else np.nan

def main():
    tr,_,_=simulate(.1,512,20261251,.01)
    models={k:train(aggregate(tr[0],k)) for k in (1,3,5)}
    rows=[]; events=[]
    for D,seed,dt in [(.03,20261262,.01),(.1,20261263,.01),(.2,20261264,.01)]:
        I,y,comm=simulate(D,1024,seed,dt)
        for i,sig in enumerate(SIGMAS):
            for k,(g,high) in models.items():
                pred,score=predict(g,high,aggregate(I[i],k)); yy=y[i,:,k-1:]; ba,auc=metrics(pred,score,yy); lo,hi=ci_cluster(pred,yy)
                rows.append(dict(D=D,dt=dt,sigma=sig,k=k,n=len(yy),windows=yy.shape[1],balanced_accuracy=ba,ci_low=lo,ci_high=hi,AUC=auc))
                for name,truth in [('sign',yy),('hysteresis',comm[i,:,k-1:])]:
                    for tol in (0,1,2):
                        ne,npred,tp,prec,rec,delay=event_match(pred,truth,tol);events.append(dict(D=D,dt=dt,sigma=sig,k=k,truth=name,tolerance=tol,events=ne,predicted=npred,matched=tp,precision=prec,recall=rec,median_delay=delay))
        print('finished',D,flush=True)
    out=Path(__file__).parent;a=pd.DataFrame(rows);b=pd.DataFrame(events);a.to_csv(out/'classification_lissee.csv',index=False);b.to_csv(out/'transitions_tol.csv',index=False)
    print(a[(a.D==.2)].to_string(index=False)); print(b[(b.D==.2)&(b.truth=='hysteresis')&(b.tolerance==2)].to_string(index=False)); print(b[(b.D==.03)&(b.truth=='hysteresis')&(b.tolerance==2)].to_string(index=False))
if __name__=='__main__':main()
