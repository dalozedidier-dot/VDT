import os,sys,time
from pathlib import Path
import numpy as np,pandas as pd
from scipy.signal import savgol_filter
from scipy.special import logsumexp
from sklearn.mixture import GaussianMixture
import pilote as p
import controles as c
O=Path(__file__).parent
OLD=Path(os.environ.get('TOH5_REFERENCE',str(O.parent/'temporalisation_TOH5_controles')))
P=1536

def fit(y,k):
 a=np.clip(np.log(np.maximum(savgol_filter(y,7,2,deriv=1,delta=p.H,axis=1),.04)),-5,5)
 model=GaussianMixture(k,reg_covar=.015,n_init=3,random_state=73).fit(np.concatenate([a[:,:-1],a[:,1:]],axis=-1).reshape(-1,4))
 prior=GaussianMixture(k,reg_covar=.03,n_init=3,random_state=74).fit(a[:,0]);return model,prior

def prepare(model):
 mu=model.means_;cov=model.covariances_;A=cov[:,:2,:2];B=cov[:,2:,:2];C=cov[:,2:,2:];inv=np.linalg.inv(A);M=B@inv;R=C-M@B.transpose(0,2,1);R=(R+R.transpose(0,2,1))*.5
 return mu,inv,M,np.linalg.cholesky(R+np.eye(2)*1e-8),np.log(model.weights_)-.5*np.linalg.slogdet(A)[1]

def evolve(z,params,q,rng):
 mu,inv,M,L,lw=params;ds=z[...,None,:]-mu[:,:2];logp=lw-.5*np.sum(np.einsum('...ki,kij->...kj',ds,inv)*ds,axis=-1);w=np.exp(logp-logsumexp(logp,axis=-1,keepdims=True));k=np.minimum((rng.random(z.shape[:-1])[...,None]>np.cumsum(w,axis=-1)).sum(-1),len(mu)-1)
 d=z-mu[k,:2];mean=mu[k,2:]+np.einsum('...ij,...j->...i',M[k],d);zz=mean+np.sqrt(q)*np.einsum('...ij,...j->...i',L[k],rng.normal(size=z.shape));return np.clip(zz,-7,7)

def filter_generic(y,model,q,seed,P):
 r=np.random.default_rng(seed);n=len(y);g,prior=model;pars=prepare(g);k=r.choice(prior.n_components,(n,P),p=prior.weights_);z=prior.means_[k]+np.einsum('...ij,...j->...i',np.linalg.cholesky(prior.covariances_)[k],r.normal(size=(n,P,2)));x=np.zeros_like(z);pred=[]
 for i in range(1,p.K):
  x+=p.H*np.exp(np.clip(z,-7,7));lw=-.5*np.sum(((x-y[:,i,None,:])/.05)**2,-1);w=np.exp(lw-logsumexp(lw,axis=1,keepdims=True));ix=p.base.resample(w,r);z=z[np.arange(n)[:,None],ix];x=x[np.arange(n)[:,None],ix];z=evolve(z,pars,q,r);pred.append((x+p.H*np.exp(z)).mean(1))
 return np.stack(pred,1)

def train():
 _,t,_=p.truth(192,71000,.05);_,v,_=p.truth(96,71001,.05);yt=p.obs(t,.05,71002);yv=p.obs(v,.05,71003);rows=[];models={}
 for k in (2,4):
  model=fit(yt,k);models[k]=model
  for q in (.5,1.,2.):
   start=time.perf_counter();f=filter_generic(yv,model,q,71004,384);rm=np.sqrt(p.err(f,yv).mean(0));rows.append([k,q,*rm,time.perf_counter()-start]);print('tune',rows[-1],flush=True)
 a=pd.DataFrame(rows,columns='k q rmse2 rmse3 seconds'.split());a['score']=a.rmse2/a.rmse2.min()+a.rmse3/a.rmse3.min();a.to_csv(O/'tune.csv',index=False);i=a.score.idxmin();k=int(a.loc[i,'k']);q=float(a.loc[i,'q']);print('chosen',k,q,flush=True);return models[k],q

