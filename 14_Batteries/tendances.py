import csv,json,statistics,math,itertools
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
rows=json.load(open('mesures.json'))
def rank(x):
    return [sum(t<v for t in x)+(1+sum(t==v for t in x))/2 for v in x]
def rho(x,y):return statistics.correlation(rank(x),rank(y))
out=[]
for b in sorted(set(r['b'] for r in rows)):
 for h,m in [(3.8,3.6),(3.8,3.55),(3.85,3.65),(3.75,3.55),(3.8,3.65)]:
    rr=[r for r in rows if (r['b'],r['h'],r['m'])==(b,h,m)]
    assert len(rr)==32
    j=[r['j'] for r in rr]
    a=[b,h,m]
    for k in ['t','frac','heat','T']:
        a.append(round(rho(j,[r[k] for r in rr]),5))
    out.append(a)
    if h==3.8 and m==3.55:print(a)
with open('tendances.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['b','h','m','rho_t','rho_frac','rho_heat','rho_T']);w.writerows(out)
for r,k in itertools.product(rows,[.1,.5,2,10,352]):
    tm=r['frac']*r['t']
    assert math.isclose((tm/k)/(r['t']/k),r['frac'],abs_tol=1e-12)
print('3200 controles algebriques OK')
