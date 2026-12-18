import numpy as np


def coverage(prob, weights, p):
    x, w = map(np.asarray, (prob, weights))
    if (not 0 < p <= 1 or x.shape != w.shape or x.ndim != 1 or not x.size
            or not np.all((0 <= x) & (x <= 1) & np.isfinite(w) & (w > 0))):
        raise ValueError("Panel invalide")
    return float(np.average(x >= p, weights=w))


def reach(kernel, domain, target, n):
    # actions x départs x destinations, mêmes actions disponibles en chaque état
    P = np.asarray(kernel, float)
    if P.ndim == 2:
        P = P[None]
    if (P.ndim != 3 or not P.size or P.shape[1] != P.shape[2] or n < 0
            or np.any(P < 0) or not np.allclose(P.sum(2), 1, atol=1e-12, rtol=0)):
        raise ValueError("Noyau ou horizon invalide")
    states = np.arange(P.shape[1])
    keep = np.isin(states, domain)
    v = (keep & np.isin(states, target)).astype(float)
    for _ in range(n):
        v = keep * (P @ v).max(axis=0)
    return v


def examples():
    out = {}
    for name, P, panel in [('A', [[.7,.3,0],[.8,.2,0],[0,0,1]], [1,1,0,0]),
                           ('B', [[.9,.1,0],[0,.9,.1],[0,0,1]], [1]*4)]:
        H, K = [0], [0,1]
        out[name] = dict(Cp=coverage(panel, [1]*4, .8), V_E1=panel[0],
                         maintien=reach(P,H,H,1)[0], retour=reach(P,K,H,1)[1],
                         Mpath=reach(P,H,H,2)[0], Mend=reach(P,K,H,2)[0],
                         Vpros=reach(P,K,K,2)[0])
    return out
