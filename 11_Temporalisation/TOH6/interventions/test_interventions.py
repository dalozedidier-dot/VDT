import sys
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.cross_decomposition import CCA
ROOT=Path(__file__).parent
SRC=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'temporalisation_alignement'
sys.path.insert(0,str(SRC))
import pilote as p, latent as l, alignement as al

def logrates(z):
 u,v=np.moveaxis(z,-1,0); return np.stack((v-u,-2*u-v),-1)
def cca_diag():
 r=np.load(SRC/'alignement_donnees.npz'); g=r['g'][0,:,5:]; t=r['z'][:,6:-1]; model=CCA(n_components=2).fit(g[:128].reshape(-1,2),t[:128].reshape(-1,2)); x,y=model.transform(g[128:].reshape(-1,2),t[128:].reshape(-1,2)); z=t[128:].reshape(-1,2); modes=np.stack((z.sum(1),z[:,1]-z[:,0]),1); rows=[]
 for i in range(2): rows.append([i+1,np.corrcoef(x[:,i],y[:,i])[0,1],*np.corrcoef(y[:,i],modes.T)[0,1:]])
 pd.DataFrame(rows,columns=['dimension','cca_test','r_sum','r_diff']).to_csv(ROOT/'cca_modes.csv',index=False); print('CCA',rows,flush=True)
def physical(z0,p0,delt,ds,M,seed):
 z=np.broadcast_to(z0[:,None,:]+delt,(len(z0),M,2)).copy(); x=np.broadcast_to(p0[:,None,:],z.shape).copy(); rng=np.random.default_rng(seed); out=[]
 for k in range(round(.5/ds)):
  u,v=np.moveaxis(z,-1,0); inv=np.exp(-u); xx=.05*np.exp(-x); x1=.05*np.exp(-(.6+k*ds)); b=z-z**3+.6*(z[...,::-1]-z)+np.stack((x1*x1-xx[...,1]**2,xx[...,0]**2-xx[...,1]**2),-1); x+=ds*np.exp(logrates(z)); z+=ds*inv[...,None]*b+np.sqrt(.1*ds*inv)[...,None]*rng.normal(size=z.shape)
  if k+1 in [round(t/ds) for t in [.05,.2,.5]]: out.append(logrates(z).mean(1))
 return np.stack(out,1)
def generic(z0,delt,params,M,seed):
 z=np.broadcast_to(logrates(z0+delt)[:,None,:],(len(z0),M,2)).copy(); rng=np.random.default_rng(seed);out=[]
 for k in range(10):
  z=l.evolve(z,params,1.,rng)
  if k+1 in [1,4,10]:out.append(z.mean(1))
 return np.stack(out,1)
def run():
 cca_diag(); z,x,_=p.truth(128,98100,.05); z0=z[:,12]; x0=x[:,12]; _,pt,_=p.truth(192,71000,.05); model=l.fit(p.obs(pt,.05,71002),4); pars=l.prepare(model[0]); res={}
 for name in ['reference','physique','generique']:
  rr=[]
  for j in range(2):
   delta=np.eye(2)[j]*.25
   if name=='reference': f=lambda d:physical(z0,x0,d,.005,512,98110+j)
   elif name=='physique':f=lambda d:physical(z0,x0,d,.01,256,98120+j)
   else:f=lambda d:generic(z0,d,pars,256,98130+j)
   rr.append((f(delta)-f(-delta))/.5)
  res[name]=np.stack(rr,-1); print('done',name,flush=True)
 A=np.array([[-1,1],[-2,-1.]]);res['persistance']=np.broadcast_to(A,res['reference'].shape)
 rows=[]; matrices=[]; rng=np.random.default_rng(98140);ix=rng.integers(len(z0),size=(2000,len(z0)))
 for name,r in res.items():
  for k,h in enumerate([.05,.2,.5]):
   m=r[:,k].mean(0);matrices.append([name,h,*m.ravel()]); e=((r[:,k]-res['reference'][:,k])**2).mean((1,2)); rm=np.sqrt(e.mean()); lo,hi=np.quantile(np.sqrt(e[ix].mean(1)),[.025,.975]); rows.append([name,h,rm,lo,hi])
 pd.DataFrame(rows,columns=['modele','horizon_s','rmse_reponse','lo','hi']).to_csv(ROOT/'reponses.csv',index=False);pd.DataFrame(matrices,columns=['modele','horizon_s','a_u','a_v','b_u','b_v']).to_csv(ROOT/'matrices.csv',index=False);np.savez_compressed(ROOT/'reponses.npz',z0=z0,x0=x0,**res);print(pd.read_csv(ROOT/'reponses.csv').to_string(index=False),flush=True)
 dprog=np.diff(x,axis=1); dt=p.H*np.exp(-z[:,:-1,0]); factor=.3+np.exp(z[:,:-1,0]/2); rate=dprog/dt[...,None]; rate1=p.H/dt; new=dt*factor; rate_w=dprog/new[...,None]; rate1_w=p.H/new; diff=np.max(np.abs(rate/rate1[...,None]-rate_w/rate1_w[...,None]));pd.DataFrame([[diff]],columns=['max_abs_difference_ratios']).to_csv(ROOT/'horloge.csv',index=False)
def dcheck():
 z,lat,_=p.truth(96,98150,.05);y=p.obs(lat,.05,98151);dds=[]
 for i,yy in enumerate(np.array_split(y,2)):
  _,_,_,d=al.physical(yy,98152+i,3072);dds.append(d[:,5:])
 d=np.concatenate(dds); r=np.random.default_rng(98160);ii=r.integers(len(d),size=(2000,len(d)));ci=np.quantile(d.mean(1)[ii].mean(1),[.025,.975]);pd.DataFrame([[d.mean(),*ci]],columns=['D_post_nominal','lo','hi']).to_csv(ROOT/'D_nominal.csv',index=False);print('D',d.mean(),ci,flush=True)
if __name__=='__main__':
 if len(sys.argv)>2 and sys.argv[2]=='D':dcheck()
 else:run()
