import numpy as np,pandas as pd,time
from pathlib import Path
from scipy.stats import kstest
from sklearn.linear_model import Ridge
import base
O=Path(__file__).parent;K=24;H=.05;h=.01;P=384;G=np.array([.05,.2,.35]);base.K=K;base.P=P

def init(sh,r):return r.choice([-1.,1.],size=(*sh,1))+r.normal(0,.35,size=(*sh,2))
def step(z,p,s,D,r,J=.6,alpha=1.,amp=.05):
 u,v=z[...,0],z[...,1];inv=np.exp(-u);x1=amp*np.exp(-s);x2,x3=np.moveaxis(amp*np.exp(-p),-1,0);b=z-z**3+J*(z[...,::-1]-z)+alpha*np.stack((x1*x1-x3*x3,x2*x2-x3*x3),-1)
 return z+h*inv[...,None]*b+np.sqrt(2*D*h*inv)[...,None]*r.normal(size=z.shape),p+h*np.exp(np.stack((v-u,-2*u-v),-1))
def truth(n,seed,D=None,J=.6,alpha=1.,amp=.05):
 r=np.random.default_rng(seed);d=r.choice(G,n) if D is None else np.full(n,D);z=init((n,),r);p=np.zeros_like(z);zs=[z.copy()];ps=[p.copy()]
 for k in range(K):
  for i in range(5):z,p=step(z,p,k*H+i*h,d,r,J,alpha,amp)
  zs.append(z.copy());ps.append(p.copy())
 return np.stack(zs,1),np.stack(ps,1),d
def obs(p,sig,seed):return p+np.random.default_rng(seed).normal(0,sig,p.shape)
def pf(y,sig,seed,P=P,grid=G,amp=.05,ztrue=None,dtrue=None):
 r=np.random.default_rng(seed);n=len(y);g=len(grid);m=P//g;z=init((n,g,m),r);p=np.zeros_like(z);lp=np.zeros((n,g))-np.log(g);d=grid[None,:,None];pred=[];cal=[];dp=[];pits=None
 for k in range(K):
  for i in range(5):z,p=step(z,p,k*H+i*h,d,r,amp=amp)
  lw=-.5*np.sum(((p-y[:,k+1,None,None,:])/sig)**2,-1);mx=lw.max(-1,keepdims=True);w=np.exp(lw-mx);norm=w.sum(-1,keepdims=True);w/=norm;lp+=mx[...,0]+np.log(norm[...,0]/m);lp-=lp.max(1,keepdims=True);prob=np.exp(lp);prob/=prob.sum(1,keepdims=True);lp=np.log(np.maximum(prob,1e-300));weights=prob[...,None]*w;dp.append(prob@grid)
  if ztrue is not None:
   pit=(weights[...,None]*(z<ztrue[:,k+1,None,None,:])).sum((1,2));cal.append(pit)
   if k==15:pits=np.column_stack([pit,(prob*(grid[None,:]<dtrue[:,None])).sum(1)+r.random(n)*(prob*(grid[None,:]==dtrue[:,None])).sum(1)])
  idx=base.resample(w.reshape(n*g,m),r).reshape(n,g,m);z=np.take_along_axis(z,idx[...,None],2);p=np.take_along_axis(p,idx[...,None],2)
  if k<K-1:
   zz=z.copy();pp=p.copy()
   for i in range(5):zz,pp=step(zz,pp,(k+1)*H+i*h,d,r,amp=amp)
   pred.append((pp.mean(2)*prob[...,None]).sum(1))
 return np.stack(pred,1),np.stack(dp,1),np.stack(cal,1) if cal else None,pits

def kf(y,sig,q):
 n=len(y);x=np.zeros((n,2,2));C=np.diag([0.,1.]);F=np.array([[1.,1.],[0.,1.]]);Q=q*np.ones((2,2));ans=[]
 for k in range(1,K):
  x=x@F.T;C=F@C@F.T+Q;g=C[:,0]/(C[0,0]+sig*sig);x+=(y[:,k,:,None]-x[:,:,0,None])*g;C-=np.outer(g,C[0].copy());ans.append(x[:,:,0]+np.maximum(x[:,:,1],0))
 return np.stack(ans,1)
def rate(y,sig,q):
 n=len(y);r=np.random.default_rng(921);a=r.normal(-3,2,(n,P,2));p=np.zeros_like(a);ans=[]
 for k in range(1,K):
  a+=np.sqrt(q)*r.normal(size=a.shape);p+=np.exp(np.clip(a,-15,6));lw=-.5*np.sum(((p-y[:,k,None,:])/sig)**2,-1);w=np.exp(lw-lw.max(1,keepdims=True));w/=w.sum(1,keepdims=True);idx=base.resample(w,r);a=a[np.arange(n)[:,None],idx];p=p[np.arange(n)[:,None],idx];ans.append((p+np.exp(np.clip(a+q/2,-15,6))).mean(1))
 return np.stack(ans,1)
def feat(y,l):
 a=np.pad(np.diff(y,axis=1),((0,0),(l-1,0),(0,0)));return np.stack([a[:,k:k+l].reshape(len(y),-1) for k in range(K-1)],1)
def arfit(y,l,r):
 a=feat(y,l)[:,5:].reshape(-1,l*2);b=np.diff(y,axis=1)[:,6:].reshape(-1,2);mu=a.mean(0);sd=a.std(0)+1e-10;return Ridge(alpha=r).fit((a-mu)/sd,b),mu,sd,l
def arpred(y,x):
 m,mu,sd,l=x;a=feat(y,l);return y[:,1:-1]+m.predict(((a-mu)/sd).reshape(-1,l*2)).reshape(len(y),K-1,2)
