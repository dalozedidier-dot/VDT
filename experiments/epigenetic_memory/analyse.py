"""Contrastes descriptifs agrégés. Aucun apprentissage sur les issues futures."""

import csv
import gzip
import hashlib
import struct
import sys
import urllib.request
import warnings
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent


def sources():
    with (ROOT / "sources.csv").open() as f:
        return list(csv.DictReader(f))


def verify(b, sha):
    if hashlib.sha256(b).hexdigest() != sha:
        raise ValueError("Empreinte invalide")


def acquire(folder, download):
    folder.mkdir(exist_ok=True, parents=True)
    for r in sources():
        f = folder / r["file"]
        if not f.exists() and download:
            head = f.suffix == ".header"
            req = urllib.request.Request(
                r["url"], headers={"Range": "bytes=0-2047"} if head else {}
            )
            with urllib.request.urlopen(req, timeout=60) as response:
                b = response.read(2048 if head else 6000000)
            verify(b, r["sha256"])
            f.write_bytes(b)
        verify(f.read_bytes(), r["sha256"])


def bw(b):
    if len(b) != 2048 or b[:4] != bytes.fromhex("26fc8f88"):
        raise ValueError("BigWig")
    offset = struct.unpack_from("<Q", b, 44)[0]
    if not 64 <= offset <= len(b) - 40:
        raise ValueError("offset")
    n, low, high, total, _sq = struct.unpack_from("<Qdddd", b, offset)
    if not n or not low <= total / n <= high or not np.isfinite(total):
        raise ValueError("summary")
    return n, total / n


def logcpm(a, threshold=1):
    a = np.asarray(a, dtype=float)
    if (
        a.ndim != 2
        or a.shape[1] != 4
        or not np.isfinite(a).all()
        or a.min() < 0
        or min(a.sum(0)) <= 0
    ):
        raise ValueError("counts")
    c = a / a.sum(0) * 1e6
    keep = (c >= threshold).sum(1) >= 2
    if not keep.any():
        raise ValueError("filter")
    return np.log2(c[keep] + 1), keep


def contrast(x, group):
    g = np.array(group)
    if x.shape[1] != len(g) or set(g) != {0, 1}:
        raise ValueError("labels")
    return x[:, g == 1].mean(1) - x[:, g == 0].mean(1)


def partitions(n, k):
    for comb in combinations(range(n), k):
        yield np.isin(np.arange(n), comb).astype(int)


def rms(x):
    return np.sqrt(np.mean(x**2))


def permutation(x, g):
    v = rms(contrast(x, g))
    dist = [rms(contrast(x, p)) for p in partitions(len(g), sum(g))]
    return v, len(dist), np.mean(np.array(dist) >= v - 1e-12)


def records(folder):
    for i, t in enumerate(["J6", "J30", "Blessure_6h", "Blessure_12h"]):
        files = [folder / f"GSM{2440985 + 4 * i + j}.gz" for j in range(4)]
        frames = [pd.read_csv(f, sep="\t", header=None, index_col=0) for f in files]
        assert all(
            f.index.equals(frames[0].index) and f.index.is_unique for f in frames
        )
        yield t, pd.concat(frames, axis=1).values, frames[0].index
    tab = pd.read_csv(next(folder.glob("GSE171596*Counts.txt.gz")), sep="\t")
    assert list(tab.columns[2:]) == [
        "6hr_Ctrl_R1",
        "6hr_Ctrl_R2",
        "6hr_PI_R1",
        "6hr_PI_R2",
    ]
    yield "TPA_J30", tab.iloc[:, 2:].values, tab.gene_id
    import rdata

    for year in [1, 2]:
        with warnings.catch_warnings():
            warnings.filterwarnings(
                "ignore", message="Missing constructor for R class.*"
            )
            d = rdata.read_rds(
                folder
                / ("GSE300005_" + ("y2_tpa_" if year == 2 else "") + "geneCounts.rds")
            )
        names = d.colData.rownames
        assert [int("PIMQ" in n) for n in names] == [0, 0, 1, 1] and all(
            "Ctrl" in n for n in names[:2]
        )
        a = d.assays.data.listData["counts"]
        ids = d.rowRanges.partitioning.NAMES
        assert a.shape == (len(ids), 4) and len(set(ids)) == len(ids)
        yield "TPA_an" + str(year), a.values, ids


