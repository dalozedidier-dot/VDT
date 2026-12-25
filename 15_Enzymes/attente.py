import csv
from pathlib import Path

import numpy as np
from simulation import cases, pair, run


def main():
    out = Path(__file__).parent
    a, b = pair(0.0046, *cases["base"])[:2]
    s = [run(y) for y in (a, b)]
    rows = []
    for t in [0, 0.5, 1, 2, 4, 8, 12]:
        vals = [z.sol(t) for z in s]
        scores = []
        for y in vals:
            # Fractions de prélèvement identiques, puis ajout d'inhibiteur.
            hits = []
            for frac in [0, 0.5, 0.75, 0.9, 0.95, 1]:
                for pulse in [0, 2, 5, 10, 20, 40, 80]:
                    v = y.copy()
                    v[0] *= 1 - frac
                    v[2] += pulse / 1000
                    q = run(v, T=4)
                    hits.append(int(q.sol(np.linspace(3.75, 4, 61))[0].min() >= 0.03))
            scores.append(np.array(hits))
        rows.append(
            [
                t,
                vals[0][0] * 1000,
                vals[1][0] * 1000,
                max(abs(vals[0] - vals[1])) * 1000,
                *[z.sum() for z in scores],
                sum(scores[0] != scores[1]),
            ]
        )
    print(rows)
    with open(out / "attente.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "attente_h",
                "xA_uM",
                "xB_uM",
                "max_ecart_etat_uM",
                "succes_A",
                "succes_B",
                "discordances",
            ]
        )
        w.writerows(rows)


if __name__ == "__main__":
    main()
