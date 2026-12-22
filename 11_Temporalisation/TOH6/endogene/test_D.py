import sys
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import logsumexp
O=Path(__file__).parent
sys.path.insert(0,str(O/'sources' if (O/'sources').is_dir() else O.parent/'temporalisation_TOH5'))
import pilote as p
N=64; P=1536; K=72; H=.05; G=np.array([.05,.2,.35]); M=P//3

def truth(D,seed):
 r=np.random.default_rng(seed); z=p.init((N,),r); x=np.zeros_like(z); out=[x.copy()]
 for k in range(K):
  for i in range(5): z,x=p.step(z,x,k*H+i*.01,D,r)
  out.append(x.copy())
 return np.stack(out,1)

def filt(y,sigma,seed):
 n=len(y);r=np.random.default_rng(seed);z=p.init((n,3,M),r);x=np.zeros_like(z);lp=np.full((n,3),-np.log(3));out=[]
 for k in range(K):
  for i in range(5):z,x=p.step(z,x,k*H+i*.01,G[None,:,None],r)
  lw=-.5*np.sum(((x-y[:,k+1,None,None,:])/sigma)**2,-1);ln=logsumexp(lw,axis=-1); w=np.exp(lw-ln[...,None]);lp+=ln-np.log(M);lp-=logsumexp(lp,axis=1,keepdims=True)
  if k+1 in [6,24,72]:out.append(np.exp(lp.copy()))
  idx=p.base.resample(w.reshape(n*3,M),r).reshape(n,3,M);z=np.take_along_axis(z,idx[...,None],2);x=np.take_along_axis(x,idx[...,None],2)
 return np.stack(out,1)

def main():
 rows=pd.read_csv(O/"D_sigma.csv").values.tolist() if (O/"D_sigma.csv").exists() else []
 for D in [.05,.2]:
  x=truth(D,101001+int(D*100)); noise=np.random.default_rng(101002).normal(size=x.shape)
  conditions=[(.01,.01),(.05,.05),(.1,.1),(.01,.05),(.1,.05)] if D==.05 else [(.05,.05)]
  for sig,assumed in conditions:
   for seed in range(2 if D==.05 else 1):
    if any(row[:4]==[D,sig,assumed,seed] for row in rows): continue
    probs=np.concatenate([filt((x+sig*noise)[j:j+16],assumed,101010+seed*100+j) for j in range(0,N,16)])
    for i,k in enumerate([6,24,72]):
     pr=probs[:,i];m=pr@G;mass=pr[:,np.where(G==D)[0][0]];rows.append([D,sig,assumed,seed,k*H,m.mean(),np.sqrt(np.mean((m-D)**2)),mass.mean(),np.mean(G[pr.argmax(1)]==D)])
    print(rows[-3:],flush=True);pd.DataFrame(rows,columns='D sigma sigma_filtre seed horizon D_moyen RMSE masse_vraie MAP_correct'.split()).to_csv(O/'D_sigma.csv',index=False)
if __name__=='__main__':main()
