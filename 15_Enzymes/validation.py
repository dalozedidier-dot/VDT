from pathlib import Path

import numpy as np
import pandas as pd
from kriukov import advance
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def main():
    out = Path(__file__).parent
    rows = []
    starts = []
    for label in ["montee", "descente", "aller_retour"]:
        df = pd.read_csv(out / (label + ".csv"))
        test = label == "aller_retour"
        rt = np.array([60 / 13, 5.0, 10.0]) if test else np.repeat(60 / 13, 3)
        state = (rt * 0, rt * 0 + 1.0e-4, rt * 0 + 1.0e-6)
        for i, g in df.groupby(df.Nd_mM.ne(df.Nd_mM.shift()).cumsum()):
            t = g.t_min.iloc[0]
            dur = round((g.t_min.iloc[-1] - t + 1 / 12) / 5) * 5
            if dur < 25:
                continue
            nd = g.Nd_mM.iloc[0]
            starts.extend(zip(*state, rt))
            state, seq = advance(state, rt, nd / 1000, dur * 60, 1e-6)
            z = g[g.t_min >= g.t_min.iloc[-1] - 5]
            for j in range(3):
                rows.append(
                    [
                        label,
                        i,
                        j,
                        rt[j],
                        nd,
                        t,
                        dur,
                        z.Tr_uM.count(),
                        len(z),
                        z.Tr_uM.mean(),
                        z.lissage_uM.mean(),
                        seq[-301:-1, j].mean(),
                    ]
                )
    p = pd.DataFrame(
        rows,
        columns=[
            "serie",
            "palier",
            "variante",
            "rt",
            "Nd",
            "debut",
            "duree",
            "valides",
            "attendues",
            "Tr",
            "lisse",
            "cinetique",
        ],
    )
    n, g, x, rt = np.tile(np.array(starts).T, 5)
    _, panel = advance(
        (n, g, x),
        rt,
        np.repeat([0.0001, 0.0002, 0.0003, 0.0005, 0.0007], len(p)),
        600,
        1e-6,
    )
    p["couverture"] = (panel[-60:].mean(0).reshape(5, -1) >= 20).mean(0)
    p["retenu"] = p.valides >= 0.8 * p.attendues
    p["y"] = (p.Tr >= 20).astype(float)
    p.loc[~p.retenu, "y"] = np.nan
    train = p[(p.serie != "aller_retour") & (p.variante == 0) & p.retenu]
    for name, cols in [("p3", ["cinetique"]), ("p4", ["cinetique", "couverture"])]:
        clf = make_pipeline(StandardScaler(), LogisticRegression(C=1, max_iter=500))
        clf.fit(train[cols], train.y)
        p[name] = clf.predict_proba(p[cols])[:, 1]
    p = p[(p.serie == "aller_retour") | (p.variante == 0)].copy()
    p["B3"] = (p.p3 - p.y) ** 2
    p["B4"] = (p.p4 - p.y) ** 2
    p["gain"] = p.B3 - p.B4
    p.to_csv(out / "previsions.csv", index=False)
    print(
        p[p.variante == 0][
            ["serie", "Nd", "valides", "Tr", "cinetique", "couverture", "y"]
        ]
        .round(2)
        .to_string(index=False)
    )
    print(
        p[p.serie == "aller_retour"]
        .groupby("rt")
        .agg({"gain": ["mean", "count"], "B3": "mean", "B4": "mean", "y": "sum"})
    )


if __name__ == "__main__":
    main()
