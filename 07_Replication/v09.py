"""Rejouer les quatre études et comparer aux sorties de référence."""
from pathlib import Path
import subprocess,sys,re
import numpy as np
root=Path(__file__).resolve().parents[1]
for script in ['14_Batteries/orbite','13_Recifs/seconde','11_Temporalisation/autonome','09_Cosmologie/scripts/croissance']:
    out=subprocess.check_output([sys.executable,script+'.py'],cwd=root,text=True)
    ref=root/(script+'.txt')
    if '--record' in sys.argv:
        ref.write_text(out,encoding='utf8')
    else:
        def nums(s):
            return [float(v) for v in re.findall(r'[-+]?\d+\.?\d*(?:e[-+]?\d+)?',s)]
        old=ref.read_text(encoding='utf8')
        assert len(out.splitlines())==len(old.splitlines())
        np.testing.assert_allclose(nums(out),nums(old),atol=1e-6,rtol=1e-5)
        assert re.findall('True|False|heat|charge',out)==re.findall('True|False|heat|charge',old)
    print(script,'OK')
