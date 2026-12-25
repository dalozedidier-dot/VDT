"""Contrôles de sensibilité. Exécuter après validation.py et simulation.py."""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def main():
    out = Path(__file__).parent
    d = pd.read_csv(out / "previsions.csv")
    rows = []
    for tau in [15, 20, 25, 30]:
        for rt in [60 / 13, 5, 10]:
            a = d[d.serie != "aller_retour"]
            b = d[(d.serie == "aller_retour") & np.isclose(d.rt, rt) & d.retenu]
            scores = []
            for cols in [["cinetique"], ["cinetique", "couverture"]]:
                f = make_pipeline(
                    StandardScaler(), LogisticRegression(C=1, max_iter=500)
                ).fit(a[cols], a.Tr >= tau)
                pred = f.predict_proba(b[cols])[:, 1]
                scores.append((pred - (b.Tr >= tau).astype(float)) ** 2)
            diff = scores[0] - scores[1]
            loo = (diff.sum() - diff) / (len(diff) - 1)
            rows.append(
                [
                    tau,
                    rt,
                    *[s.mean() for s in scores],
                    diff.mean(),
                    loo.min(),
                    loo.max(),
                ]
            )
    r = pd.DataFrame(
        rows, columns=["seuil", "rt", "B3", "B4", "gain", "retrait_min", "retrait_max"]
    )
    print(r.round(6))
    r.to_csv(out / "robustesse_scores.csv", index=False)
    s = pd.read_csv(out / "sensibilite.csv")
    rows = []
    for k, g in s.groupby("scenario", sort=False):
        a = g.loc[g.delta20_uM.abs() > 10, "A_uM"]
        rows.append([k, len(a), a.min(), a.max(), g.iloc[26].delta20_uM])
    pd.DataFrame(rows, columns=["scenario", "n", "debut", "fin", "ecart_4_3"]).to_csv(
        out / "plages.csv", index=False
    )
    print("max phi", abs(s.phi_A - s.phi_B).max())
    print("Kong", [(v, v * 0.9, 1 - 0.78 * 0.6) for v in [0.75, 0.76]])


if __name__ == "__main__":
    main()
