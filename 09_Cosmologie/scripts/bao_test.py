"""Integrated flat FLRW consistency checks. All distances in sound horizon units."""
from pathlib import Path
import json
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.integrate import quad
from scipy.stats import chi2, ncx2
from scipy.optimize import brentq

BASE = Path(__file__).resolve().parents[1] / "bao"


def read(base=BASE):
    name = "desi_gaussian_bao_ALL_GCcomb_"
    rows = np.loadtxt(base / (name+"mean.txt"), dtype=str, skiprows=1)
    cov = np.loadtxt(base / (name+"cov.txt"))
    return arrange(rows, cov)


def arrange(rows, cov):
    if (rows.shape != (13, 3) or cov.shape != (13, 13)
            or not np.isfinite(cov).all() or not np.allclose(cov, cov.T, atol=1e-12, rtol=0)):
        raise ValueError("Invalid BAO tables")
    np.linalg.cholesky(cov)
    idx = {(float(z), label): i for i, (z, _, label) in enumerate(rows)}
    z = np.array(sorted(x for x, label in idx if label == "DM_over_rs"))
    keys = [(x, k+"_over_rs") for k in ("DM", "DH") for x in z]
    if len(z) != 6 or set(idx) != set(keys) | {(.295, "DV_over_rs")}:
        raise ValueError("Missing or repeated BAO label")
    order = [idx[key] for key in keys]
    y = rows[order, 1].astype(float)
    if not np.all(np.isfinite(y) & (y > 0)) or not np.all(np.diff(z) > 0):
        raise ValueError("Invalid BAO measurements")
    return z, y, cov[np.ix_(order, order)]


def operator(z, method):
    eye = np.eye(len(z))
    if method == "trap":
        weights = np.diff(z)[:, None]*(eye[:-1]+eye[1:])/2
    elif method == "natural":
        f = CubicSpline(z, eye, bc_type="natural").antiderivative()
        weights = np.diff(f(z), axis=0)
    else:
        raise ValueError(method)
    return np.hstack((np.diff(eye, axis=0), -weights))


def statistic(r, c):
    w = np.linalg.solve(np.linalg.cholesky(c), r)
    return float(w@w), float(chi2.sf(w@w, len(r)))


def analyze(z, y, cov, method):
    a = operator(z, method)
    r, c = a@y, a@cov@a.T
    q, p = statistic(r, c)
    # Independent Gaussian draws in measurement space, centered on the exact null.
    noise = np.random.default_rng(20261219).standard_normal((100000, len(y)))
    draws = noise @ np.linalg.cholesky(cov).T @ a.T
    white = np.linalg.solve(np.linalg.cholesky(c), draws.T)
    qs = np.sum(white**2, axis=0)
    critical = chi2.isf(.05, len(r))
    # Power for a fixed coherent offset in all integrated increments.
    template = -a[:, len(z):] @ y[len(z):]
    strength = statistic(template, c)[0]
    threshold = brentq(lambda b: ncx2.sf(critical, len(r), b*b*strength)-.8, 0, 10)
    bias = {}
    for om in (.2, .25, .3, .35, .4):
        def dh(x):
            return 1/np.sqrt(om*(1+x)**3 + 1-om)
        truth = np.array([quad(dh, l, u)[0] for l, u in zip(z[:-1], z[1:])])
        bias[str(om)] = 100*(-a[:, len(z):]@dh(z)/truth-1)
    return dict(chi2=q, p=p, residual=r, covariance=c, sigma=np.sqrt(c.diagonal()),
                mc_p=np.mean(qs >= q), false_positive=np.mean(qs > critical),
                power80_fraction=threshold, quadrature_bias_percent=bias)


def report():
    z, y, cov = read()
    result = {}
    for method in ("trap", "natural"):
        out = analyze(z, y, cov, method)
        out["omit_redshift_p"] = {}
        for i, value in enumerate(z):
            keep = np.delete(np.arange(len(z)), i)
            mask = np.r_[keep, keep+len(z)]
            a = operator(z[keep], method)
            out["omit_redshift_p"][str(value)] = statistic(
                a@y[mask], a@cov[np.ix_(mask, mask)]@a.T)[1]
        result[method] = out
    return result


if __name__ == "__main__":
    print(json.dumps(report(), default=lambda x: x.tolist(), indent=2, allow_nan=False))