def run(folder, out):
    out.mkdir(parents=True, exist_ok=True)

    def save(name, rows, cols):
        pd.DataFrame(rows, columns=cols.split()).to_csv(
            out / (name + ".csv"), index=False, float_format="%.9g", lineterminator="\n"
        )

    meta = {}
    for f in sorted(folder.glob("GSE*matrix.txt.gz")):
        with gzip.open(f, "rt") as h:
            for row in csv.reader(h, delimiter="\t"):
                if row and row[0] == "!Sample_geo_accession":
                    meta.setdefault(f.name.split("-")[0].split("_")[0], set()).update(
                        row[1:]
                    )
    save(
        "series",
        [
            (k, len(v), len(v & meta["GSE300050"]), len(v & meta["GSE316619"]))
            for k, v in meta.items()
        ],
        "serie GSM commun_300050 commun_316619",
    )
    rows = []
    corr = []
    data = list(records(folder))
    common = []
    for threshold in [0.5, 1, 5]:
        frames = []
        for t, a, ids in data[:4]:
            x, keep = logcpm(a, threshold)
            frames.append(pd.DataFrame(x, index=np.asarray(ids)[keep]))
        ix = frames[0].index
        for f in frames[1:]:
            ix = ix.intersection(f.index)
        for (t, _, _), f in zip(data[:4], frames):
            x = f.loc[ix].values
            common.append(
                [
                    threshold,
                    t,
                    len(ix),
                    rms(contrast(x, [0, 0, 1, 1])),
                    rms(x[:, 0] - x[:, 1]),
                    rms(x[:, 2] - x[:, 3]),
                ]
            )
    save(
        "peau_commune",
        common,
        "seuil groupe lignes RMS RMS_intra_temoin RMS_intra_antecedent",
    )
    for threshold in [0.5, 1, 5]:
        y = []
        for t, a, ids in data:
            x, keep = logcpm(a, threshold)
            stat, n, p = permutation(x, [0, 0, 1, 1])
            rows.append([t, threshold, len(x), stat, n, p])
            if t in ["TPA_an1", "TPA_an2"]:
                y.append(pd.DataFrame(x, index=np.asarray(ids)[keep]))
        ix = y[0].index.intersection(y[1].index)
        a, b = [f.loc[ix].values for f in y]

        def diffs(m):
            return [contrast(m, p) for p in partitions(4, 2)]

        u, v = diffs(a), diffs(b)
        rs = [spearmanr(i, j).statistic for i in u for j in v]
        corr.append(
            [threshold, len(ix), rs[0], np.mean(np.abs(rs) >= abs(rs[0]) - 1e-12)]
        )
    save(
        "transcription",
        rows,
        "groupe seuil_CPM lignes distance_RMS permutations p_descriptif",
    )
    save("concordance", corr, "seuil_CPM lignes rho p_bilateral_36")
    headers = []
    for r in sources():
        if not r["file"].endswith(".header"):
            continue
        t = r["title"]
        n, m = bw((folder / r["file"]).read_bytes())
        if "ATAC" in t:
            assay, arm, history = "ATAC", t.split("_")[0], int("PIMQ" in t)
        else:
            assay, arm, history = (
                "EM",
                "T5224" if "T5224" in t else "DMSO",
                int("recovered" in t),
            )
        headers.append([assay, arm, history, n, m])
    summary = []
    for (assay, arm), df in pd.DataFrame(
        headers, columns=["assay", "arm", "history", "n", "value"]
    ).groupby(["assay", "arm"]):
        g = df.history.values
        x = df.value.values
        _, count, p = permutation(x[None, :], g) if g.sum() else (None, 0, None)
        summary.append(
            [
                assay,
                arm,
                len(g) - sum(g),
                sum(g),
                x[g == 0].mean(),
                x[g == 1].mean() if sum(g) else None,
                count,
                p,
            ]
        )
    save(
        "signaux",
        summary,
        "mesure groupe n_temoin n_antecedent moyenne_temoin moyenne_antecedent permutations p_descriptif",
    )


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    acquire(folder, "--download" in sys.argv)
    run(folder, Path(sys.argv[2]))
