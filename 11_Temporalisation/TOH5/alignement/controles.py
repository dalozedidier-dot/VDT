import numpy as np,pandas as pd,time,sys
from pathlib import Path
from scipy.special import logsumexp
from scipy.stats import kstest
from sklearn.ensemble import ExtraTreesRegressor
import pilote as p
O=Path(__file__).parent

def filt(y,sig,seed,P,grid=p.G,amp=.05,alpha=1.,aux=False,ztrue=None,dtrue=None):
 r=np.random.default_rng(seed);n=len(y);g=len(grid);m=P//g;z=p.init((n,g,m),r);x=np.zeros_like(z);lp=np.full((n,g),-np.log(g));d=grid[None,:,None];pred=[];dp=[];pits=None;post=None
 for k in range(p.K):
  if aux:
   u,v=z[...,0],z[...,1];rr=np.exp(np.stack([v-u,-2*u-v],-1)); mu=x+p.H*rr
   var=sig**2+(2*d*np.exp(-u)*p.H**3/3)[...,None]*rr**2*np.array([2.,5.])
   ll=-.5*np.sum((mu-y[:,k+1,None,None,:])**2/var+np.log(var),-1)
   lq=ll-logsumexp(ll,axis=-1,keepdims=True);lq=np.logaddexp(np.log(.9)+lq,np.log(.1/m));q=np.exp(lq)
   ix=p.base.resample(q.reshape(n*g,m),r).reshape(n,g,m);z=np.take_along_axis(z,ix[...,None],2);x=np.take_along_axis(x,ix[...,None],2);correction=-np.take_along_axis(lq,ix,2)-np.log(m)
  else: correction=0.
  for i in range(5):z,x=p.step(z,x,k*p.H+i*p.h,d,r,alpha=alpha,amp=amp)
  lw=-.5*np.sum(((x-y[:,k+1,None,None,:])/sig)**2,-1)+correction;lnorm=logsumexp(lw,axis=-1);w=np.exp(lw-lnorm[...,None]);lp+=lnorm-np.log(m);lp-=logsumexp(lp,axis=1,keepdims=True);prob=np.exp(lp);dp.append(prob@grid)
  if k==15 and ztrue is not None:
   pit=(prob[...,None,None]*w[...,None]*(z<ztrue[:,k+1,None,None,:])).sum((1,2));pits=np.column_stack([pit,(prob*(grid[None,:]<dtrue[:,None])).sum(1)+r.random(n)*(prob*(grid[None,:]==dtrue[:,None])).sum(1)]);post=prob.copy()
  ix=p.base.resample(w.reshape(n*g,m),r).reshape(n,g,m);z=np.take_along_axis(z,ix[...,None],2);x=np.take_along_axis(x,ix[...,None],2)
  if k<p.K-1:
   zz=z.copy();xx=x.copy()
   for i in range(5):zz,xx=p.step(zz,xx,(k+1)*p.H+i*p.h,d,r,alpha=alpha,amp=amp)
   pred.append((xx.mean(2)*prob[...,None]).sum(1))
 f=np.stack(pred,1);dp=np.stack(dp,1)
 if not np.isfinite(f).all() or not np.isfinite(dp).all():raise RuntimeError('nonfinite simulation')
 return f,dp,pits,post

def compare(f,ref,y):
 a=p.err(f,y);b=p.err(ref,y);n=len(y);ix=np.random.default_rng(9100).integers(n,size=(3000,n));gain=1-np.mean(np.sqrt(a.mean(0)/b.mean(0)));boot=1-np.mean(np.sqrt(a[ix].mean(1)/b[ix].mean(1)),1);return [gain,*np.quantile(boot,[.025,.975]),*np.sqrt(a.mean(0)),*np.sqrt(b.mean(0))]
def save(name,rows,cols):pd.DataFrame(rows,columns=cols.split()).to_csv(O/name,index=False)
def treepred(y,m,l):return y[:,1:-1]+m.predict(p.feat(y,l).reshape(-1,l*2)).reshape(len(y),p.K-1,2)
def models():
 _,pt,_=p.truth(96,2310);_,pv,_=p.truth(48,2311);mods={}
 for sig in [.01,.05]:
  yt=p.obs(pt,sig,2312);yv=p.obs(pv,sig,2313);opts,best=p.tune(yt,yv,sig);t=time.perf_counter();tree_opts=[]
  for l in [3,6]:
   for leaf in [5,20]:
    m=ExtraTreesRegressor(n_estimators=128,min_samples_leaf=leaf,random_state=8,n_jobs=1).fit(p.feat(yt,l)[:,5:].reshape(-1,l*2),np.diff(yt,axis=1)[:,6:].reshape(-1,2));f=treepred(yv,m,l);tree_opts.append((p.err(f,yv).mean(),m,l,leaf))
  _,m,l,leaf=min(tree_opts,key=lambda q:q[0]);mods[sig]=(opts,best,m,l);print('tree',sig,l,leaf,'train/tune seconds',time.perf_counter()-t,flush=True)
 return mods

