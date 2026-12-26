"""Depuis le dossier work/epi, lancer python dispersion.py CACHE SORTIE"""

import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

src = Path(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(exist_ok=True, parents=True)
db = []
for i in range(16):
    f = pd.read_csv(src / f"GSM{2440985 + i}.gz", sep="\t", header=None, index_col=0)
    assert f.index.is_unique and f.shape[1] == 1
    db.append(f.iloc[:, 0])
a = pd.concat(db, axis=1)
assert a.notna().all().all() and (a >= 0).all().all()
cpm = a.to_numpy() / a.to_numpy().sum(axis=0) * 1e6
x = np.log2(cpm + 1)
rows = []
for threshold in [0, 0.5, 1, 5]:
    mask = ((cpm.reshape(-1, 4, 4) >= threshold).sum(axis=2) >= 2).all(axis=1)
    for i, name in enumerate(["J6", "J30", "Blessure_6h", "Blessure_12h"]):
        m = x[mask, i * 4 : i * 4 + 4]
        stats = []
        for pair in combinations(range(4), 2):
            j, k = pair
            l, n = sorted(set(range(4)) - set(pair))
            d2 = np.mean(((m[:, j] + m[:, k] - m[:, l] - m[:, n]) / 2) ** 2)
            disp = np.mean((m[:, j] - m[:, k]) ** 2 + (m[:, l] - m[:, n]) ** 2) / 4
            corrected = d2 - disp
            check = np.mean(
                (
                    (m[:, j] - m[:, l]) * (m[:, k] - m[:, n])
                    + (m[:, j] - m[:, n]) * (m[:, k] - m[:, l])
                )
                / 2
            )
            np.testing.assert_allclose(check, corrected, atol=1e-12)
            stats.append([d2, disp, corrected])
        stats = np.array(stats)
        assert np.array_equal(
            np.argsort(stats[:, 0].round(10)), np.argsort(stats[:, 2].round(10))
        )
        rows.append(
            [
                threshold,
                name,
                mask.sum(),
                *stats[0],
                np.sum(stats[:, 2] >= stats[0, 2] - 1e-12) / 6,
            ]
        )
r = pd.DataFrame(
    rows,
    columns=[
        "CPM",
        "groupe",
        "lignes",
        "D2",
        "correction",
        "D2_corrige",
        "part_permutations",
    ],
)
r.to_csv(out / "distances.csv", index=False)
print(r.round(5).to_string(index=False))
for k, g in r.groupby("CPM"):
    print(k, 100 * (1 - np.sqrt(g.D2.iloc[1] / g.D2.iloc[0])))