def altered(n,seed):
 r=np.random.default_rng(seed);z=p.init((n,),r);x=np.zeros_like(z);ps=[x.copy()]
 for k in range(p.K):
  for i in range(5):
   u,v=z.T;zn,pn=p.step(z,x,k*p.H+i*p.h,.05,r);dx=pn-x;dx*=1+.35*np.tanh(np.stack([u+v,u-v],-1));x+=dx;z=zn
  ps.append(x.copy())
 return p.obs(np.stack(ps,1),.05,73002)

def run(indices,stress=False):
 model,q=train();ys=np.array_split(altered(128,73001),2) if stress else [np.load(OLD/f'lot_{i}.npz')['y'] for i in indices]
 for i,y in zip(indices,ys):
  out=O/f'{"stress" if stress else "test"}_{i}.npz';pred=[];secs=[];org=[];osecs=[]
  if out.exists():
   a=np.load(out); assert np.array_equal(a["y"],y); pred=list(a["g"]); org=list(a["o"]); secs=list(a["gsec"]); osecs=list(a["osec"])
  for j in range(len(pred),2 if stress else 5):
   t=time.perf_counter();f=filter_generic(y,model,q,74000+i+100*j,P);pred.append(f);secs.append(time.perf_counter()-t)
   if j==0 and not stress:
    a=np.load(OLD/f'lot_{i}.npz');of=a['f'];dt=float(a['secs'][0])
   else:
    t=time.perf_counter();of,*_=c.filt(y,.05,75000+i+100*j,P);dt=time.perf_counter()-t
   org.append(of);osecs.append(dt);np.savez_compressed(out,y=y,g=np.stack(pred),o=np.stack(org),gsec=secs,osec=osecs);print('lot',i,j,'generic',secs[-1],'org',osecs[-1],flush=True)

def summary():
 rows=[];se=[]
 for scenario,indices,ns0 in [('test',range(8),5),('stress',range(2),2)]:
  files=[O/f'{scenario}_{i}.npz' for i in indices];a=[np.load(f) for f in files if f.exists()];a=[f for f in a if len(f['g'])==ns0]
  if not a:continue
  y=np.concatenate([f['y'] for f in a]);g=np.concatenate([f['g'] for f in a],axis=1);o=np.concatenate([f['o'] for f in a],axis=1);eg=np.stack([p.err(f,y) for f in g]);eo=np.stack([p.err(f,y) for f in o]);n=len(y);ns=len(g)
  def score(a,b):return 1-np.mean(np.sqrt(a.mean((0,1))/b.mean((0,1))))
  gain=score(eo,eg);rng=np.random.default_rng(81000);boot=[]
  for _ in range(3000):
   ii=rng.integers(n,size=n);jj=rng.integers(ns,size=ns);kk=rng.integers(ns,size=ns);boot.append(score(eo[jj][:,ii],eg[kk][:,ii]))
  lo,hi=np.quantile(boot,[.025,.975]);rm_o=np.sqrt(eo.mean((0,1)));rm_g=np.sqrt(eg.mean((0,1)));rows.append([scenario,n,ns,gain,lo,hi,*rm_o,*rm_g,np.sum([f['osec'].sum() for f in a])/ns,np.sum([f['gsec'].sum() for f in a])/ns]);print(rows[-1],flush=True)
  for i in range(ns):se.append([scenario,i,score(eo[i:i+1],eg[i:i+1]),*np.sqrt(eo[i].mean(0)),*np.sqrt(eg[i].mean(0))])
 pd.DataFrame(rows,columns='scenario n seeds gain lo hi rmse_org2 rmse_org3 rmse_lat2 rmse_lat3 sec_org sec_lat'.split()).to_csv(O/'comparaison.csv',index=False);pd.DataFrame(se,columns='scenario seed gain rmse_org2 rmse_org3 rmse_lat2 rmse_lat3'.split()).to_csv(O/'graines.csv',index=False)
if __name__=='__main__':
 if sys.argv[1]=='summary':summary()
 else:run(list(map(int,sys.argv[2:])),sys.argv[1]=='stress')
