from pathlib import Path
import numpy as np,pandas as pd
O=Path(__file__).parent
N=512; J=.6

def run(D,alpha,dt,seed):
 rng=np.random.default_rng(seed);z=np.full((3,N,2),-1.);x=np.broadcast_to(np.array([[.05,.05,.05],[1.,1.,.05],[.05,.05,np.sqrt(2.)]])[:,None,:],(3,N,3)).copy();rows=[]
 def step(z,x):
  u,v=np.moveaxis(z,-1,0);rates=np.exp(np.stack([u,v,-u-v],-1));x2=x*x; b=z-z**3+J*(z[...,::-1]-z)+alpha*(x2[...,:2]-x2[...,2,None]);z=z+dt*b+np.sqrt(2*D*dt)*rng.normal(size=(1,N,2));x=x*np.exp(-dt*rates);return z,x
 for k in range(round(2/dt)):z,x=step(z,x)
 x[:]=.05
 for k in range(round(20/dt)+1):
  if k in [round(t/dt) for t in (0,1,5,20)]:
   s=z.sum(-1);b=-2*z[...,0]-z[...,1];
   for j,name in enumerate(['sham','activite_12','activite_3']):rows.append([D,alpha,dt,k*dt,name,s[j].mean(),np.mean(s[j]>0),b[j].mean(),np.mean(np.abs(z[j]-z[0])),np.mean((s[j]>0)!=(s[0]>0))])
  if k<round(20/dt):z,x=step(z,x)
 return rows

def main():
 rows=[]
 for D in [0,.03]:
  for a in [0,1,5,20]:
   rows+=run(D,a,.005,102000);print(D,a,rows[-3:],flush=True)
 rows+=run(.03,20,.0025,102001)
 pd.DataFrame(rows,columns='D alpha dt horizon histoire somme_moyenne fraction_B b_moyen ecart_absolu_z_sham fraction_bassin_diff_sham'.split()).to_csv(O/'endogene.csv',index=False)
if __name__=='__main__':main()
