"""Bornes descriptives pour durées tronquées à tau, sans hypothèse de censure indépendante.
CSV: groupe (temoin ou expose), survie (0, 1, ?), temps (durée ou suivi),
rupture (1 si observée, 0 si censure). Une ligne par unité initiale.
Pour les témoins, survie=1. Les pertes pendant la préparation valent 0
dans la contribution pondérée, pas dans la moyenne des survivants.
"""

import csv
import math
import sys


def bounds(rows, tau):
    if not math.isfinite(tau) or tau <= 0:
        raise ValueError("Horizon invalide")
    lo = []
    hi = []
    for r in rows:
        if r["survie"] not in ("0", "1", "?"):
            raise ValueError("Survie invalide")
        if r["survie"] == "0":
            lo.append(0)
            hi.append(0)
            continue
        if r["survie"] == "?" or not r["temps"]:
            lo.append(0)
            hi.append(tau)
            continue
        if r["rupture"] not in ("0", "1"):
            raise ValueError("Censure invalide")
        x = float(r["temps"])
        if not math.isfinite(x) or x < 0:
            raise ValueError("Durée invalide")
        lo.append(min(x, tau))
        hi.append(min(x, tau) if r["rupture"] == "1" else tau)
    if not lo:
        raise ValueError("Groupe absent")
    return sum(lo) / len(lo), sum(hi) / len(hi)


if __name__ == "__main__":
    assert bounds(
        [{"survie": "1", "temps": "2", "rupture": "0"}, {"survie": "0"}], 6
    ) == (
        1,
        3,
    )
    if len(sys.argv) == 3:
        with open(sys.argv[1], encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        assert all(
            r["groupe"] in ("temoin", "expose")
            and (r["groupe"] != "temoin" or r["survie"] == "1")
            for r in rows
        )
        c, e = [
            bounds([r for r in rows if r["groupe"] == k], float(sys.argv[2]))
            for k in ["temoin", "expose"]
        ]
        print("Temoin", c, "Expose pondere", e, "Contraste", e[0] - c[1], e[1] - c[0])
    else:
        for s in [0.75, 0.76]:
            print(
                "Kong : borne basse tardive, borne haute precoce",
                s * 0.9,
                1 - 0.78 * 0.6,
            )