def resolution():
 mods=models();rows=[]
 for i,D,sig in [(0,.05,.01),(1,.05,.05),(2,.35,.01)]:
  z,latent,d=p.truth(64,2400+i,D);y=p.obs(latent,sig,2500+i);opts,best,m,l=mods[sig];ref=p.getpred(y,sig,opts,best['reference_validation'])
  for P,grid,method in [(1536,p.G,'mixte'),(1536,np.array([D]),'oracle')]:
   t=time.perf_counter();f,*_=filt(y,sig,2600+i,P,grid);row=[i,D,sig,P,method,*compare(f,ref,y),time.perf_counter()-t];rows.append(row);print('resolution',row,flush=True);save('resolution.csv',rows,'cellule D sigma P methode gain lo hi rmse2 rmse3 ref2 ref3 secondes')

def sbc():
 z,latent,d=p.truth(96,2301);rows=[];ranks=[]
 for sig in [.01,.05]:
  y=p.obs(latent,sig,2302)
  for aux in [False,True]:
   t=time.perf_counter();_,dp,pit,post=filt(y,sig,2303,1536,aux=aux,ztrue=z,dtrue=d);sec=time.perf_counter()-t
   for j,name in enumerate(['u','v','D']):
    a=pit[:,j];ks=kstest(a,'uniform');row=[sig,1536,'auxiliaire' if aux else 'bootstrap',name,len(a),np.mean((a>=.025)&(a<=.975)),ks.statistic,ks.pvalue,np.sqrt(np.mean((dp[:,15]-d)**2)),np.mean(np.sum((post-(d[:,None]==p.G))**2,axis=1)),sec];rows.append(row);ranks.append([sig,aux,name,*np.histogram(a,bins=np.linspace(0,1,11))[0]]);print('SBC',row,flush=True)
   save('sbc.csv',rows,'sigma P methode variable n central95 KS KS_p D_rmse D_brier secondes');save('rangs.csv',ranks,'sigma aux variable bin0 bin1 bin2 bin3 bin4 bin5 bin6 bin7 bin8 bin9')

def confirmation():
 opts,best,m,l=models()[.05];Y=[];F=[];R=[];E=[];secs=np.zeros(3)
 for i in range(8):
  _,lat,_=p.truth(64,51000+i,.05);y=p.obs(lat,.05,52000+i);Y.append(y)
  t=time.perf_counter();f,*_=filt(y,.05,53000+i,1536);secs[0]+=time.perf_counter()-t;F.append(f)
  t=time.perf_counter();R.append(p.getpred(y,.05,opts,best['reference_validation']));secs[1]+=time.perf_counter()-t
  t=time.perf_counter();E.append(treepred(y,m,l));secs[2]+=time.perf_counter()-t;print('confirmation batch',i+1,flush=True)
 y=np.concatenate(Y);f=np.concatenate(F);rr=np.concatenate(R);ee=np.concatenate(E);rows=[]
 for i,(tag,ref) in enumerate([('AR_gelee',rr),('ExtraTrees',ee)]):
  row=[len(y),tag,*compare(f,ref,y),secs[0],secs[i+1]];rows.append(row);print('confirmation',row,flush=True)
 save('confirmation.csv',rows,'n reference gain lo hi rmse2 rmse3 ref2 ref3 secondes_pf secondes_ref')

def alpha():
 opts,best,m,l=models()[.05];z,lat,d=p.truth(64,2405,.2,alpha=20.,amp=.30);y=p.obs(lat,.05,2505);ref=p.getpred(y,.05,opts,best['reference_validation']);rows=[]
 for a in [.5,1,2,5,10,20]:
  t=time.perf_counter();f,*_=filt(y,.05,2605,768,amp=.30,alpha=a);row=[a,*compare(f,ref,y),time.perf_counter()-t];rows.append(row);print('alpha',row,flush=True);save('alpha.csv',rows,'alpha_filtre gain lo hi rmse2 rmse3 ref2 ref3 secondes')
if __name__=='__main__':globals()[sys.argv[1]]()
