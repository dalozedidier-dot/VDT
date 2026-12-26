"""Vérification locale intégrale, sans écrasement des résultats de référence."""

import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parent
cache = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root.parent))
import analyse

analyse.acquire(cache, "--download" in sys.argv)
with tempfile.TemporaryDirectory() as tmp:
    for f in ["dispersion", "regions", "permutations", "clonal"]:
        subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(root / (f + ".py")),
                str(cache),
                tmp,
                *sys.argv[2:],
            ],
            check=True,
        )
    expected = {f.name for f in (root / "results").glob("*.csv")}
    assert len(expected) == 5 and expected == {f.name for f in Path(tmp).glob("*.csv")}
    for f in sorted(expected):
        pd.testing.assert_frame_equal(
            pd.read_csv(root / "results" / f),
            pd.read_csv(Path(tmp) / f),
            atol=1e-7,
            rtol=1e-7,
        )
        print("OK", f)
