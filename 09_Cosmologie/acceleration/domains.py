"""Conditional two-region closure. No fit to individual void histories."""
import numpy as np
from scipy.integrate import cumulative_trapezoid
from scipy.linalg import solve_triangular


def expansion(x,f0,h,om,k=0):
    if k:
        # Contrast vanishes at early times. Integrate the same volume identity.
        d = (1-h)*np.exp(-k*x)
        f = 1-(1-f0)*np.exp(3*(1-h)*(-np.expm1(-k*x))/k)
        if f.min()<=0:
            raise ValueError("Void fraction becomes non-positive")
        g = np.exp(cumulative_trapezoid(2-4*(1-f)/f*d**2,x,initial=0))
        return f,g*(1+om*cumulative_trapezoid(np.exp(3*x)/g,x,initial=0))
    f = 1-(1-f0)*np.exp(3*(1-h)*x)
    if f.min()<=0:
        raise ValueError("Void fraction becomes non-positive")
    g = np.exp(2*x)*(f/f0)**(4*(1-h)/3)
    e2 = g*(1+om*cumulative_trapezoid(np.exp(3*x)/g,x,initial=0))
    return f,e2


def scan(s,c,bao,steps=4000):
    idx = np.flatnonzero(s.zHD<.5)
    d = s.iloc[idx]
    z = d.zHD.to_numpy()
    l = np.linalg.cholesky(c[np.ix_(idx,idx)])
    m = d.m_b_corr.to_numpy()-5*np.log10(1+d.zHEL.to_numpy())
    x = np.linspace(0,np.log(1.5),steps+1)
    models = [("coast",np.exp(2*x)),("flat_030",.30*np.exp(3*x)+.70)]
    params = []
    for om in [.25,.30,.35]:
        for f0 in np.arange(72,97,2)/100:
            for h in np.arange(0,81,5)/100:
                f,e2 = expansion(x,f0,h,om)
                models.append(("two",e2))
                params.append(dict(om=float(om),f0=float(f0),wall=float(h),
                                   f_end=float(f[-1]),q0=float(.5*om-2*(1-f0)/f0*(1-h)**2)))
    for k in (1,2):
        for h in np.arange(0,81,5)/100:
            models.append(("decay",expansion(x,.8,h,.30,k)[1]))
    for matter in np.linspace(.10,.50,17):
        models.append(("matter",matter*np.exp(3*x)+1-matter))
    for q in np.linspace(-.8,0,17):
        models.append(("q",np.exp(2*(1+q)*x)))
    residuals = []
    for name,e2 in models:
        chi = cumulative_trapezoid(np.exp(x)/np.sqrt(e2),x,initial=0)
        residuals.append(m-5*np.log10(np.interp(np.log1p(z),x,chi)))
    w = solve_triangular(l,np.array(residuals).T,lower=True)
    u = solve_triangular(l,np.ones(len(z)),lower=True)
    w -= np.outer(u,(u@w)/(u@u))
    scores = np.sum(w*w,axis=0)
    for record,score in zip(params,scores[2:2+len(params)],strict=True):
        record["chi2"] = float(score)
    def best(rows):
        return min(rows,key=lambda a:a["chi2"])
    for rec in params:
        tests = outside(rec,bao,steps=2000)["tests"]
        if len(tests)<2:
            continue
        rec["bao2"] = tests[1]["cumulative_chi2"]
        rec["joint"] = rec["chi2"] + rec["bao2"]
    valid = [p for p in params if "bao2" in p]
    comparison = {}
    for kind,values,loss in [("matter",np.linspace(.10,.50,17),scores[-34:-17]),
                             ("q",np.linspace(-.8,0,17),scores[-17:])]:
        i = int(np.argmin(loss))
        comparison[kind] = dict(value=values[i],chi2=loss[i],
            test=outside({kind:values[i]},bao)["tests"][1])
    for k,loss in [(1,scores[-68:-51]),(2,scores[-51:-34])]:
        i = int(np.argmin(loss))
        params_k = dict(f0=.8,wall=i/20,om=.30,k=k)
        comparison["growth"+str(k)] = dict(value=i/20,chi2=loss[i],
            test=outside(params_k,bao))
    return dict(matched=comparison,valid=len(valid),best_joint=min(valid,key=lambda r:r["joint"]),
                best_compatible=best([p for p in valid if p["bao2"]<=5.991]),
                n=len(z),coast=float(scores[0]),flat_030=float(scores[1]),
                grid_size=len(params),best=best(params),
                fixed=[best([p for p in params if p["f0"]==.8 and p["om"]==om])
                       for om in [.25,.30,.35]],
                article=next(p for p in params if p["f0"]==.8 and p["om"]==.30 and p["wall"]==0))


