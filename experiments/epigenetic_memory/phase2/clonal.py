"""Audit des identifiants. Aucune attribution de descendance par approximation."""

import hashlib
import sys
import urllib.request
from pathlib import Path

import h5py
import pandas as pd


def audit(src, out):
    for r in (
        pd.read_csv(Path(__file__).with_name("sources.csv")).iloc[-2:].itertuples()
    ):
        f = src / r.file
        if not f.exists() and "--download" in sys.argv:
            with urllib.request.urlopen(r.url, timeout=120) as a:
                data = a.read(290000000)
            if hashlib.sha256(data).hexdigest() != r.sha256:
                raise ValueError(r.file)
            f.write_bytes(data)
        with f.open("rb") as h:
            if hashlib.file_digest(h, "sha256").hexdigest() != r.sha256:
                raise ValueError(r.file)
    with h5py.File(src / "org.h5") as h:
        ids = set(h["unknown/barcodes"].asstr()[:])
    a = pd.read_csv(src / "clones.txt", sep="\t")
    assert a.atac_cell.is_unique and a.barcode_cell.is_unique
    b = a.assign(clone=a.clone.str.split(",")).explode("clone")
    g = b.clone.value_counts()
    pairs = b.groupby("clone").replicate.nunique()
    metrics = {
        "colonnes_RNA_uniques": len(ids),
        "cellules_annotees": len(a),
        "lignees": a.replicate.nunique(),
        "multi": a.clone.str.contains(",").sum(),
        "attributions": len(b),
        "etiquettes": len(g),
        "plus_une_cellule": (g > 1).sum(),
        "plus_une_lignee": (pairs > 1).sum(),
    }
    for k in ["atac_cell", "barcode_cell"]:
        metrics[k] = a[k].str.replace("[.,]", "_", regex=True).isin(ids).sum()
    out.mkdir(exist_ok=True, parents=True)
    pd.Series(metrics, name="n").to_csv(
        out / "audit_clonal.csv", index_label="metrique"
    )
    print(metrics)


if __name__ == "__main__":
    audit(Path(sys.argv[1]), Path(sys.argv[2]))
