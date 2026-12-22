import sys,time,numpy as np
import controles as c
import pilote as p
from pathlib import Path
O=Path(__file__).parent
if sys.argv[1]=='assemble':
 a=[np.load(O/f'lot_{i}.npz') for i in range(8)]
 y,f,r,e=[np.concatenate([b[k] for b in a]) for k in ['y','f','r','e']];secs=np.sum([b['secs'] for b in a],axis=0);rows=[]
 for i,(tag,ref) in enumerate([('AR_gelee',r),('ExtraTrees',e)]):
  row=[len(y),tag,*c.compare(f,ref,y),secs[0],secs[i+1]];rows.append(row);print(row)
 c.save('confirmation.csv',rows,'n reference gain lo hi rmse2 rmse3 ref2 ref3 secondes_pf secondes_ref')
else:
 opts,best,m,l=c.models()[.05]
 for i in map(int,sys.argv[1:]):
  _,lat,_=p.truth(64,51000+i,.05);y=p.obs(lat,.05,52000+i)
  t=time.perf_counter();f,*_=c.filt(y,.05,53000+i,1536);a=time.perf_counter()-t
  t=time.perf_counter();r=p.getpred(y,.05,opts,best['reference_validation']);b=time.perf_counter()-t
  t=time.perf_counter();e=c.treepred(y,m,l);d=time.perf_counter()-t
  np.savez_compressed(O/f'lot_{i}.npz',y=y,f=f,r=r,e=e,secs=[a,b,d]);print('lot',i,'seconds',a,b,d,flush=True)
