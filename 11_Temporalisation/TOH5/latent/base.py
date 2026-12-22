import numpy as np
import csv
from pathlib import Path
N,P,K,H=96,192,40,.05
OUT=Path(__file__).parent
NOM=(.6,.2,1.,0.,0.) # J,D,alpha,rho,delta
SCEN={'nominal':NOM,'J_0.2':(.2,.2,1.,0.,0.),'D_0.35':(.6,.35,1.,0.,0.),'rho_0.65':(.6,.2,1.,.65,0.),'alpha_20':(.6,.2,20.,0.,0.),'loi_taux':(.6,.2,1.,0.,.35)}
def noise(rng,shape,rho):
 a=rng.normal(size=shape); a[...,1]=rho*a[...,0]+np.sqrt(1-rho*rho)*a[...,1]; return a
def evolve(z,p,s,h,par,rng):
 J,D,alpha,rho,delta=par; u,v=z[...,0],z[...,1]; inv=np.exp(-u); x1=.05*np.exp(-s); x2=.05*np.exp(-p[...,0]); x3=.05*np.exp(-p[...,1]); b=z-z**3+J*(z[...,::-1]-z)+alpha*np.stack([x1*x1-x3*x3,x2*x2-x3*x3],axis=-1)
 r=np.exp(np.stack([v-u+delta*np.tanh(u+v),-2*u-v+delta*np.tanh(u-v)],axis=-1)); return z+h*inv[...,None]*b+np.sqrt(2*D*h*inv)[...,None]*noise(rng,z.shape,rho),p+h*r