def outside(model,bao,steps=8000):
    """No fitted ruler. Test DM - (predicted DM/DH)*DH with its covariance."""
    from scipy.stats import chi2
    z,y,c = bao
    if model is not None and 'wall' in model:
        h,f0 = model["wall"],model["f0"]
        limit = -np.log1p(-f0)/(3*(1-h))
        k = model.get("k",0)
        if k:
            stop = np.expm1(-np.log1p(-k*limit)/k) if k*limit<1 else np.inf
        else:
            stop = np.expm1(limit)
    else:
        stop = np.inf
    n = int(np.sum(z<stop))
    if not n:
        return dict(stop=stop,tests=[])
    x = np.linspace(0,np.log1p(z[n-1]),steps+1)
    if model is None:
        e2 = .3*np.exp(3*x)+.7
    elif "matter" in model:
        e2 = model["matter"]*np.exp(3*x)+1-model["matter"]
    elif "q" in model:
        e2 = np.exp(2*(1+model["q"])*x)
    else:
        _,e2 = expansion(x,f0,h,model["om"],model.get("k",0))
    chi = cumulative_trapezoid(np.exp(x)/np.sqrt(e2),x,initial=0)
    ratio = np.interp(np.log1p(z[:n]),x,chi*np.sqrt(e2))
    a = np.eye(len(y))[:n].copy()
    a[np.arange(n),np.arange(n)+len(z)] = -ratio
    r = a@y
    v = a@c@a.T
    results = []
    for k in range(1,n+1):
        stat = r[:k]@np.linalg.solve(v[:k,:k],r[:k])
        results.append(dict(z=z[k-1],score=r[k-1]/np.sqrt(v[k-1,k-1]),
                            cumulative_chi2=stat,df=k,p=chi2.sf(stat,k)))
    return dict(stop=None if np.isinf(stop) else stop,tests=results)


def full_test(s,c,bao,model):
    """One BAO scale. Conditional Gaussian prediction for the held-out SN rows."""
    z,y,v = bao
    x = np.linspace(0,np.log1p(max(z.max(),s.zHD.max())),16001)
    if "matter" in model:
        e2 = 1+model["matter"]*np.expm1(3*x)
    else:
        _,e2 = expansion(x,model["f0"],model["wall"],model["om"],model["k"])
    chi = cumulative_trapezoid(np.exp(x)/np.sqrt(e2),x,initial=0)
    t = np.r_[np.interp(np.log1p(z),x,chi),np.interp(np.log1p(z),x,e2**-.5)]
    def cost(r,cov):
        l = np.linalg.cholesky(cov)
        w = solve_triangular(l,r,lower=True)
        return w@w
    w = np.linalg.solve(v,t)
    scale = (w@y)/(w@t)
    m = s.m_b_corr.to_numpy()-5*np.log10((1+s.zHEL.to_numpy())*
                                        np.interp(np.log1p(s.zHD),x,chi))
    train = s.zHD.to_numpy()<.5
    a = c[np.ix_(train,train)]
    b = c[np.ix_(~train,train)]
    one = np.ones(train.sum())
    u = np.linalg.solve(a,one)
    zero = (u@m[train])/(u@one)
    project = np.linalg.solve(a,b.T).T
    delta = m[~train]-zero-project@(m[train]-zero)
    h = 1-project@one
    cond = c[np.ix_(~train,~train)]-project@b.T+np.outer(h,h)/(u@one)
    return dict(sn_train_chi2=cost(m[train]-zero,a),bao_chi2=cost(y-scale*t,v),bao_scale=scale,
                sn_test_n=len(delta),sn_test_chi2=cost(delta,cond),
                ap6=outside(model,bao)["tests"][-1])


def local_test(f,h,om,k):
    d = 1-h
    b = (1-f)/f
    q = .5*om-2*b*d*d
    v = 1+b*d
    # Derivatives with respect to ln a, accelerations divided by H^2.
    return dict(void=v*v-v*(1+q)+b*k*d-3*b*d*d/f,
                wall=h*h-h*(1+q)-k*d,q0=q)
