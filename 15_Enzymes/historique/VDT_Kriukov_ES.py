"""Independent exploratory reconstruction, not original authors' code.
Concentrations in mM, time in hours. KM=0.5 mM is an assumption;
k1 and k2 are not separately identified by the cited thesis table.
Python dependencies: numpy, scipy, Pillow.
"""
import numpy as np
from scipy.integrate import solve_ivp
D, g0, x0, k0, kc, ki, KM, I = 3.3, .156, .004, 1e-5, 34., 29600., .5, .008

def rhs(t, y, k1):
    x, g, i, c = y
    k2 = k1*KM-kc
    if k2 < 0: raise ValueError('negative dissociation rate')
    a, b, u, v, h = k0*g*g, k1*x*g, k2*c, kc*c, ki*x*i
    return [D*(x0-x)+a-b+u+2*v-h, D*(g0-g)-a-b+u, D*(I-i)-h, b-u-v-D*c]

def sim(y,k1,T=20,method='Radau'):
    s=solve_ivp(rhs,(0,T),y,args=(k1,),method=method,rtol=2e-9,atol=2e-12,dense_output=True)
    if not s.success: raise RuntimeError(s.message)
    return s

lo=[.00001,.156,.008,0]; hi=[.10,.04,0,0]
print('k1, x_low, x_high, complex_high (uM), fixed-free complex lifetime (min)')
for k in [100,200,1000,10000]:
    l=sim(lo,k).y[:,-1]; h=sim(hi,k).y[:,-1]
    print(k, *(round(z,6) for z in [1000*l[0],1000*h[0],1000*h[3],60/(k*KM+D)]))
k=200; h=sim(hi,k).y[:,-1]; l=sim(lo,k).y[:,-1]
print('Same free concentrations after pulse (95% of free enzyme removed), differing ES:')
for c in [0,h[3]/2,h[3]]:
    y=h.copy(); y[0]*=.05; y[3]=c
    s=sim(y,k)
    print('ES',c*1000,'free enzyme at 0, .25, 1, 2, 20 h',s.sol([0,.25,1,2,20])[0]*1000)
print('Matched total activated enzyme and total unconverted substrate, different ES:')
for frac in [0,.5,1.]:
    A=.004; c=A*frac; y=[A-c,h[1]+h[3]-c,h[2],c]
    s=sim(y,k); s2=sim(y,k,method='BDF')
    print('ES fraction',frac,'free enzyme (uM)',s.sol([0,.25,1,2,20])[0]*1000,'max solver diff (uM)',np.max(np.abs(s.sol([0,.25,1,2,20])-s2.sol([0,.25,1,2,20])))*1000)

# Extension exploratoire. Les concentrations numeriques sont rapportees a 1 mM.
from scipy.optimize import brentq
from scipy.special import xlogy
from scipy.linalg import expm
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
S=h[1]+h[3]
Kd=(k*KM-kc)/k
def state(A,f):
    return np.array([A*(1-f),S-A*f,h[2],A*f])
def phi(A,f):
    x,g,i,c=state(A,f)
    return sum(xlogy([x,g,c],[x,g,c*Kd])-[x,g,c])
with (root/'appariements.csv').open('w',newline='') as out:
    w=csv.writer(out)
    w.writerow(['A_uM','f','phi_mM','delta_phi_mM','X20_Radau_uM','X20_BDF_uM','max_abs_rhs_mM_h'])
    for j in range(40,48):
        A=j/10000
        delta=lambda f:phi(A,f)-phi(A,.01)
        other=brentq(delta,.2,.8,xtol=1e-14)
        for f in [.01,other]:
            y=state(A,f)
            end=[sim(y,k,20,m).y[:,-1] for m in ['Radau','BDF']]
            assert abs(delta(f))<1e-12 and max(abs(end[0]-end[1]))<1e-8
            w.writerow([1000*A,f,phi(A,f),delta(f),1000*end[0][0],1000*end[1][0],max(abs(np.array(rhs(20,end[0],k))))])
W=np.array([[-.07,.02,.05,0],[.02,-.07,0,.05],[.05,0,-2.05,2],[0,.05,2,-2.05]])
K=expm(W)*(np.arange(4)[:,None]%2!=np.arange(4)%2)
for n in [1,2,5,10,20]:
    r=np.linalg.matrix_power(K,n)@np.ones(4)
    print(n,100*r[[0,2]])
q=K.sum()/4
print(q,brentq(lambda p:p*np.log(p/q)+(1-p)*np.log((1-p)/(1-q))-np.log(2),q,.999999))
print('rayons',1-(2-np.array([.2,.9]))/np.e)
# Figure 4a Kriukov et al. 2024. Image PNG editeur, miniature 850 px.
# Origine x=79.5, 100 min=59.2 px. Ordonnees a 25 min de chaque palier.
from PIL import Image
import io,urllib.request
url='https://media.springernature.com/full/springer-static/image/art%3A10.1038%2Fs41467-024-52649-z/MediaObjects/41467_2024_52649_Fig4_HTML.png'
fig=root/'fig.png'
im=Image.open(fig if fig.exists() else io.BytesIO(urllib.request.urlopen(url,timeout=30).read()))
im.thumbnail((850,850))
pix=np.asarray(im.convert('L'))
def read(t):
    col=round(79.5+.592*t)
    y=np.where(pix[163:349,col]<130)[0]+163
    if not len(y): y=np.where(pix[163:349,col-1:col+2]<130)[0]+163
    return (350-np.median(y))*60/191
with (root/'figure4a.csv').open('w',newline='') as out:
    w=csv.writer(out)
    w.writerow(['Nd_mM','offset_min','t_up','t_down','up_uM','down_uM','down_minus_up_uM'])
    for j in range(2,7):
        for offset in [20,25,28]:
            t=30*(j+2)+offset
            u=30*(16-j)+offset
            w.writerow([j/10,offset,t,u,read(t),read(u),read(u)-read(t)])

