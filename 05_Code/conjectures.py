import json
from pathlib import Path
from scipy.stats import binomtest


def audit():
    data = json.loads((Path(__file__).resolve().parents[1]/'04_Real_Data/cc286.json').read_text())
    out = {}
    for genus, (k,n) in data['colonies'].items():
        ci = binomtest(k,n).proportion_ci(method='exact')
        out[genus] = dict(k=k,n=n,frequency=k/n,IC95=list(ci),
                          lower_after_two_reclassifications=binomtest(k-2,n).proportion_ci().low)
    g = data['Gorgonia']
    n,k = g['samples'],g['positive_runs']
    out['Gorgonia'] = dict(samples=n, positive_bounds=[max(1,k-(g['runs']-n)),min(n,k)])
    out['H2'] = 'indeterminate_missing_outcome'
    return out
