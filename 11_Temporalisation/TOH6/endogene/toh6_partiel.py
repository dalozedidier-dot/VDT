import numpy as np,pandas as pd
from pathlib import Path
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import Ridge
O=Path(__file__).parent
DT=.01;D=.05;J=.6;ALPHA=1.

def true(z,x):
 return z-z**3+J*(z[...,::-1]-z)+ALPHA*(x[...,:2]**2-x[...,2,None]**2)
def rates(z):
 u,v=np.moveaxis(z,-1,0);return np.exp(np.stack([u,v,-u-v],-1))
def logrates(z):
 u,v=np.moveaxis(z,-1,0);return np.stack([v-u,-2*u-v],-1)
def init(n,r):
 return r.choice([-1.,1.],size=(n,1))+r.normal(0,.35,(n,2)),r.uniform(.05,.6,(n,3))
def data(intervention,seed,n=512):
 r=np.random.default_rng(seed);z,x=init(n,r);Z=[];X=[];Y=[]
 # same initial distribution and exogenous noise for both training datasets
 jump=np.eye(2)[r.integers(2,size=n)]*r.choice([-.6,.6],size=(n,1))
 for k in range(100):
  if intervention and k==40:z=z+jump
  dz=DT*true(z,x)+np.sqrt(2*D*DT)*r.normal(size=z.shape)
  Z.append(z.copy());X.append(x.copy());Y.append(dz/DT)
  x=x*np.exp(-DT*rates(z));z=z+dz
 return np.concatenate(Z),np.concatenate(X),np.concatenate(Y)
def features(z,x):
 return np.stack([z,z**3,z[...,::-1]-z,x[...,:2]**2-x[...,2,None]**2],-1)
def fit_partial(z,x,y):
 A=features(z,x);b=np.linalg.lstsq(A.reshape(-1,4),y.ravel(),rcond=None)[0]
 def pred(z,x):return features(z,x)@b
 dh=DT/2*np.mean((y-pred(z,x))**2);return pred,dh,b

def fit_generic(z,x,y):
 poly=PolynomialFeatures(3,include_bias=False);a=poly.fit_transform(np.concatenate([z,x],1));m=a.mean(0);sd=a.std(0)+1e-8;reg=Ridge(alpha=20).fit((a-m)/sd,y)
 # Compile degree<=3 monomials to a vectorized matrix for repeated evaluation
 powers=poly.powers_; inds=np.array([np.pad(np.repeat(np.arange(5),v),(0,3-v.sum()),constant_values=5) for v in powers]);coef=reg.coef_.T/sd[:,None];inter=reg.intercept_-m@coef
 def pred(z,x):
  a=np.concatenate([z,x,np.ones(z.shape[:-1]+(1,))],-1);vals=a[...,inds[:,0]]*a[...,inds[:,1]]*a[...,inds[:,2]]
  return vals@coef+inter
 dh=DT/2*np.mean((y-pred(z,x))**2);return pred,dh,np.array([len(powers),reg.coef_.size+2])

def propagate(z0,x0,delta,fn,dh,dt,M,seed):
 r=np.random.default_rng(seed);z=np.broadcast_to(z0[:,None,:]+delta,(len(z0),M,2)).copy();x=np.broadcast_to(x0[:,None,:],(len(z0),M,3)).copy();ans=[]; clipped=0
 for k in range(round(.5/dt)):
  x=x*np.exp(-dt*rates(z)); # use old x in drift? retain old x below for Euler consistency
  # reconstruct old x from deterministic decay, avoiding a different integration convention
  oldx=x*np.exp(dt*rates(z));zn=z+dt*fn(z,oldx)+np.sqrt(2*dh*dt)*r.normal(size=z.shape)
  clipped+=np.sum(np.abs(zn)>4.);z=np.clip(zn,-4,4)
  if k+1 in [round(t/dt) for t in [.05,.2,.5]]:ans.append(logrates(z).mean(1))
 return np.stack(ans,1),clipped

def main():
 models={'oracle':(true,D)};fits=[]
 for inter,name in [(False,'obs'),(True,'int')]:
  a=data(inter,103000)
  for tag,fit in [('partiel',fit_partial),('generique',fit_generic)]:
   f,d,coef=fit(*a);models[tag+'_'+name]=(f,d);fits.append([tag,name,d,str(coef.tolist())]);print(fits[-1],flush=True)
 pd.DataFrame(fits,columns=['modele','entrainement','D_estime','parametres']).to_csv(O/'toh6_parametres.csv',index=False)
 r=np.random.default_rng(103010);z,x=init(96,r)
 # independent held-out states after free evolution for 0.4 units
 for k in range(40):
  xn=x*np.exp(-DT*rates(z));z=z+DT*true(z,x)+np.sqrt(2*D*DT)*r.normal(size=z.shape);x=xn
 res={};guards={}
 for name,(f,d) in models.items():
  arr=[];cl=0
  for j in range(2):
   delta=np.eye(2)[j]*.25;dt=.005 if name=='oracle' else .01;M=256 if name=='oracle' else 128;seed=(103020 if name=='oracle' else 103030)+j
   a,c1=propagate(z,x,delta,f,d,dt,M,seed);b,c2=propagate(z,x,-delta,f,d,dt,M,seed);arr.append((a-b)/.5);cl+=c1+c2
  res[name]=np.stack(arr,-1);guards[name]=cl;print('done',name,'guards',cl,flush=True)
 A=np.array([[-1.,1.],[-2.,-1.] ]);res['persistance']=np.broadcast_to(A,res['oracle'].shape);guards['persistance']=0
 rows=[];rng=np.random.default_rng(103040);ix=rng.integers(len(z),size=(2000,len(z)))
 for name,a in res.items():
  for k,h in enumerate([.05,.2,.5]):
   e=np.mean((a[:,k]-res['oracle'][:,k])**2,axis=(1,2));lo,hi=np.quantile(np.sqrt(e[ix].mean(1)),[.025,.975]);rows.append([name,h,np.sqrt(e.mean()),lo,hi,guards[name]])
 pd.DataFrame(rows,columns=['modele','horizon_t','rmse','lo','hi','clip_count_total']).to_csv(O/'toh6_reponses.csv',index=False);np.savez_compressed(O/'toh6_reponses.npz',z0=z,x0=x,**res);print(pd.read_csv(O/'toh6_reponses.csv').to_string(index=False),flush=True)
if __name__=='__main__':main()
