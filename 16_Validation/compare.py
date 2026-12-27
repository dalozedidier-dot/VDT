"""Comparaison complète entre tables publiées et régénérées."""
from pathlib import Path
import sys
import pandas as pd

def verify(reference,other):
    expected={f.name for f in reference.glob('*.csv')}
    found={f.name for f in other.glob('*.csv')}
    if not expected or expected!=found:raise ValueError(sorted(expected^found))
    for name in sorted(expected):
        pd.testing.assert_frame_equal(pd.read_csv(reference/name),pd.read_csv(other/name),
                                      rtol=1e-6,atol=1e-9,check_exact=False,obj=name)
        print(name,'OK')
if __name__=='__main__':verify(Path(__file__).parent/'results',Path(sys.argv[1]))
