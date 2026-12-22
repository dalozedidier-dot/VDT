import numpy as np,pandas as pd,time,sys
from pathlib import Path
from scipy.special import logsumexp
from sklearn.cross_decomposition import CCA
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
import pilote as p
import latent as l
O=Path(__file__).parent
SIG=.05

def generic(y,model,seed,P):
 r=np.random.default_rng(seed);n=len(y);g,prior=model;pars=l.prepare(g);k=r.choice(prior.n_components,(n,P),p=prior.weights_);z=prior.means_[k]+np.einsum('...ij,...j->...i',np.linalg.cholesky(prior.covariances_)[k],r.normal(size=(n,P,2)));x=np.zeros_like(z);pred=[];est=[]
 for i in range(1,p.K):
  x+=p.H*np.exp(np.clip(z,-7,7));lw=-.5*np.sum(((x-y[:,i,None,:])/SIG)**2,-1);w=np.exp(lw-logsumexp(lw,axis=1,keepdims=True));ix=p.base.resample(w,r);z=z[np.arange(n)[:,None],ix];x=x[np.arange(n)[:,None],ix];z=l.evolve(z,pars,1.,r);est.append(z.mean(1));pred.append((x+p.H*np.exp(z)).mean(1))
 return np.stack(pred,1),np.stack(est,1)

def physical(y,seed,P,disc=False):
 r=np.random.default_rng(seed);n=len(y);grid=np.array([(d,e) for d in p.G for e in ([-.3,0,.3] if disc else [0.])]);g=len(grid);m=P//g;d=grid[:,0][None,:,None];e=grid[:,1][None,:,None];z=p.init((n,g,m),r);x=np.zeros_like(z);lp=np.full((n,g),-np.log(g));pred=[];est=[];etas=[];ds=[]
 def step(z,x,s):
  zz,xx=p.step(z,x,s,d,r);return zz,x+(xx-x)*np.exp(e[...,None])
 for i in range(1,p.K):
  for j in range(5):z,x=step(z,x,(i-1)*p.H+j*p.h)
  lw=-.5*np.sum(((x-y[:,i,None,None,:])/SIG)**2,-1);ln=logsumexp(lw,axis=-1);w=np.exp(lw-ln[...,None]);lp+=ln-np.log(m);lp-=logsumexp(lp,axis=1,keepdims=True);prob=np.exp(lp);wt=prob[...,None]*w;est.append(np.sum(z*wt[...,None],axis=(1,2)));etas.append(prob@grid[:,1]);ds.append(prob@grid[:,0]);ix=p.base.resample(w.reshape(n*g,m),r).reshape(n,g,m);z=np.take_along_axis(z,ix[...,None],2);x=np.take_along_axis(x,ix[...,None],2);zz=z.copy();xx=x.copy()
  for j in range(5):zz,xx=step(zz,xx,i*p.H+j*p.h)
  pred.append((xx.mean(2)*prob[...,None]).sum(1))
 return np.stack(pred,1),np.stack(est,1),np.stack(etas,1),np.stack(ds,1)

def inverse(a):return np.stack([-(a[...,0]+a[...,1])/3,(2*a[...,0]-a[...,1])/3],-1)
def naive(y):
 i=np.arange(1,p.K);prev=np.maximum(0,i-3);rate=(y[:,i]-y[:,prev])/((i-prev)[None,:,None]*p.H);return inverse(np.log(np.maximum(rate,.04)))
def truth(n,seed,kind='nominal'):
 if kind=='nominal':return p.truth(n,seed,.05)[:2]
 r=np.random.default_rng(seed);z=p.init((n,),r);x=np.zeros_like(z);zs=[z.copy()];ps=[x.copy()]
 for k in range(p.K):
  for j in range(5):
   u,v=z.T;inv=np.exp(-u);s=k*p.H+j*p.h;x1=.05*np.exp(-s);x2,x3=(.05*np.exp(-x)).T;b=z-z**3+.6*(z[:,::-1]-z)+np.stack([x1*x1-x3*x3,x2*x2-x3*x3],-1);rates=np.exp(np.stack([v-u,-2*u-v],-1));noise=r.normal(size=z.shape)
   if kind=='tanh_rates':rates*=1+.35*np.tanh(np.stack([u+v,u-v],-1))
   if kind=='cross_drift':b+=.6*np.stack([np.tanh(v)*np.tanh(u+v),np.tanh(u)*np.tanh(u+v)],-1)
   if kind=='correlated':noise[:,1]=.7*noise[:,0]+np.sqrt(1-.7**2)*noise[:,1]
   if kind=='student5':noise=r.standard_t(5,size=z.shape)*np.sqrt(3/5)
   z=z+p.h*inv[:,None]*b+np.sqrt(.1*p.h*inv)[:,None]*noise;x=x+p.h*rates
  zs.append(z.copy());ps.append(x.copy())
 return np.stack(zs,1),np.stack(ps,1)

