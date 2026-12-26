"""Outils VDT pour des mesures longitudinales indépendantes des issues à prédire."""

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def probabilities(x):
    a = np.asarray(x, float)
    if (
        a.ndim != 1
        or not a.size
        or not np.isfinite(a).all()
        or a.min() < 0
        or a.max() > 1
    ):
        raise ValueError("probabilités")
    return a


def coverage(probs, p, w):
    a = probabilities(probs)
    w = np.asarray(w, float)
    if (
        w.shape != a.shape
        or not np.isfinite(w).all()
        or min(w) < 0
        or w.sum() <= 0
        or not 0 <= p <= 1
    ):
        raise ValueError("poids ou seuil")
    return np.average(a >= p, weights=w)


def divergence(a, b, p):
    a, b = probabilities(a), probabilities(b)
    if a.shape != b.shape or not 0 <= p <= 1:
        raise ValueError("panel")
    x, y = a >= p, b >= p
    if not (x | y).any():
        return np.nan
    return 1 - (x & y).sum() / (x | y).sum()


def equivalent(low, high, margin):
    if not np.isfinite([low, high, margin]).all() or low > high or margin <= 0:
        raise ValueError("intervalle")
    return low > -margin and high < margin


def outcome(states):
    # H = seuil atteint, L = perte, D = rupture définitive
    if (
        not states
        or states[0] != "H"
        or set(states) - set("HLD")
        or ("D" in states and states.strip("D").count("D"))
    ):
        raise ValueError("trajectoire")
    if "D" in states:
        return "rupture"
    if "L" not in states:
        return "maintien"
    return "retour" if states[-1] == "H" else "perte"


def predictive_gain(lower, upper, delta):
    if not np.isfinite([lower, upper, delta]).all() or lower > upper or delta <= 0:
        raise ValueError("gain")
    return (
        "utile" if lower > delta else "insuffisant" if upper < delta else "indéterminé"
    )


def benchmark(df):
    # Tous les prédicteurs doivent être disponibles avant la seconde épreuve.
    cols = ["etat", "histoire", "chromatine", "dynamique", "couverture"]
    if (
        df[cols + ["issue", "unite", "serie"]].isna().any().any()
        or df.serie.nunique() < 3
        or df.groupby("unite").serie.nunique().max() > 1
    ):
        raise ValueError("groupes")
    if not np.isfinite(df[cols]).all().all() or set(df.issue) != {0, 1}:
        raise ValueError("données")
    probabilities(df.couverture)
    scores = {}
    for serie in df.serie.unique():
        a, b = df[df.serie != serie], df[df.serie == serie]
        if a.issue.nunique() != 2:
            raise ValueError("classe manquante")
        for name, k in zip(
            ["M0", "M1", "M2", "M3", "M4"],
            [[0], [0, 1], [0, 2], [0, 1, 2, 3], [0, 1, 2, 3, 4]],
        ):
            use = [cols[i] for i in k]
            m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
            m.fit(a[use], a.issue)
            pred = m.predict_proba(b[use])[:, 1]
            err = pred - b.issue
            scores[serie, name] = (
                float((err**2).groupby(b.unite).mean().mean()),
                float(err.groupby(b.unite).mean().mean()),
            )
    return scores
