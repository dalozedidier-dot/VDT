import numpy as np,pandas as pd
from pathlib import Path
import toh6_reference as m
O=Path(__file__).parent
r=np.load(O/'reference_reponses.npz');z,x=r['z0'],r['x0'];ref=r['oracle']

def features(z,x,kind):
 c=z[...,::-1]-z;f=x[...,:2]**2-x[...,2,None]**2;terms=[z,z**3,c,f]
 if kind=='quintique':terms[1]=z**5
 if kind=='feedback_lineaire':terms[3]=x[...,:2]-x[...,2,None]
 if kind=='sans_feedback':terms.pop(3)
 if kind=='sans_couplage':terms.pop(2)
 return np.stack(terms,-1)
def fit(z,x,y,kind):
 A=features(z,x,kind);b=np.linalg.lstsq(A.reshape(-1,A.shape[-1]),y.ravel(),rcond=None)[0]
 def pred(z,x):return features(z,x,kind)@b
 dh=m.DT/2*np.mean((y-pred(z,x))**2);return pred,dh,b

def main():
 rows=[];coef=[];out={};ix=np.random.default_rng(105001).integers(len(z),size=(2000,len(z)))
 for inter,name in [(False,'obs'),(True,'int')]:
  a=m.data(inter,103000);base=r['generique_'+name];e0=((base-ref)**2).mean((2,3))
  for kind in ['correct','quintique','feedback_lineaire','sans_feedback','sans_couplage']:
   f,d,b=fit(*a,kind);coef.append([name,kind,d,str(b.tolist())]);arr=[];cl=0
   for j in range(2):
    delta=np.eye(2)[j]*.25;aa,c1=m.propagate(z,x,delta,f,d,.01,128,103030+j);bb,c2=m.propagate(z,x,-delta,f,d,.01,128,103030+j);arr.append((aa-bb)/.5);cl+=c1+c2
   pred=np.stack(arr,-1);out[kind+'_'+name]=pred;e=((pred-ref)**2).mean((2,3));rm=np.sqrt(e.mean(0));diff=np.sqrt(e0[ix].mean(1))-np.sqrt(e[ix].mean(1));lo,hi=np.quantile(diff,[.025,.975],axis=0)
   for k,h in enumerate([.05,.2,.5]):rows.append([name,kind,h,rm[k],np.sqrt(e0.mean(0))[k],1-rm[k]/np.sqrt(e0.mean(0))[k],lo[k],hi[k],cl])
   print(name,kind,rm,flush=True)
 pd.DataFrame(rows,columns='train forme horizon_t rmse rmse_generique gain_vs_generique diff_lo diff_hi clips'.split()).to_csv(O/'toh6_formes.csv',index=False);pd.DataFrame(coef,columns='train forme D_estime coefficients'.split()).to_csv(O/'toh6_formes_parametres.csv',index=False);np.savez_compressed(O/'toh6_formes_reponses.npz',**out)
if __name__=='__main__':main()