def eval_align(test,t):
 a=test.reshape(-1,2);b=t.reshape(-1,2);return [*np.sqrt(np.mean((a-b)**2,axis=0)),*r2_score(b,a,multioutput='raw_values'),*[np.corrcoef(a[:,j],b[:,j])[0,1] if a[:,j].std()>1e-8 else np.nan for j in range(2)]]
def score(eo,eg):return 1-np.mean(np.sqrt(eo.mean(tuple(range(eo.ndim-1)))/eg.mean(tuple(range(eg.ndim-1)))))
def compare(f,ref,y):
 a=np.stack([p.err(z,y) for z in f]);b=np.stack([p.err(z,y) for z in ref]);n=len(y);rng=np.random.default_rng(92110);boot=[score(a[:,ix],b[:,ix]) for ix in rng.integers(n,size=(3000,n))];return [score(a,b),*np.quantile(boot,[.025,.975]),*np.sqrt(a.mean((0,1))),*np.sqrt(b.mean((0,1)))]
def save(name,rows,cols):pd.DataFrame(rows,columns=cols.split()).to_csv(O/name,index=False)
def run():
 _,pt,_=p.truth(192,71000,.05);model=l.fit(p.obs(pt,.05,71002),4)
 zc,pc=truth(128,91200);yc=p.obs(pc,SIG,91201);ac=generic(yc,model,91202,1536)[1][:,5:];tc=zc[:,6:p.K];reg=LinearRegression().fit(ac.reshape(-1,2),tc.reshape(-1,2));cca=CCA(n_components=2).fit(ac.reshape(-1,2),tc.reshape(-1,2))
 _,pv=truth(64,91300);yv=p.obs(pv,SIG,91301);tim=[]
 for name,P in [('phys',1536),('generic',1536),('generic',2304),('generic',3072)]:
  for j in range(2):
   t=time.perf_counter();(physical(yv,91302+j,P) if name=='phys' else generic(yv,model,91302+j,P));tim.append([name,P,j,time.perf_counter()-t]);print('timing',tim[-1],flush=True)
 save('budget_validation.csv',tim,'modele P seed sec');df=pd.DataFrame(tim,columns=['modele','P','seed','sec']);a=df.groupby(['modele','P']).sec.mean();budget=min([1536,2304,3072],key=lambda q:abs(a['generic',q]-a['phys',1536]));print('budget',budget,flush=True)
 z,lat=truth(256,91400);y=p.obs(lat,SIG,91401);F={};A={};secs={}
 for name,P in [('phys',1536),('generic',1536),('generic_budget',budget)]:
  F[name]=[];A[name]=[];secs[name]=[]
  for j in range(2):
   fs=[];aa=[];t=time.perf_counter()
   for i,yy in enumerate(np.array_split(y,4)):
    r=physical(yy,91500+100*j+i,P) if name=='phys' else generic(yy,model,91500+100*j+i,P);fs.append(r[0]);aa.append(r[1])
   F[name].append(np.concatenate(fs));A[name].append(np.concatenate(aa));secs[name].append(time.perf_counter()-t);print('nominal',name,j,secs[name][-1],flush=True)
 t=z[:,6:p.K];rows=[];cc=[]
 for j in range(2):
  a=A['generic'][j][:,5:];direct=inverse(a);mapped=reg.predict(a.reshape(-1,2)).reshape(a.shape);u,v=cca.transform(a.reshape(-1,2),t.reshape(-1,2));cc.append([j,*[np.corrcoef(u[:,k],v[:,k])[0,1] for k in range(2)]])
  for name,est in [('direct',direct),('affine',mapped),('phys',A['phys'][j][:,5:]),('naive',naive(y)[:,5:]),('prior',np.broadcast_to(tc.mean((0,1)),t.shape))]:rows.append([j,name,*eval_align(est,t)])
 save('alignement.csv',rows,'seed methode rmse_u rmse_v R2_u R2_v r_u r_v');save('cca.csv',cc,'seed cca1 cca2');np.savez_compressed(O/'alignement_donnees.npz',z=z,y=y,g=np.stack(A['generic']),o=np.stack(A['phys']),reg_coef=reg.coef_,reg_intercept=reg.intercept_)
 rows=[]
 for name,P in [('generic',1536),('generic_budget',budget)]:rows.append([name,P,*compare(F['phys'],F[name],y),np.mean(secs['phys']),np.mean(secs[name])])
 save('budget_test.csv',rows,'reference P gain lo hi rmse_org2 rmse_org3 rmse_ref2 rmse_ref3 sec_org sec_ref');print('alignment',pd.read_csv(O/'alignement.csv').to_string(index=False),flush=True);print('budget',rows,flush=True)
if __name__=='__main__':run()
