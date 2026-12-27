import pandas as pd,numpy as np,sys,json,subprocess,hashlib
from pathlib import Path as P
a=P('controleVDT'); b=P('execVDT')
sys.path.insert(0,str(a/'05_Code'))
from sky import spatial
for k in ['gaia','gaia3','eu']:
 f=b/'cache'/('retrygaia' if k=='gaia' else 'sky/'+k+'.csv')
 r=spatial('gaia' if k=='gaia3' else k,f)
 print(k,r==json.loads((a/'06_Results/run.json').read_bytes())['sky'][k],r,flush=True)
for f in list((a/'11_Temporalisation').rglob('*.csv'))+[a/'14_Batteries/orbites.csv']+list(P('epinew').glob('*.csv')):
 g=b/f.relative_to(a) if a in f.parents else P('ctrl3/experiments/epigenetic_memory/results')/f.name
 if f.read_bytes()==g.read_bytes():continue
 x,y=pd.read_csv(f),pd.read_csv(g)
 try:pd.testing.assert_frame_equal(x,y,rtol=1e-8,atol=1e-10);print(f,'OK')
 except Exception as e:
  print(f,str(e)[:160])
  for c in x.select_dtypes('number'):
   d=(x[c]-y[c]).abs().max()
   if d>1e-9:print(c,d)
