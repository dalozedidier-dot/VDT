import numpy as np
import robustesse as m
# Additional check: same sample, more particles + finer step, simultaneous changes
z,p=m.truth(m.NOM,2026122211); rows=[]; high={}; arpred={}
for j,sigma in enumerate([.01,.05]):
 y=p+np.random.default_rng(2026122240+j).normal(0,sigma,p.shape)
 for P,step in [(768,.005)]:
  m.P=P; a=m.pf(y,m.NOM,sigma,2026122250+j,step)
  e,l,h,pr,fc,ess=a; high[sigma]=fc; row=[sigma,P,step,*m.calc_cal(z,e,l,h,pr,ess)];rows.append(row);print(row,flush=True)
 m.save('controle_resolution.csv','sigma particules ds rmse_u rmse_v couverture_u couverture_v largeur_u largeur_v brier fraction_confiante erreur_si_confiant ess',rows)
# Multivariate autoregressive regression on noisy increments, fitted to CLEAN future increments in a separate training sample.
# This privileged synthetic training target makes it a stronger benchmark, not a directly deployable physical method.
_,pt=m.truth(m.NOM,2026122212,128); _,pv=m.truth(m.NOM,2026122210,64)
def design(y,L):
 d=np.diff(y,axis=1); return np.stack([d[:,k-L+1:k+1,:].reshape(len(y),-1) for k in range(L-1,m.K-1)],axis=1)
def fit(x,t,penalty):
 x=x.reshape(-1,x.shape[-1]);t=t.reshape(-1,2); mu=x.mean(0); sd=x.std(0)+1e-8; xx=(x-mu)/sd; mt=t.mean(0); b=np.linalg.solve(xx.T@xx+penalty*np.eye(xx.shape[1]),xx.T@(t-mt));return mu,sd,mt,b
def predict(x,fit):
 mu,sd,mt,b=fit; return np.maximum((x-mu)/sd@b+mt,0)
rows=[]
for j,sig in enumerate([.01,.05]):
 yt=pt+np.random.default_rng(2026122280+j).normal(0,sig,pt.shape);yv=pv+np.random.default_rng(2026122230+j).normal(0,sig,pv.shape);y=p+np.random.default_rng(2026122240+j).normal(0,sig,p.shape); opts=[]
 for L in (1,2,3,5,6):
  for pen in (.1,10,100):
   f=fit(design(yt,L),m.target(pt)[:,L-1:],pen); e=np.mean((predict(design(yv,L),f)[:,6-L:]-m.target(pv)[:,5:])**2,axis=(0,1)); opts.append((e,L,pen,f))
 preds=[];params=[]
 for q in range(2):
  _,L,pen,f=min(opts,key=lambda x:x[0][q]);preds.append(predict(design(y,L),f)[:,6-L:,q]);params.extend([L,pen])
 arpred[sig]=np.stack(preds,axis=-1); rm=np.sqrt(np.mean((arpred[sig]-m.target(p)[:,5:])**2,axis=(0,1)));row=[sig,*params,*rm];rows.append(row);print('AR',row,flush=True)
m.save('autoregression.csv','sigma lags_p2 ridge_p2 lags_p3 ridge_p3 rmse_p2 rmse_p3',rows)

# Paired trajectory bootstrap for high-resolution structural filter versus alternatives.
import csv
with (m.OUT/'reglages.csv').open() as f:
 params={(float(r['sigma']),r['modele']):[float(r['param_p2']),float(r['param_p3'])] for r in csv.DictReader(f)}
rows=[]; m.P=192
for j,sig in enumerate([.01,.05]):
 y=p+np.random.default_rng(2026122240+j).normal(0,sig,p.shape); ts=m.target(p); ref=m.err(high[sig],ts); ix=np.random.default_rng(2026122270+j).integers(len(p),size=(2000,len(p)))
 pred={'organisation_768':high[sig][:,5:],'autoregression':arpred[sig],'kalman':m.by_channel(lambda q:m.kf(y,sig,q),params[sig,'kalman'])[:,5:],'ema':m.by_channel(lambda q:m.ema(y,q),params[sig,'ema'])[:,5:],'particules_taux_192':m.by_channel(lambda q:m.rate_pf(y,sig,q,2026122260+j),params[sig,'particules_taux'])[:,5:]}
 for name,f in pred.items():
  e=np.mean((f-ts[:,5:])**2,axis=1); d=np.sqrt(e[ix].mean(1))-np.sqrt(ref[ix].mean(1)); ci=np.quantile(d,[.025,.975],axis=0);row=[sig,name,*np.sqrt(e.mean(0)),*ci[:,0],*ci[:,1]];rows.append(row);print('comparison',row,flush=True)
m.save('prediction_resolution.csv','sigma modele rmse_p2 rmse_p3 delta_lo_p2 delta_hi_p2 delta_lo_p3 delta_hi_p3',rows)
