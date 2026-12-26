"""Contrôle agrégé des annotations S2/S6 et des contrastes publiés S8 à S11."""

import hashlib
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).parent


def sheet(src, i):
    name = f"Data_s{i}.xlsx"
    file = src / name
    db = pd.read_csv(ROOT / "sources.csv").set_index("file")
    if not file.exists() and "--download" in sys.argv:
        with urllib.request.urlopen(db.loc[name, "url"], timeout=60) as r:
            b = r.read(8000000)
    else:
        b = file.read_bytes()
    if hashlib.sha256(b).hexdigest() != db.loc[name, "sha256"]:
        raise ValueError(name)
    if not file.exists():
        file.write_bytes(b)
    return pd.read_excel(file)


def panels(a, b):
    mem = a.loc[a.Type == "Memory"]
    ids = set(zip(mem.Chromosome, mem.Start, mem.End))
    sub = set(zip(b.chromosome, b.start - 1, b.end))
    if (
        len(ids) != 934
        or len(sub) != 234
        or not sub <= ids
        or not (b.width == b.end - b.start + 1).all()
    ):
        raise ValueError("coordonnées")
    if b.Type.value_counts().to_dict() != {"Long-term": 117, "Short-term": 117}:
        raise ValueError("classes")
    return b


def groups(b, key):
    l, s = [set(b.loc[b.Type == t, key].dropna()) for t in ["Long-term", "Short-term"]]
    return {"durable": l - s, "court": s - l, "commun": s & l}


def run(src, out):
    out.mkdir(parents=True, exist_ok=True)
    b = panels(sheet(src, 2), sheet(src, 6))
    rows = []
    longitudinal = {}
    for i, period in zip([8, 9, 10, 11], ["blessure_12h", "J30", "an1", "an2"]):
        d = sheet(src, i)
        k = "SYMBOL" if i == 8 else "ENTREZID"
        z = d.dropna(subset=[k, "log2FoldChange"]).groupby(k).log2FoldChange.median()
        if i > 8:
            longitudinal[period] = z
        for g, ids in groups(b, k).items():
            x = z.loc[z.index.isin(ids)]
            rows.append(
                [
                    period,
                    k,
                    g,
                    len(ids),
                    len(x),
                    x.median(),
                    x.mean(),
                    (x > 0).sum(),
                    (x < 0).sum(),
                ]
            )
    r = pd.DataFrame(
        rows,
        columns=[
            "temps",
            "cle",
            "classe",
            "references",
            "apparies",
            "mediane",
            "moyenne",
            "positifs",
            "negatifs",
        ],
    )
    r.to_csv(out / "contrastes.csv", index=False, float_format="%.8g")
    common = pd.DataFrame(longitudinal).dropna()
    records = []
    panels_cmp = groups(b, "ENTREZID")
    panels_cmp["hors_S6"] = set(common.index) - set(b.ENTREZID)
    panels_cmp["ensemble"] = set(common.index)
    for g, ids in panels_cmp.items():
        z = common.loc[common.index.isin(ids)]
        rho = z.an1.corr(z.an2, method="spearman")
        loo = (
            [z.drop(k).an1.corr(z.drop(k).an2, method="spearman") for k in z.index]
            if len(z) < 200
            else [np.nan]
        )
        records.append([g, len(z), *z.median(), rho, min(loo), max(loo)])
    table = pd.DataFrame(
        records,
        columns=[
            "classe",
            "n",
            "J30",
            "an1",
            "an2",
            "rho_1_2",
            "min_retrait",
            "max_retrait",
        ],
    )
    table.to_csv(out / "communs.csv", index=False, float_format="%.8g")
    print(table)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
