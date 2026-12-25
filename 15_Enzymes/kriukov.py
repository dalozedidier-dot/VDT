"""Adaptation de SupplementaryFig12B*, DOI 10.4121/0ef4bcb9-09e0-4a74-9fa1-21d467f951f4.
Seul Nd est injecté. Concentrations internes en M, temps en s."""

from pathlib import Path

import numpy as np
import pandas as pd


def advance(state, rt, ndin, steps, feed=5e-6):
    if np.any(np.asarray(rt) <= 0) or np.any(np.asarray(ndin) < 0) or steps < 1:
        raise ValueError("Paramètres de flux invalides")
    n, g, x = state
    k = 1 / (60 * rt)
    e = np.exp(-k)
    u = (1 - e) / k
    trace = [x]
    for j in range(steps):
        # n libre plus les ions liés. Dérivée analytique du bilan de Nd.
        a = n / (1 + 118000 * g + 12000 * x)
        for _ in range(8):
            l = 118000 * a
            h = 8.8e8 * a * a
            z = 1 + l + h
            v = 1 + 12000 * a
            err = a + g * (l + 2 * h) / z + x * (1 - 1 / v) - n
            if max(abs(err)) < 1e-14:
                break
            a -= err / (
                1 + g * (118000 + 3.52e9 * a + 118000 * h) / z**2 + x * 12000 / v**2
            )
        assert max(abs(err)) < 1e-13 and min(a) >= -1e-15
        # eqdata(14) + eqdata(16) passifs, TrNd seul catalyseur
        ga = g * (1 + 110000 * a) / z
        xa = x * (1 - 1 / v)
        tot = ga + xa
        # intégration exacte du couple actif avec dilution en une seconde
        gain = (
            e * xa * ga * np.expm1(180 * tot * u) / (tot + xa * np.expm1(180 * tot * u))
        )
        g = e * g + (1 - e) * 1e-4 - gain
        x = e * x + (1 - e) * feed + gain
        n = e * n + (1 - e) * ndin
        trace.append(x)
    assert max(abs(g + x - (1e-4 + feed))) < 1e-13
    return (n, g, x), np.array(trace) * 1e6


def main():
    rt = np.arange(10, 61) / 5
    zero = rt * 0
    init = (zero, zero + 1e-4, zero + 5e-6)
    state, _pre = advance(init, rt, 0.0, 1800)
    state, _first = advance(state, rt, 0.001, 1800)
    state, rest = advance(state, rt, 0.0, 1800)
    future, second = advance(state, rt, 0.001, 1800)
    _, _last = advance(future, rt, 0.0, 1800)
    # Relance indépendante de la trajectoire complète
    actual = init
    full = []
    for level in [0, 0.001, 0, 0.001, 0]:
        actual, x = advance(actual, rt, level, 1800)
        full.append(x[:-1])
    trace = np.vstack(full)
    assert np.allclose(second[:-1], trace[5400:7200], rtol=0, atol=1e-8)
    # Panel contrefactuel distinct de la dose cible
    doses = np.array([0.2, 0.4, 0.6, 0.8, 1.2]) * 1e-3
    _, panel = advance(
        tuple(np.tile(z, 5) for z in state),
        np.tile(rt, 5),
        np.repeat(doses, len(rt)),
        1800,
    )
    cover = (panel[-301:].min(0).reshape(5, -1) >= 20).mean(0)
    match = (abs(rest[-301:] - 5).max(0) <= 1) & (
        abs(np.diff(rest[-301:], axis=0)).max(0) * 60 <= 0.1
    )
    out = pd.DataFrame(
        {
            "rt_min": rt,
            "lot": np.where(np.arange(51) % 3 == 1, "test", "train"),
            "tr90": rest[-1],
            "retour": match,
            "minimum2": trace[6900:7200].min(0),
            "pred_kin": second[1500:1800].min(0),
            "couverture": cover,
        }
    )
    out["y"] = (out.minimum2 >= 20).astype(int)
    out["p3"] = (out.pred_kin >= 20).astype(float)
    train = out.lot == "train"
    # Correction linéaire du résidu sur la couverture, apprentissage seul
    Z = np.c_[np.ones(len(rt)), cover]
    coef = np.linalg.lstsq(Z[train], (out.y - out.p3)[train], rcond=None)[0]
    out["p4"] = np.clip(out.p3 + Z @ coef, 0, 1)
    out["gain"] = (out.y - out.p3) ** 2 - (out.y - out.p4) ** 2
    out.to_csv(Path(__file__).with_name("kriukov12B.csv"), index=False)
    print(
        out.groupby(["lot", "retour"]).agg(
            {
                "y": ["size", "sum"],
                "gain": "mean",
                "couverture": ["min", "max"],
                "minimum2": ["min", "max"],
            }
        )
    )


if __name__ == "__main__":
    main()
