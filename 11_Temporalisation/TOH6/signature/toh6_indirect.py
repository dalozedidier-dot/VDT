import numpy as np,pandas as pd
from pathlib import Path
from scipy.signal import savgol_filter
import toh6_reference as m
O=Path(__file__).parent;DT=.01;H=[.05,.2,.5];G=[.01,.05,.2];W=21;HALF=W//2

def sim(n,seed,inter=False,T=160,noise_seed=0):
 rng=np.random.default_rng(seed);z,x=m.init(n,rng);P=[-np.log(x)];Z=[z.copy()];jump=np.eye(2)[rng.integers(2,size=n)]*rng.choice([-.6,.6],size=(n,1))
 for k in range(T):
  if inter and k==80:z=z+jump
  xn=x*np.exp(-DT*m.rates(z));z=z+DT*m.true(z,x)+np.sqrt(2*m.D*DT)*rng.normal(size=z.shape);x=xn;P.append(-np.log(x));Z.append(z.copy())
 return np.stack(P,1),np.stack(Z,1)

def recon(rate):
 # nonlinear fit to three observed rates, positive by construction
 A=np.array([[1.,0.],[0.,1.],[-1.,-1.]])
 z=np.clip(np.log(np.maximum(rate,.04))@A@np.linalg.inv(A.T@A),-2.5,2.5)
 for _ in range(12):
  r=np.exp(z@A.T);d=r-rate;J=r[...,None]*A;g=np.einsum('...ki,...k->...i',J,d);B=np.einsum('...ki,...kj->...ij',J,J)+.03*np.eye(2);delta=np.linalg.solve(B,g[...,None])[...,0];z=np.clip(z-np.clip(delta,-.35,.35),-2.5,2.5)
 return z

def train_data(y,inter):
 # centered local linear slopes; all inputs/targets are noisy-derived
 r=savgol_filter(y,W,1,deriv=1,delta=DT,axis=1);z=recon(r);k=np.arange(HALF, y.shape[1]-HALF-10,5);k=k[(k+10+HALF<80)|(k-HALF>80)] if inter else k
 return z[:,k].reshape(-1,2),np.exp(-y[:,k]).reshape(-1,3),((z[:,k+10]-z[:,k])/.1).reshape(-1,2)

def causal(y):
 t=np.arange(W)*DT;t=t-t.mean();r=np.einsum('k,nkj->nj',t,y[:,-W:])/(t@t);return recon(r),np.exp(-y[:,-1])

def prop(z0,x0,delta,fn,D,dt,M,seed):
 n=len(z0);rng=np.random.default_rng(seed);z=np.broadcast_to(z0[:,None,:]+delta[:,None,:],(n,M,2)).copy();x=np.broadcast_to(x0[:,None,:],(n,M,3)).copy();p=np.zeros_like(x);P=[];L=[];cl=0
 for k in range(round(.5/dt)):
  dp=dt*m.rates(z);zn=z+dt*fn(z,x)+np.sqrt(2*D*dt)*rng.normal(size=z.shape);cl+=np.sum(np.abs(zn)>4.);z=np.clip(zn,-4,4);p+=dp;x*=np.exp(-dp)
  if k+1 in [round(t/dt) for t in H]:P.append(p.mean(1));L.append(m.logrates(z).mean(1))
 return np.stack(P,1),np.stack(L,1),cl

def valdata(sig):
 P,Z=sim(96,106010,T=80);rng=np.random.default_rng(106011);y=P+sig*rng.normal(size=P.shape);z,x=Z[:,-1],np.exp(-P[:,-1]);delta=np.eye(2)[rng.integers(2,size=len(z))]*rng.choice([-.25,.25],size=(len(z),1));vv,_,_=prop(z,x,delta,m.true,m.D,.01,1,106012);yfuture=vv+sig*rng.normal(size=vv.shape)-(y[:,-1]-P[:,-1])[:,None,:];return *causal(y),delta,yfuture

def score(pred,ref):return np.sqrt(np.mean((pred-ref)**2,axis=(0,2,3)))
def run(sig):
 rows=[];tunes=[];params=[];rec=[];out={};P,Z=sim(96,106020,T=80);rng=np.random.default_rng(106021);y=P+sig*rng.normal(size=P.shape);zh,xh=causal(y);z,x=Z[:,-1],np.exp(-P[:,-1]);rec.append([sig,*np.sqrt(np.mean((zh-z)**2,axis=0))]);zv,xv,dv,yv=valdata(sig)
 def branches(z,x,fn,D,dt,M,seed):
  ap=[];al=[];cl=0
  for j in range(2):
   d=np.broadcast_to(np.eye(2)[j]*.25,(len(z),2));a,b,c=prop(z,x,d,fn,D,dt,M,seed+j);e,f,g=prop(z,x,-d,fn,D,dt,M,seed+j);ap.append((a-e)/.5);al.append((b-f)/.5);cl+=c+g
  return np.stack(ap,-1),np.stack(al,-1),cl
 rp,rl,_=branches(z,x,m.true,m.D,.005,512,106030);out['oracle_p']=rp;out['oracle_l']=rl
 for inter,tag in [(False,'obs'),(True,'int')]:
  P,_=sim(512,106000,inter);yy=P+sig*np.random.default_rng(106001).normal(size=P.shape);data=train_data(yy,inter)
  for name,fit in [('partiel',m.fit_partial),('generique',m.fit_generic)]:
   f,dh,b=fit(*data);vv=[]
   for D in G:
    pred,_,cl=prop(zv,xv,dv,f,D,.01,32,106013);err=np.sqrt(np.mean((pred-yv)**2));vv.append((err,D));tunes.append([sig,tag,name,D,err,cl])
   _,D=min(vv);params.append([sig,tag,name,dh,D,str(b.tolist())]);a,b,cl=branches(zh,xh,f,D,.01,128,106040);out[tag+'_'+name+'_p']=a;out[tag+'_'+name+'_l']=b;rm=score(a,rp);rmL=score(b,rl)
   for k,h in enumerate(H):rows.append([sig,tag,name,h,rm[k],rmL[k],D,cl]);print(sig,tag,name,h,rm[k],rmL[k],D,cl,flush=True)
 for fname,arr,cols in [('indirect_reponses',rows,'sigma apprentissage modele horizon_t rmse_progression rmse_logtaux D_nuisance clips'),('indirect_validation',tunes,'sigma apprentissage modele D rmse_observee clips'),('indirect_parametres',params,'sigma apprentissage modele D_residus_naif D_validation coefficients'),('indirect_reconstruction',rec,'sigma rmse_u rmse_v')]:pd.DataFrame(arr,columns=cols.split()).to_csv(O/f'{fname}_{sig}.csv',index=False)
 np.savez_compressed(O/f'indirect_{sig}.npz',**out)
if __name__=='__main__':
 import sys;run(float(sys.argv[1]))
