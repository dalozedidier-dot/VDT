import pandas as pd,numpy as np, json,subprocess,sys,hashlib
from pathlib import Path as P
base=P("controleVDT/11_Temporalisation/TOH6")
g=base/'endogene'
d=pd.read_csv(g/'D_sigma.csv')
assert len(d)==33 and not d.duplicated(['D','sigma','sigma_filtre','seed','horizon']).any()
e=pd.read_csv(g/'endogene.csv')
assert len(e)==108 and (e.loc[e.alpha==0,'ecart_absolu_z_sham']==0).all()
for n,k in [('toh6_reponses',18),('toh6_parametres',4)]:assert len(pd.read_csv(g/(n+'.csv')))==k
s=base/'signature'
for tag,n in [('-1',156),('1',156),('0',144),('0.1',144),('fine',72)]:
 a=pd.read_csv(s/f'seuil_{tag}.csv')
 assert len(a)==n and (a.loc[a.alpha==0,'paired_abs_z_sham']==0).all()
for tag,n in [('-1',108),('1',108),('fine',36)]:
 a=pd.read_csv(s/f'signature_{tag}.csv')
 assert len(a)==n and (a.n_hit==512).all() and np.isfinite(a.I_mean).all() and a.clock_max_abs_error.max()<1e-10
 a=pd.read_csv(s/f'contrastes_{tag}.csv')
 assert np.allclose(a.loc[a.alpha==0,'geometric_ratio'],1)
for name,n in [('cycle',15),('toh6_formes',30),('indirect_comparaisons',12),('indirect_diagnostic',36)]+[(f'indirect_{x}_{y}',12) for x in ['reponses','validation'] for y in ['0.01','0.05']]:
 assert len(pd.read_csv(s/(name+'.csv')))==n
print("TOH6 stored output checks OK")
a,b=[json.loads(P(k+'/06_Results/observations.json').read_bytes()) for k in ['controleVDT','execVDT']]
print("Roman",a['Roman']==b['Roman'],"Rubin",a['Rubin']['raw'],b['Rubin']['raw'],a['Rubin']['bands']==b['Rubin']['bands'],[k for k in a['sha256'] if a['sha256'][k]!=b['sha256'].get(k)])
tests=[]
for n in ['socle','acc','cosmo','enzmain','enz2','epi1','epi2']:
 r=[x.split(' ...')[0] for x in P('logVDT/'+n+'.log').read_text(encoding='utf8').splitlines() if x.startswith('test_')]
 print(n,len(r));tests.extend(r)
print('distinct',len(set(tests)))
for f in P('controleVDT').rglob('*js'):
 if f.suffix in ['.mjs','.cjs']:subprocess.run(['node','--check',str(f)],check=True);print(f,'OK')
