import numpy as np
import csv
from pathlib import Path
N=160; P=192; K=60; H=.05; J=.6

def propagate(z,p,s,D,h,rng):
 u,v=z[...,0],z[...,1]; inv=np.exp(-u); x1=.05*np.exp(-s); x2=.05*np.exp(-p[...,0]); x3=.05*np.exp(-p[...,1]); b=z-z**3+J*(z[...,::-1]-z)+np.stack([x1*x1-x3*x3,x2*x2-x3*x3],axis=-1)
 return z+h*inv[...,None]*b+np.sqrt(2*D*h*inv)[...,None]*rng.normal(size=z.shape),p+h*np.exp(np.stack([v-u,-2*u-v],axis=-1))
def truth(D,seed):
 rng=np.random.default_rng(seed); z=np.repeat([[-1.,-1.],[1.,1.]],N//2,axis=0)
 for _ in range(2000): z+=.01*(z-z**3+J*(z[:,::-1]-z))+np.sqrt(2*D*.01)*rng.normal(size=z.shape)
 p=np.zeros((N,2)); zs=[z.copy()]; ps=[p.copy()]
 for k in range(K):
  for i in range(10): z,p=propagate(z,p,k*H+i*.005,D,.005,rng)
  zs.append(z.copy()); ps.append(p.copy())
 return np.stack(zs,axis=1),np.stack(ps,axis=1)
def filter_run(y,D,sigma,seed,ch):
 rng=np.random.default_rng(seed); z=rng.choice([-1.,1.],size=(N,P,1))*np.ones((N,P,2))+rng.normal(0,.35,size=(N,P,2)); p=np.zeros_like(z); estimates=[]; probs=[]; forecasts=[]; ess=[]
 for k in range(K):
  for i in range(5): z,p=propagate(z,p,k*H+i*.01,D,.01,rng)
  err=(p[:,:,ch]-y[:,k+1,:][:,None,ch])/sigma; logw=-.5*np.sum(err*err,axis=-1); logw-=logw.max(1,keepdims=True); w=np.exp(logw); w/=w.sum(1,keepdims=True)
  estimates.append(np.sum(z*w[...,None],axis=1)); probs.append(np.sum(w*(z.sum(-1)>0),axis=1)); ess.append(np.mean(1/np.sum(w*w,axis=1)))
  c=np.cumsum(w,axis=1); c[:,-1]=1; positions=(rng.random((N,1))+np.arange(P)[None,:])/P; idx=np.stack([np.searchsorted(c[i],positions[i]) for i in range(N)]); z=z[np.arange(N)[:,None],idx]; p=p[np.arange(N)[:,None],idx]
  if k<K-1:
   zz=z.copy(); pp=p.copy()
   for i in range(5): zz,pp=propagate(zz,pp,(k+1)*H+i*.01,D,.01,rng)
   forecasts.append(np.mean(pp-p,axis=1))
 return np.stack(estimates,axis=1),np.stack(probs,axis=1),np.stack(forecasts,axis=1),float(np.mean(ess))
def events(a):
 out=[]
 for i,row in enumerate(a):
  mode=0
  for k,r in enumerate(row):
   if r==0: continue
   if mode and mode!=r: out.append((i,k,int(r)))
   mode=r
 return out
def match(real,pred,tol=2):
 by={}
 for i,k,r in real: by.setdefault((i,r),[]).append(k)
 hits=0; delays=[]
 for i,k,r in pred:
  l=by.get((i,r),[]); opts=[(abs(k-v),j,v) for j,v in enumerate(l) if abs(k-v)<=tol]
  if opts:
   _,j,v=min(opts);l.pop(j);hits+=1;delays.append(k-v)
 return hits,len(real),len(pred),np.mean(delays) if delays else np.nan
def metrics(z,p,y,D,sigma,seed,ch):
 est,pr,forecast,ess=filter_run(y,D,sigma,seed,ch); zz=z[:,1:]; sl=slice(5,None); label=zz.sum(-1)>0; pred=pr>.5; bal=.5*(np.mean(pred[:,sl][label[:,sl]])+np.mean(~pred[:,sl][~label[:,sl]])); rm=np.sqrt(np.mean((est[:,sl]-zz[:,sl])**2,axis=(0,1))); bias=np.mean(est[:,sl]-zz[:,sl],axis=(0,1))
 real=events(np.where(zz[:,sl].sum(-1)>1,1,np.where(zz[:,sl].sum(-1)<-1,-1,0))); det=events(np.where(pr[:,sl]>.9,1,np.where(pr[:,sl]<.1,-1,0))); hit,nr,npred,delay=match(real,det)
 future=np.diff(p,axis=1)[:,1:]; base=np.maximum(np.diff(y,axis=1)[:,:-1],0); f_err=np.sqrt(np.mean((forecast[:,5:]-future[:,5:])**2,axis=(0,1))); b_err=np.sqrt(np.mean((base[:,5:]-future[:,5:])**2,axis=(0,1)))
 return [D,sigma,len(ch)+1,N,P,bal,*rm,*bias,ess,hit,nr,npred,hit/nr if nr else np.nan,hit/npred if npred else np.nan,delay,*f_err,*b_err]
def main():
 rows=[]
 for i,D in enumerate([.1,.2]):
  z,p=truth(D,202612210+i)
  for j,sigma in enumerate([.01,.05]):
   rng=np.random.default_rng(202612220+i*10+j); y=p+rng.normal(0,sigma,size=p.shape)
   for ch in [[1],[0,1]]:
    r=metrics(z,p,y,D,sigma,202612230+i*10+j,ch); rows.append(r); print(r,flush=True)
 header='D sigma observables N particles balanced_accuracy rmse_u rmse_v bias_u bias_v mean_ess matched reference_events predicted_events recall precision mean_delay_windows forecast_rmse_p2 forecast_rmse_p3 persistence_rmse_p2 persistence_rmse_p3'.split()
 with Path(__file__).with_name('resultats.csv').open('w') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
if __name__=='__main__':main()
