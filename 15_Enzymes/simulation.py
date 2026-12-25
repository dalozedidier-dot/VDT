"""Python 3, numpy, scipy. Unités mM, h. A affiché en µM."""

import csv
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import xlogy

out = Path(__file__).parent
D = 3.3


def run(y, k=200, K=0.5, cat=34, r=0, T=20, method="LSODA", mm=False):
    if (
        not np.all(np.isfinite([k, K, cat, r, T]))
        or min(k, K, T) <= 0
        or min(cat, r) < 0
        or k * K < cat
    ):
        raise ValueError("Cinétique invalide")
    if np.shape(y) != (5,) or not np.isfinite(y).all() or min(y) < 0:
        raise ValueError("État initial invalide")

    def fun(t, y):
        x, g, i, c, j = y
        a = 1e-5 * g * g
        b = k * x * g
        u = (k * K - cat) * c
        v = cat * c
        h = 29600 * x * i - r * j
        if mm:
            a += cat * x * g / (K + g)
            b = u = v = 0
        return [
            D * (0.004 - x) + a - b + u + 2 * v - h,
            D * (0.156 - g) - a - b + u,
            D * (0.008 - i) - h,
            b - u - v - D * c,
            h - D * j,
        ]

    s = solve_ivp(
        fun, (0, T), y, rtol=2e-9, atol=2e-12, method=method, dense_output=True
    )
    assert s.success and s.y.min() > -1e-8
    return s


ref = run([0.1, 0.04, 0, 0, 0]).y[:, -1]
S = ref[1] + ref[3]
I = ref[2]


def pair(A, k, K, cat, r, m):
    if (
        not np.isfinite([A, k, K, cat, r, m]).all()
        or min(A, k, K, m) <= 0
        or min(cat, r) < 0
        or A > S * m
        or k * K <= cat
    ):
        raise ValueError("Appariement invalide")
    kd = K - cat / k

    def y(f):
        return np.array([A * (1 - f), S * m - A * f, I, A * f, 0.0])

    def phi(f):
        x, g, _i, c, _j = y(f)
        return sum(xlogy([x, g, c], [x, g, c * kd]) - [x, g, c])

    a = 0.01
    f0 = brentq(lambda f: A * f * kd - (A - A * f) * (S * m - A * f), 0, 1)
    if f0 <= a or phi(1) < phi(a):
        return None
    b = brentq(lambda f: phi(f) - phi(a), f0, 1, xtol=1e-14)
    assert abs(phi(a) - phi(b)) < 1e-12
    return y(a), y(b), b, phi(a), phi(b)


cases = {
    "base": (200, 0.5, 34, 0, 1),
    "KM040": (200, 0.4, 34, 0, 1),
    "KM045": (200, 0.45, 34, 0, 1),
    "KM055": (200, 0.55, 34, 0, 1),
    "KM060": (200, 0.6, 34, 0, 1),
    "k100": (100, 0.5, 34, 0, 1),
    "k400": (400, 0.5, 34, 0, 1),
    "k1000": (1000, 0.5, 34, 0, 1),
    "cat30": (200, 0.5, 30, 0, 1),
    "cat38": (200, 0.5, 38, 0, 1),
    "S080": (200, 0.5, 34, 0, 0.8),
    "S120": (200, 0.5, 34, 0, 1.2),
    "off001": (200, 0.5, 34, 0.01, 1),
    "off01": (200, 0.5, 34, 0.1, 1),
    "off1": (200, 0.5, 34, 1, 1),
    "off10": (200, 0.5, 34, 10, 1),
    "k2fix100": (100, 1, 34, 0, 1),
    "k2fix400": (400, 0.25, 34, 0, 1),
    "STI": (200, 0.5, 34, 0.0296, 1),
}


def main():
    print("S,I", S, I)
    with open(out / "sensibilite.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "scenario",
                "k1",
                "KM",
                "kcat",
                "koff",
                "Sfactor",
                "k2",
                "A_uM",
                "fraction_B",
                "phi_A",
                "phi_B",
                "xA20_uM",
                "xB20_uM",
                "xA40_uM",
                "xB40_uM",
                "delta20_uM",
            ]
        )
        for label, args in cases.items():
            k, K, cat, _r, _m = args
            for A in np.linspace(0.003, 0.006, 61):
                pp = pair(A, *args)
                row = [label, *args, k * K - cat, A * 1000]
                if pp is None:
                    w.writerow(row + [""] * 8)
                    continue
                a, b, frac, p, q = pp
                x, z = [run(y, *args[:4], T=40).sol([20, 40])[0] * 1000 for y in (a, b)]
                w.writerow(row + [frac, p, q, x[0], z[0], x[1], z[1], z[0] - x[0]])
    with open(out / "panel.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            ["A_uM", "modele", "dI_uM", "T_h", "x_uM", "x_min_15min", "succes30"]
        )
        for A in [0.004, 0.0043, 0.0046]:
            a, b, *_ = pair(A, *cases["base"])
            for name, y in [("A", a), ("B", b), ("MM", [A, S, I, 0.0, 0.0])]:
                for di in np.arange(0, 2.01, 0.1):
                    v = np.array(y)
                    v[2] += di / 1000
                    s = run(v, mm=name == "MM")
                    for t in [1, 2, 4, 8, 20]:
                        x = s.sol(np.linspace(t - 0.25, t, 61))[0] * 1000
                        w.writerow(
                            [1000 * A, name, di, t, x[-1], min(x), int(min(x) >= 30)]
                        )
    with open(out / "controle.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["A_uM", "prep", "LSODA", "BDF", "Radau", "MM"])
        for A in [0.004, 0.0043, 0.0046]:
            for i, y in enumerate(pair(A, *cases["base"])[:2]):
                w.writerow(
                    [
                        1000 * A,
                        i,
                        *[
                            run(y, method=method).y[0, -1] * 1000
                            for method in ["LSODA", "BDF", "Radau"]
                        ],
                        run([A, S, I, 0.0, 0.0], mm=True).y[0, -1] * 1000,
                    ]
                )


if __name__ == "__main__":
    main()
