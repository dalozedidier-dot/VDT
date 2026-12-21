import numpy as np,csv
from pathlib import Path
N=2048; J=.6; D=.2; eps=.2

def run(ds,seed):
 rng=np.random.default_rng(seed); z=np.repeat([[-1.,-1.],[1.,1.]],N,axis=0); dt=.01
 for _ in range(round(20/dt)):
  z+=dt*(z-z**3+J*(z[:,::-1]-z))+np.sqrt(2*D*dt)*rng.normal(size=z.shape)
 labels=(z.sum(1)>0).astype(int); p=np.zeros((len(z),3)); cross=np.zeros(len(z),bool); engaged=cross.copy()
 for _ in range(round(eps/ds)):
  u,v=z.T; x=.05*np.exp(-p); b=z-z**3+J*(z[:,::-1]-z)+np.column_stack([x[:,0]**2-x[:,2]**2,x[:,1]**2-x[:,2]**2]); inv=np.exp(-u)
  p+=ds*np.exp(np.column_stack([np.zeros(len(z)),v-u,-2*u-v])); z+=ds*inv[:,None]*b+np.sqrt(2*D*ds*inv)[:,None]*rng.normal(size=z.shape)
  s=z.sum(1); cross|=(s>0)!=labels; engaged|=np.where(labels==0,s>=1,s<=-1)
 rows=[]
 for g in [0,1]:
  for name,m in [('debut',labels==g),('sans_franchissement',(labels==g)&~cross),('avec_franchissement',(labels==g)&cross)]:
   a=p[m,2]/eps; boot=a[rng.integers(len(a),size=(1000,len(a)))].mean(1); lo,hi=np.quantile(boot,[.025,.975]); rows.append([D,ds,seed,'AB'[g],name,len(a),a.mean(),lo,hi,cross[m].mean(),engaged[m].mean()])
 return rows
if __name__=='__main__':
 rows=run(.001,20261236)+run(.0005,20261238)
 with Path(__file__).with_name('horloge_interne.csv').open('w') as f:
  w=csv.writer(f);w.writerow('D ds seed groupe classement n moyenne IC95_bas IC95_haut frac_franchissement frac_engagement'.split());w.writerows(rows)
 for r in rows: print(r)