def truth(par,seed,n=N):
 J,D,alpha,rho,delta=par; rng=np.random.default_rng(seed); z=np.repeat([[-1.,-1.],[1.,1.]], [n//2,n-n//2],axis=0)
 for _ in range(2000): z+=.01*(z-z**3+J*(z[:,::-1]-z))+np.sqrt(2*D*.01)*noise(rng,z.shape,rho)
 p=np.zeros_like(z); zs=[z.copy()]; ps=[p.copy()]
 for k in range(K):
  for i in range(10): z,p=evolve(z,p,k*H+i*.005,.005,par,rng)
  zs.append(z.copy()); ps.append(p.copy())
 return np.stack(zs,axis=1),np.stack(ps,axis=1)
def quant(z,w,q):
 order=np.argsort(z,axis=1); zz=np.take_along_axis(z,order,axis=1); ww=np.take_along_axis(w,order,axis=1); c=np.cumsum(ww,axis=1); i=np.minimum((c<q).sum(1),z.shape[1]-1); return zz[np.arange(len(z)),i]
def resample(w,rng):
 c=np.cumsum(w,axis=1); c[:,-1]=1; positions=(rng.random((len(w),1))+np.arange(w.shape[1]))/w.shape[1]; return np.stack([np.searchsorted(c[i],positions[i]) for i in range(len(w))])
def pf(y,par,sigma,seed,step=.01):
 n=len(y); rng=np.random.default_rng(seed); z=rng.choice([-1.,1.],size=(n,P,1))*np.ones((n,P,2))+rng.normal(0,.35,size=(n,P,2)); p=np.zeros_like(z); est=[]; lo=[]; hi=[]; prob=[]; forecast=[]; ess=[]
 for k in range(K):
  for i in range(round(H/step)): z,p=evolve(z,p,k*H+i*step,step,par,rng)
  err=(p-y[:,k+1,None,:])/sigma; lw=-.5*np.sum(err**2,axis=-1); w=np.exp(lw-lw.max(1,keepdims=True)); w/=w.sum(1,keepdims=True)
  est.append(np.sum(z*w[...,None],axis=1)); lo.append(np.stack([quant(z[...,i],w,.025) for i in range(2)],axis=1)); hi.append(np.stack([quant(z[...,i],w,.975) for i in range(2)],axis=1)); prob.append(np.sum(w*(z.sum(-1)>0),axis=1)); ess.append(np.mean(1/np.sum(w*w,axis=1)))
  idx=resample(w,rng); z=z[np.arange(n)[:,None],idx]; p=p[np.arange(n)[:,None],idx]
  if k<K-1:
   zz=z.copy(); pp=p.copy()
   for i in range(round(H/step)): zz,pp=evolve(zz,pp,(k+1)*H+i*step,step,par,rng)
   forecast.append((pp-p).mean(1))
 return tuple(np.stack(a,axis=1) for a in [est,lo,hi,prob,forecast])+(float(np.mean(ess)),)
def kf(y,sigma,q):
 n=len(y); x=np.zeros((n,2,2)); cov=np.diag([0.,1.]); F=np.array([[1.,1.],[0.,1.]]); Q=q*np.array([[1.,1.],[1.,1.]]); ans=[]
 for k in range(1,K+1):
  x=x@F.T; cov=F@cov@F.T+Q; g=cov[:,0]/(cov[0,0]+sigma*sigma); x+=(y[:,k,:,None]-x[:,:,0,None])*g; cov-=np.outer(g,cov[0].copy())
  if k<K: ans.append(np.maximum(x[:,:,1],0))
 return np.stack(ans,axis=1)
def ema(y,lam):
 x=np.zeros((len(y),2)); ans=[]
 for k in range(1,K):
  x=lam*(y[:,k]-y[:,k-1])+(1-lam)*x; ans.append(np.maximum(x,0))
 return np.stack(ans,axis=1)
def rate_pf(y,sigma,q,seed):
 n=len(y); rng=np.random.default_rng(seed); r=rng.normal(-3,2,size=(n,P,2)); p=np.zeros_like(r); ans=[]
 for k in range(K):
  r+=np.sqrt(q)*rng.normal(size=r.shape); p+=np.exp(r); err=(p-y[:,k+1,None,:])/sigma; lw=-.5*np.sum(err**2,axis=-1); w=np.exp(lw-lw.max(1,keepdims=True)); w/=w.sum(1,keepdims=True); idx=resample(w,rng); r=r[np.arange(n)[:,None],idx]; p=p[np.arange(n)[:,None],idx]
  if k<K-1: ans.append(np.exp(r+q/2).mean(1))
 return np.stack(ans,axis=1)
def target(p): return np.diff(p,axis=1)[:,1:]
def err(f,t): return np.mean((f[:,5:]-t[:,5:])**2,axis=1)
def tune(y,t,sigma):
 out={}
 for name,grid,fn in [('kalman',np.logspace(-6,0,13),lambda q:kf(y,sigma,q)),('ema',[.05,.1,.2,.35,.5,.75,1.],lambda q:ema(y,q)),('particules_taux',[.005,.02,.08,.2,.5],lambda q:rate_pf(y,sigma,q,837))]:
  es=np.stack([err(fn(q),t).mean(0) for q in grid]); out[name]=[float(grid[i]) for i in es.argmin(0)]
 return out
def by_channel(fn,q): return np.stack([fn(q[j])[...,j] for j in range(2)],axis=-1)
def calc_cal(z,est,lo,hi,prob,ess):
 z=z[:,1:][:,5:]; est=est[:,5:]; lo=lo[:,5:]; hi=hi[:,5:]; prob=prob[:,5:]; y=z.sum(-1)>0; p=prob>.5; confident=(prob>.95)|(prob<.05)
 return [*np.sqrt(np.mean((est-z)**2,axis=(0,1))),*np.mean((z>=lo)&(z<=hi),axis=(0,1)),*np.mean(hi-lo,axis=(0,1)),np.mean((prob-y)**2),np.mean(confident),np.mean((p!=y)[confident]) if confident.any() else np.nan,ess]
def save(name,header,rows):
 with (OUT/name).open('w') as f: w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
def main():
 _,pval=truth(NOM,2026122210,64); z,p=truth(NOM,2026122211); ts=target(p); predrows=[]; calrows=[]; tuning=[]
 for j,sigma in enumerate([.01,.05]):
  yval=pval+np.random.default_rng(2026122230+j).normal(0,sigma,pval.shape); y=p+np.random.default_rng(2026122240+j).normal(0,sigma,p.shape); params=tune(yval,target(pval),sigma); print('tuning',sigma,params,flush=True)
  for name,q in params.items(): tuning.append([sigma,name,*q])
  est,lo,hi,prob,fc,ess=pf(y,NOM,sigma,2026122250+j); calrows.append(['nominal',sigma,'nominal',*calc_cal(z,est,lo,hi,prob,ess)])
  predictions={'organisation':fc,'persistance':np.maximum(np.diff(y,axis=1)[:,:-1],0),'kalman':by_channel(lambda q:kf(y,sigma,q),params['kalman']),'ema':by_channel(lambda q:ema(y,q),params['ema']),'particules_taux':by_channel(lambda q:rate_pf(y,sigma,q,2026122260+j),params['particules_taux'])}
  ref=err(fc,ts); rng=np.random.default_rng(2026122270+j); ix=rng.integers(N,size=(2000,N))
  for name,f in predictions.items():
   e=err(f,ts); rm=np.sqrt(e.mean(0)); delta=np.sqrt(e[ix].mean(1))-np.sqrt(ref[ix].mean(1)); ci=np.quantile(delta,[.025,.975],axis=0); predrows.append([sigma,name,*rm,*ci[:,0],*ci[:,1]])
  print('pred',predrows[-5:],flush=True)
  save('prediction.csv','sigma modele rmse_p2 rmse_p3 delta_lo_p2 delta_hi_p2 delta_lo_p3 delta_hi_p3',predrows);save('reglages.csv','sigma modele param_p2 param_p3',tuning)
  if sigma==.05:
   for i,(name,par) in enumerate(SCEN.items()):
    if name=='nominal': continue
    zz,pp=truth(par,2026122300+i); yy=pp+np.random.default_rng(2026122400+i).normal(0,sigma,pp.shape)
    for tag,model in [('nominal',NOM),('connu',par)]:
     ee,ll,hh,pr,ff,es=pf(yy,model,sigma,2026122500+i); row=[name,sigma,tag,*calc_cal(zz,ee,ll,hh,pr,es)]; calrows.append(row); print('cal',row,flush=True)
    save('calibration.csv','scenario sigma filtre rmse_u rmse_v couverture_u couverture_v largeur_u largeur_v brier fraction_confiante erreur_si_confiant ess',calrows)
   ee,ll,hh,pr,ff,es=pf(y,(.6,.05,1.,0.,0.),sigma,2026122250+j); row=['nominal_D_filtre_0.05',sigma,'sous_estime',*calc_cal(z,ee,ll,hh,pr,es)];calrows.append(row);print('cal',row,flush=True)
  save('calibration.csv','scenario sigma filtre rmse_u rmse_v couverture_u couverture_v largeur_u largeur_v brier fraction_confiante erreur_si_confiant ess',calrows)
if __name__=='__main__': main()
