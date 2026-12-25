from pathlib import Path

import numpy as np
import pandas as pd
from simulation import cases, pair
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def main():
    o = Path(__file__).parent
    rows = []
    for A in np.linspace(0.003, 0.006, 61):
        for group, (x, g, i, c, j) in zip(["A", "B"], pair(A, *cases["base"])[:2]):
            b = 200 * x * g
            u = 66 * c
            rows.append(
                [
                    A * 1000,
                    group,
                    x,
                    g,
                    c,
                    b,
                    u,
                    np.log(b / u),
                    8.314462618 * (b - u) * np.log(b / u),
                ]
            )
    f = pd.DataFrame(
        rows,
        columns=[
            "A_uM",
            "groupe",
            "x_mM",
            "g_mM",
            "c_mM",
            "b_mM_h",
            "u_mM_h",
            "log_ratio",
            "sigma_J_m3_K_h",
        ],
    )
    print(f[np.isclose(f.A_uM, 4.3)].to_string(index=False))
    f.to_csv(o / "flux.csv", index=False)
    rows = []
    d = pd.read_csv(o / "previsions.csv")
    for v in [0, 1, 2]:
        z = d[(d.serie != "aller_retour") | (d.variante == v)]
        z = z[z.retenu]
        for label in z.serie.unique():
            a = z[z.serie != label]
            b = z[z.serie == label]
            assert not set(a.serie) & set(b.serie)
            scores = []
            for cols in [["cinetique"], ["cinetique", "couverture"]]:
                fit = make_pipeline(
                    StandardScaler(), LogisticRegression(C=1, max_iter=500)
                ).fit(a[cols], a.y)
                scores.append(np.mean((fit.predict_proba(b[cols])[:, 1] - b.y) ** 2))
            rows.append([v, label, len(a), len(b), *scores, scores[0] - scores[1]])
    q = pd.DataFrame(
        rows,
        columns=["variante", "serie_test", "n_train", "n_test", "B3", "B4", "gain"],
    )
    print(q)
    print(q.groupby("variante").gain.mean())
    q.to_csv(o / "rotation.csv", index=False)


if __name__ == "__main__":
    main()
