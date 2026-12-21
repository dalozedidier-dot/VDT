import numpy as np,csv
from test_filtre import truth,H
rows=[]
for i,D in enumerate([.1,.2]):
 z,p=truth(D,202612210+i)
 for j,sigma in enumerate([.01,.05]):
  y=p+np.random.default_rng(202612220+i*10+j).normal(0,sigma,p.shape)
  r=np.diff(y,axis=1)/H; valid=(r>0).all(-1); q=np.log(np.maximum(r,1e-4)); a,b=q[:,:,0],q[:,:,1]; e=np.stack([-(a+b)/3,(2*a-b)/3],axis=-1)-z[:,1:]; e=e[:,5:]; valid=valid[:,5:]; rm=np.sqrt(np.mean(e**2,axis=(0,1))); bias=e.mean((0,1)); rows.append([D,sigma,1-valid.mean(),*rm,*bias])
with open('inversion_directe.csv','w') as f:
 w=csv.writer(f);w.writerow(['D','sigma','fraction_invalid','rmse_u','rmse_v','bias_u','bias_v']);w.writerows(rows)
