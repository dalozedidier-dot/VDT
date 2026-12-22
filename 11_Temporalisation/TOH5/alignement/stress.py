import numpy as np,pandas as pd,time
from pathlib import Path
import alignement as a
import pilote as p
import latent as l
O=Path(__file__).parent

def main():
 _,pt,_=p.truth(192,71000,.05);model=l.fit(p.obs(pt,.05,71002),4);rows=[];comp=[]
 for i,kind in enumerate(['tanh_rates','cross_drift','correlated','student5']):
  z,lat=a.truth(96,91600+i,kind);y=p.obs(lat,.05,91700+i)
  if not np.isfinite(y).all():raise RuntimeError('nonfinite truth '+kind)
  F={};A={};D={};E={};seconds={}
  for name in ['generic','phys','disc']:
   fs=[];aa=[];dd=[];ee=[];t=time.perf_counter()
   for j,yy in enumerate(np.array_split(y,2)):
    if name=='generic': f,b=a.generic(yy,model,91800+100*i+j,3072);b=a.inverse(b)
    else:
     f,b,eta,d=a.physical(yy,91800+100*i+j,3072,disc=name=='disc');dd.append(d);ee.append(eta)
    fs.append(f);aa.append(b)
   F[name]=np.concatenate(fs);A[name]=np.concatenate(aa);seconds[name]=time.perf_counter()-t
   if dd:D[name]=np.concatenate(dd);E[name]=np.concatenate(ee)
   if not np.isfinite(F[name]).all():raise RuntimeError('nonfinite prediction '+kind+' '+name)
   rm=np.sqrt(p.err(F[name],y).mean(0));align=a.eval_align(A[name][:,5:],z[:,6:p.K]);rows.append([kind,name,*rm,*align[:2],seconds[name],np.mean(D[name][:,5:]) if name in D else np.nan,np.mean(E[name][:,5:]) if name in E else np.nan]);print('stress',rows[-1],flush=True)
  for name in ['phys','disc']:
   comp.append([kind,name,'generic',*a.compare([F[name]],[F['generic']],y)[:3]])
  comp.append([kind,'disc','phys',*a.compare([F['disc']],[F['phys']],y)[:3]])
  a.save('stress.csv',rows,'scenario modele rmse2 rmse3 rmse_u rmse_v sec D_post eta_post');a.save('stress_comparaisons.csv',comp,'scenario modele reference gain lo hi');np.savez_compressed(O/f'stress_{kind}.npz',z=z,y=y,**{'pred_'+name:f for name,f in F.items()})
if __name__=='__main__':main()