def err(f,y):return ((f[:,5:]-y[:,7:])**2).mean(1)
def tune(yt,yv,sig):
 opts={}
 for l in [1,3,6]:
  for r in [.1,10,100]:
   x=arfit(yt,l,r);opts['AR',l,r]=(err(arpred(yv,x),yv).mean(0),x)
 for q in [1e-5,1e-4,.001,.01,.1]:opts['Kalman',q]=(err(kf(yv,sig,q),yv).mean(0),q)
 for q in [.005,.03,.15]:opts['PF_taux',q]=(err(rate(yv,sig,q),yv).mean(0),q)
 best={a:[min((k for k in opts if k[0]==a),key=lambda k:opts[k][0][i]) for i in range(2)] for a in ['AR','Kalman','PF_taux']};best['reference_validation']=[min(opts,key=lambda k:opts[k][0][i]) for i in range(2)];return opts,best
def getpred(y,sig,opts,keys):
 a=[];cache={}
 for k in keys:
  if k not in cache:
   x=opts[k][1];cache[k]=arpred(y,x) if k[0]=='AR' else kf(y,sig,x) if k[0]=='Kalman' else rate(y,sig,x)
  a.append(cache[k])
 return np.stack([f[...,i] for i,f in enumerate(a)],-1)
def main():
 z,p,d=truth(96,2301);rows=[];hist=[]
 for sig in [.01,.05]:
  y=obs(p,sig,2302)
  for P1 in [384,768]:
   t=time.perf_counter();_,dp,cal,pits=pf(y,sig,2303,P1,ztrue=z,dtrue=d);sec=time.perf_counter()-t
   for j,name in enumerate(['u','v','D']):
    a=pits[:,j];ks=kstest(a,'uniform');rows.append([sig,P1,name,len(a),np.mean((a>=.025)&(a<=.975)),ks.statistic,ks.pvalue,np.sqrt(np.mean((dp[:,15]-d)**2)),np.sqrt(np.mean((G.mean()-d)**2)),sec]);hist.append([sig,P1,name,*np.histogram(a,bins=np.linspace(0,1,11))[0]])
   print('SBC',rows[-3:],flush=True);pd.DataFrame(rows,columns='sigma P variable n coverage95 KS KS_p D_rmse D_prior_rmse seconds'.split()).to_csv(O/'sbc.csv',index=False);pd.DataFrame(hist,columns=['sigma','P','variable']+[f'bin{i}' for i in range(10)]).to_csv(O/'rangs.csv',index=False)
 _,pt,_=truth(96,2310);_,pv,_=truth(48,2311);models={};tuning=[]
 for sig in [.01,.05]:
  t=time.perf_counter();opts,best=tune(obs(pt,sig,2312),obs(pv,sig,2313),sig);models[sig]=(opts,best);tuning.append([sig,str(best),time.perf_counter()-t]);print('tuned',tuning[-1],flush=True)
 pd.DataFrame(tuning,columns=['sigma','best','seconds']).to_csv(O/'reglages.csv',index=False)
 scen=[('D_005',.05,.6,1.,.05,.01),('D_005',.05,.6,1.,.05,.05),('D_035',.35,.6,1.,.05,.01),('D_035',.35,.6,1.,.05,.05),('J_02',.2,.2,1.,.05,.05),('alpha_20_actif',.2,.6,20.,.30,.05)];rows=[];cs=[]
 for i,(name,D,J,alpha,amp,sig) in enumerate(scen):
  z,p,d=truth(64,2400+i,D,J,alpha,amp);y=obs(p,sig,2500+i);opts,best=models[sig];res={};cals={}
  for tag,grid in [('organisation_D_mixte',G),('organisation_D_fixe',np.array([.2]))]:
   t=time.perf_counter();f,dp,cal,_=pf(y,sig,2600+i,P,grid,amp,z,d);res[tag]=(f,time.perf_counter()-t);cals[tag]=[np.mean((cal[:,5:]>=.025)&(cal[:,5:]<=.975),axis=(0,1)),np.sqrt(np.mean((dp[:,5:]-D)**2))]
  for tag,keys in best.items():
   t=time.perf_counter();f=getpred(y,sig,opts,keys);res[tag]=(f,time.perf_counter()-t)
  for tag,(f,sec) in res.items():
   cv,dr=cals.get(tag,([np.nan,np.nan],np.nan));rows.append([name,D,J,alpha,amp,sig,tag,*np.sqrt(err(f,y).mean(0)),*np.sqrt(err(f,p).mean(0)),*cv,dr,sec])
  a=err(res['organisation_D_mixte'][0],y);b=err(res['reference_validation'][0],y);ix=np.random.default_rng(2700+i).integers(len(y),size=(3000,len(y)));gain=1-np.mean(np.sqrt(a.mean(0)/b.mean(0)));boot=1-np.mean(np.sqrt(a[ix].mean(1)/b[ix].mean(1)),1);lo,hi=np.quantile(boot,[.05/12,1-.05/12]);status='superiorite' if lo>.05 else 'desavantage' if hi<-.05 else 'equivalence' if lo>=-.05 and hi<=.05 else 'non_concluant';cs.append([name,D,sig,gain,lo,hi,status]);print('grid',cs[-1],flush=True)
  pd.DataFrame(rows,columns='scenario D J alpha amplitude sigma modele rmse_y2 rmse_y3 rmse_latent2 rmse_latent3 couverture_u couverture_v rmse_D secondes'.split()).to_csv(O/'prediction.csv',index=False);pd.DataFrame(cs,columns='scenario D sigma gain IC_bas IC_haut statut'.split()).to_csv(O/'comparaisons.csv',index=False)
if __name__=='__main__':main()
