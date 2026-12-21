import numpy as np
import pandas as pd
from sklearn.mixture import GaussianMixture
from sklearn.metrics import roc_auc_score, balanced_accuracy_score
from pathlib import Path
EPS=.2; K=16; J=.6; SIGMAS=np.array([0.,.01,.05])
def simulate(D,n,seed,dt):
    rng=np.random.default_rng(seed); readrng=np.random.default_rng(seed+99877)
    z=np.repeat([[-1.,-1.],[1.,1.]], [n//2,n-n//2],axis=0)
    for _ in range(round(20/dt)):
        z+=dt*(z-z**3+J*(z[:,::-1]-z))+np.sqrt(2*D*dt)*rng.normal(size=z.shape)
    p=np.zeros((n,3)); committed=(z.sum(1)<0).astype(np.int8)
    noise0=readrng.normal(size=(3,n,2))*SIGMAS[:,None,None]
    prev=np.zeros((3,n,2)); vals=np.full((3,n,K+1),np.nan); vals[:,:,0]=0
    labels=np.full((3,n,K+1),-1,dtype=np.int8); labels[:,:,0]=(z.sum(1)<0)
    stablelabels=labels.copy(); nxt=np.ones((3,n),int)
    for i in range(round(120/dt)):
        idx=np.flatnonzero(np.any(nxt<=K,axis=0))
        if not len(idx): break
        zz=z[idx]; pp=p[idx]; u,v=zz.T; rate=np.exp(np.column_stack([u,v,-u-v])); pn=pp+dt*rate
        x=.05*np.exp(-pp); b=zz-zz**3+J*(zz[:,::-1]-zz)+np.column_stack([x[:,0]**2-x[:,2]**2,x[:,1]**2-x[:,2]**2]); zn=zz+dt*b+np.sqrt(2*D*dt)*rng.normal(size=zz.shape)
        z[idx]=zn; p[idx]=pn; ss=zn.sum(1); committed[idx]=np.where(ss<=-1,1,np.where(ss>=1,0,committed[idx]))
        new=pn[:,[0,2]][None,:,:]+readrng.normal(size=(3,len(idx),2))*SIGMAS[:,None,None]-noise0[:,idx,:]
        for a in range(3):
            old=prev[a,idx]; cur=new[a]
            while True:
                m=(nxt[a,idx]<=K)&(cur[:,0]>=EPS*nxt[a,idx])
                if not m.any(): break
                ids=idx[m]; k=nxt[a,ids]; f=np.clip((EPS*k-old[m,0])/(cur[m,0]-old[m,0]),0,1)
                vals[a,ids,k]=old[m,1]+f*(cur[m,1]-old[m,1])
                labels[a,ids,k]=(ss[m]<0); stablelabels[a,ids,k]=committed[ids]; nxt[a,ids]+=1
            prev[a,idx]=cur
    if not np.all(nxt>K): raise RuntimeError('censored paths')
    return np.diff(vals,axis=2)/EPS,labels[:,:,1:],stablelabels[:,:,1:]
def features(I): return np.arcsinh(I).reshape(-1,1)
def train(I):
    g=GaussianMixture(n_components=2,random_state=51,n_init=5).fit(features(I)); return g,int(np.argmax(g.means_.ravel()))
def predict(g,high,I):
    score=g.predict_proba(features(I))[:,high].reshape(I.shape); return score>=.5,score
def metrics(pred,score,y): return balanced_accuracy_score(y.ravel(),pred.ravel()),roc_auc_score(y.ravel(),score.ravel())
def ci_cluster(pred,y):
    rng=np.random.default_rng(12); vals=[]
    for _ in range(500):
        q=rng.integers(len(y),size=len(y)); yy=y[q]; pp=pred[q]; vals.append(.5*((pp[yy==1]==1).mean()+(pp[yy==0]==0).mean()))
    return np.quantile(vals,[.025,.975])
def switch_metrics(pred,y):
    a=pred[:,1:]!=pred[:,:-1]; b=y[:,1:]!=y[:,:-1]; tp=(a&b).sum()
    return int(b.sum()),int(a.sum()),int(tp),tp/max(1,a.sum()),tp/max(1,b.sum())
def main():
    out=Path(__file__).parent
    tr,_,_=simulate(.1,512,20261251,.01)
    model,high=train(tr[0]); print('GMM means asinh:',model.means_.ravel(),'weights',model.weights_,flush=True)
    rows=[]; transitions=[]
    for D,seed,dt in [(.03,20261252,.01),(.1,20261253,.01),(.2,20261254,.01),(.2,20261255,.005)]:
        I,y,comm=simulate(D,1024,seed,dt)
        for i,sig in enumerate(SIGMAS):
            pred,score=predict(model,high,I[i]); ba,auc=metrics(pred,score,y[i]); lo,hi=ci_cluster(pred,y[i]); rows.append(dict(D=D,dt=dt,sigma=sig,n=1024,windows=K,balanced_accuracy=ba,ci_low=lo,ci_high=hi,AUC=auc,frac_A=y[i].mean(),median_I_A=np.median(I[i][y[i]==1]),median_I_B=np.median(I[i][y[i]==0])))
            for name,truth in [('sign',y[i]),('hysteresis',comm[i])]:
                ne,npred,tp,prec,rec=switch_metrics(pred,truth); transitions.append(dict(D=D,dt=dt,sigma=sig,truth=name,events=ne,predicted=npred,matched=tp,precision=prec,recall=rec))
        if D==.2 and dt==.01:
            pp,sc=predict(model,high,np.ones_like(I[0])); print('null BA,AUC',metrics(pp,sc,y[0]),flush=True)
        print('finished',D,dt,flush=True)
    a=pd.DataFrame(rows); b=pd.DataFrame(transitions);a.to_csv(out/'classification.csv',index=False);b.to_csv(out/'transitions.csv',index=False);print(a.to_string(index=False)); print(b.to_string(index=False))
if __name__=='__main__': main()
