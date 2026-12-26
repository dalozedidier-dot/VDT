"""Contrôles prospectifs. Une ligne par unité, panel antérieur à la cible."""

import numpy as np
import pandas as pd
from scipy.stats import t
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def equivalence(a, b, margin, alpha=0.05):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if (
        min(len(a), len(b)) < 2
        or not 0 < alpha < 0.5
        or not np.isfinite(margin)
        or margin <= 0
        or any(x.ndim != 1 or not np.isfinite(x).all() for x in (a, b))
    ):
        raise ValueError("échantillons")
    x, y = [np.var(g, ddof=1) / len(g) for g in (a, b)]
    if x + y <= 0:
        raise ValueError("variance")
    df = (x + y) ** 2 / (x * x / (len(a) - 1) + y * y / (len(b) - 1))
    e = t.ppf(1 - alpha, df) * np.sqrt(x + y)
    z = a.mean() - b.mean()
    return z - e, z + e, abs(z) + e < margin


def history(panel, cutoff):
    a = np.asarray(panel, float)
    if (
        a.ndim != 2
        or a.shape[1] < 3
        or not 0 < cutoff <= 1
        or not np.isfinite(a).all()
        or a.min() < 0
        or a.max() > 1
    ):
        raise ValueError("suivi")
    if np.any(a[:, 0] < cutoff):
        raise ValueError("état initial")
    loss = (a[:, 1:-1] < cutoff).any(1)
    back = loss & (a[:, -1] >= cutoff)
    return (
        int(loss.sum()),
        int(back.sum()),
        back.sum() / loss.sum() if loss.any() else np.nan,
    )


def model():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))


def cp(train, test, features, challenges, p):
    predictions = []
    for c in challenges:
        if set(train[c]) != {0, 1}:
            raise ValueError("défi non estimable")
        predictions.append(
            model().fit(train[features], train[c]).predict_proba(test[features])[:, 1]
        )
    return (np.asarray(predictions) >= p).mean(0)


def nested(df, p=0.5):
    cols = ["etat", "histoire", "chromatine", "variation"]
    challenges = [c for c in df if c.startswith("defi_")]
    if (
        not challenges
        or not 0 < p < 1
        or df.serie.nunique() < 4
        or df.unite.duplicated().any()
        or df.isna().any().any()
    ):
        raise ValueError("unités")
    if (
        not (df.temps_panel < df.temps_cible).all()
        or not np.isfinite(df[cols]).all().all()
    ):
        raise ValueError("temporalité")
    if not df[challenges + ["issue"]].isin([0, 1]).all().all():
        raise ValueError("codage")
    rows = []
    for outer in df.serie.unique():
        a = df[df.serie != outer].copy()
        b = df[df.serie == outer].copy()
        for inner in a.serie.unique():
            ok = a.serie == inner
            a.loc[ok, "cp"] = cp(a[~ok], a[ok], cols, challenges, p)
        b["cp"] = cp(a, b, cols, challenges, p)
        for i, use in enumerate([cols[:1], cols[:2], cols[::2], cols, cols + ["cp"]]):
            pred = model().fit(a[use], a.issue).predict_proba(b[use])[:, 1]
            for unit, pr in zip(b.unite, pred):
                rows.append((outer, unit, i, pr))
    return pd.DataFrame(rows, columns=["serie", "unite", "modele", "proba"])
