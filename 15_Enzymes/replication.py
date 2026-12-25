"""Rejoue tout le calcul depuis le dépôt 4TU ou un OPJU local, sans modifier les références."""

import hashlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


URL = "https://data.4tu.nl/ndownloader/items/0ef4bcb9-09e0-4a74-9fa1-21d467f951f4/versions/1"
SOURCE = "Dataset15_Experimental data.opju"
SERIES = {
    "montee.csv": "7acc8192f7a84c7edb9fe068c224e8e55b7e18c5b5f3b32d8bfc539384829476",
    "descente.csv": "4da113bd6550f6dbc0067fb1b43b511374fe0d610566f1eacab2ce37f970514f",
    "aller_retour.csv": "3e04e0fdfbf21e75ece386aad2139cd38d904c0632f367d8bd27ce4a9d2b6aa9",
}


def archive_source(dst):
    with urllib.request.urlopen(URL, timeout=90) as response:
        content = response.read(12_000_001)
    if len(content) > 12_000_000:
        raise ValueError("Archive trop grande")
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        if archive.getinfo(SOURCE).file_size != 2172980:
            raise ValueError("Taille OPJU inattendue")
        path = dst / SOURCE
        path.write_bytes(archive.read(SOURCE))
        return path


def main():
    if not __debug__:
        raise RuntimeError("Exécution sans optimisation requise")
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp)
        for source in ROOT.glob("*.py"):
            shutil.copy2(source, dst)
        for name in [
            "extraire",
            "simulation",
            "attente",
            "kriukov",
            "validation",
            "robustesse",
            "controle",
            "selection",
        ]:
            cmd = [sys.executable, "-X", "utf8", name + ".py"]
            if name == "extraire":
                cmd.append(
                    str(
                        Path(sys.argv[1]).resolve()
                        if len(sys.argv) > 1
                        else archive_source(dst)
                    )
                )
            subprocess.run(
                cmd,
                cwd=dst,
                check=True,
                env={**os.environ, "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"},
            )
        for key, digest in SERIES.items():
            if (
                hashlib.sha256(
                    (dst / key).read_bytes().replace(b"\r\n", b"\n")
                ).hexdigest()
                != digest
            ):
                raise ValueError(key)
            print("OK", key)
        expected = {x.name for x in ROOT.glob("*.csv")} - SERIES.keys()
        actual = {x.name for x in dst.glob("*.csv")} - SERIES.keys()
        if expected != actual:
            raise ValueError(expected ^ actual)
        for name in sorted(expected):
            pd.testing.assert_frame_equal(
                pd.read_csv(ROOT / name),
                pd.read_csv(dst / name),
                rtol=1e-6,
                atol=1e-6,
                check_exact=False,
                obj=name,
            )
            print("OK", name)


if __name__ == "__main__":
    main()
