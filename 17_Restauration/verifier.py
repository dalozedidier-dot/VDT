"""Régénérer les cinq tables dans un dossier vierge et vérifier les références."""
from pathlib import Path
import hashlib,subprocess,sys,tempfile,zipfile
import pandas as pd

base=Path(__file__).resolve().parent
if len(sys.argv)>1:
    with zipfile.ZipFile(sys.argv[1]) as archive:
        for line in (base/'sources.sha256').read_text().splitlines():
            expected,name=line.split()
            if hashlib.sha256(archive.read(name)).hexdigest()!=expected:raise ValueError(name)
            print(name,'OK')
with tempfile.TemporaryDirectory() as tmp:
    for script in ('mecanisme','retour','bornes'):
        subprocess.run([sys.executable,str(base/(script+'.py'))],check=True,cwd=tmp)
    expected={f.name for f in base.glob('*.csv')}
    if {f.name for f in Path(tmp).glob('*.csv')}!=expected:raise ValueError('tables')
    for n in sorted(expected):
        pd.testing.assert_frame_equal(pd.read_csv(base/n),pd.read_csv(Path(tmp)/n),
            rtol=1e-7,atol=1e-9,check_exact=False,obj=n)
        print(n,'OK')
