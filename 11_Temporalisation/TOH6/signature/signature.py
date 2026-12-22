import sys,numpy as np,pandas as pd
from pathlib import Path
O=Path(__file__).parent; N=512; J=.6
PREP=np.array([[.05,.05,.05],[1.,1.,.05],[.05,.05,np.sqrt(2.)]])
NAMES=['sham','activite_12','activite_3']; EPS=np.array([.05,.2,.5])
def step(z,x,alpha,D,dt,rng):
 u,v=np.moveaxis(z,-1,0);rates=np.exp(np.stack([u,v,-u-v],-1));x2=x*x
 b=z-z*z*z+J*(z[...,::-1]-z)+alpha*(x2[...,:2]-x2[...,2,None]);return z+dt*b+np.sqrt(2*D*dt)*rng.normal(size=(1,z.shape[1],2)),x*np.exp(-dt*rates)
def evolve(z,alpha,D,dt,rng):
 x=np.broadcast_to(PREP[:,None,:],(3,z.shape[1],3)).copy()
 for _ in range(round(2/dt)):z,x=step(z,x,alpha,D,dt,rng)
 x[:]=.05;snap={0:z.copy()}
 for k in range(1,round(20/dt)+1):
  z,x=step(z,x,alpha,D,dt,rng)
  if k in [round(t/dt) for t in (1,5,20)]:snap[round(k*dt)]=z.copy()
 return snap
def wilson(k,n):
 p=k/n;v=1.95996398454;den=1+v*v/n;mid=(p+v*v/(2*n))/den;half=v*np.sqrt(p*(1-p)/n+v*v/(4*n*n))/den;return [mid-half,mid+half]
def probe(z,alpha,D,dt,seed):
 rng=np.random.default_rng(seed);z=z.copy();x=np.full(z.shape[:-1]+(3,),.05);pp=np.zeros_like(x);out=np.full(z.shape[:-1]+(3,),np.nan);times=out.copy();clock=out.copy();th=np.zeros(z.shape[:-1]);err=0.
 for k in range(round(20/dt)):
  u,v=np.moveaxis(z,-1,0);f=.3+np.exp(u/2);zn,xn=step(z,x,alpha,D,dt,rng);dp=np.log(x)-np.log(xn);pn=pp+dp;dtalt=dt*f
  ratio=dp[...,2]/dp[...,0];other=(dp[...,2]/dtalt)/(dp[...,0]/dtalt);err=max(err,float(np.max(np.abs(ratio-other))))
  for i,e in enumerate(EPS):
   sel=np.isnan(out[...,i])&(pn[...,0]>=e);frac=(e-pp[...,0])/dp[...,0];out[...,i][sel]=((pp[...,2]+frac*dp[...,2])/e)[sel];times[...,i][sel]=((k+frac)*dt)[sel];clock[...,i][sel]=(th+frac*dtalt)[sel]
  z,x,pp=zn,xn,pn;th+=dtalt
  if np.isfinite(out).all():break
 return out,times,clock,err
def main(tag):
 grid=[];sign=[];pairs=[];cyc=[]
 cfgs={str(ini):[(.03,a,ini,.005,104001) for a in [0,1,1.25,1.5,1.75,2,2.25,2.5,3,3.5,4,5,20]] for ini in [-1,1]}
 cfgs.update({str(D):[(D,a,ini,.005,104001) for a in [0,1,2,3,5,20] for ini in [-1,1]] for D in [0,.1]})
 cfgs['fine']=[(.03,a,ini,.0025,104002) for a in [2,3,5] for ini in [-1,1]];cfgs['cycle']=[]
 for D,a,ini,dt,seed in cfgs[tag]:
  rng=np.random.default_rng(seed);snap=evolve(np.full((3,N,2),float(ini)),a,D,dt,rng)
  for h,z in snap.items():
   for j,name in enumerate(NAMES):
    s=z[j].sum(1);k=int((s>0).sum());grid.append([D,a,ini,dt,h,name,N,k,k/N,*wilson(k,N),*z[j].mean(0),*np.quantile(s,[.05,.5,.95]),np.mean(np.abs(z[j]-z[0]))])
  if D==.03 and a in [0,1,2,3,5,20] and (dt==.005 or a==5):
   for h in [0,20]:
    I,T,C,err=probe(snap[h],a,D,dt,104100+h);rngb=np.random.default_rng(104200+h);ix=rngb.integers(N,size=(2000,N))
    for i,e in enumerate(EPS):
     for j,name in enumerate(NAMES):
      v=I[j,:,i];sign.append([D,a,ini,dt,h,e,name,np.isfinite(v).sum(),np.nanmean(v),np.nanmedian(v),*np.nanquantile(v,[.05,.95]),np.nanmean(T[j,:,i]),np.nanmean(C[j,:,i]),err])
      if j:
       b=np.log(v/I[0,:,i]);b=b[np.isfinite(b)];ib=ix if len(b)==N else rngb.integers(len(b),size=(2000,len(b)));lo,hi=np.quantile(b[ib].mean(1),[.025,.975]);pairs.append([D,a,ini,dt,h,e,name,len(b),b.mean(),np.exp(b.mean()),np.exp(lo),np.exp(hi),np.mean(b>0)])
  print('grid',D,a,ini,dt,flush=True)
 if grid:pd.DataFrame(grid,columns='D alpha initial dt horizon histoire n n_B fraction_B lo_B hi_B u_mean v_mean sum_q05 sum_median sum_q95 paired_abs_z_sham'.split()).to_csv(O/f'seuil_{tag}.csv',index=False)
 if sign:
  pd.DataFrame(sign,columns='D alpha initial dt horizon epsilon histoire n_hit I_mean I_median I_q05 I_q95 t_mean theta_mean clock_max_abs_error'.split()).to_csv(O/f'signature_{tag}.csv',index=False)
  pd.DataFrame(pairs,columns='D alpha initial dt horizon epsilon histoire n log_ratio_mean geometric_ratio lo hi fraction_ratio_gt1'.split()).to_csv(O/f'contrastes_{tag}.csv',index=False)
 if tag=='cycle':
  for a in [0,2,3,5,20]:
   rng=np.random.default_rng(104300);first=evolve(np.full((3,N,2),-1.),a,.03,.005,rng)[20][1];b1=first.sum(1)>0;second=evolve(np.broadcast_to(first,(3,N,2)).copy(),a,.03,.005,rng)[20]
   for j,name in enumerate(NAMES):
    A=second[j].sum(1)<0;k=int((b1&A).sum());cyc.append([a,name,N,int(b1.sum()),int(A.sum()),k,k/N,k/max(1,b1.sum()) if b1.any() else np.nan,*wilson(k,N)])
  pd.DataFrame(cyc,columns='alpha seconde_preparation n premier_B final_A cycle_B_A fraction_cycle fraction_retour_conditionnelle lo_cycle hi_cycle'.split()).to_csv(O/'cycle.csv',index=False)
if __name__=='__main__':main(sys.argv[1])
