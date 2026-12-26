import sys
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from regions import groups, sheet

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import analyse as a


def check(src, out):
    b = sheet(src, 6)
    g = groups(b, "ENTREZID")
    data = list(a.records(src))[-2:]
    rows = []
    for t in [0.5, 1, 5]:
        frames = []
        for _, m, ids in data:
            z, keep = a.logcpm(m, t)
            frames.append(pd.DataFrame(z, index=np.asarray(ids, dtype=int)[keep]))
        ix = frames[0].index.intersection(frames[1].index)
        d = [
            np.array([a.contrast(f.loc[ix].values, p) for p in a.partitions(4, 2)])
            for f in frames
        ]

        def series(ids, ix=ix, d=d):
            mask = ix.isin(ids)
            return np.array(
                [spearmanr(x[mask], y[mask]).statistic for x, y in product(*d)]
            )

        l = series(g["durable"])
        s = series(g["court"])
        for name, z in [("durable", l), ("court", s), ("difference", l - s)]:
            rows.append(
                [
                    t,
                    name,
                    len(ix.intersection(list(g[name]))) if name in g else None,
                    z[0],
                    sum(abs(z) >= abs(z[0]) - 1e-12),
                ]
            )
    pd.DataFrame(
        rows, columns=["CPM", "classe", "n", "rho_ou_ecart", "extremes_sur_36"]
    ).to_csv(out / "permutations.csv", index=False, float_format="%.8g")


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path(sys.argv[2]))
