"""Build and verify the VDT scientific snapshot."""
import csv
import hashlib
import json
import math
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(ok, label):
    if not ok:
        raise ValueError(label)


def compare(a, b, path='root'):
    if isinstance(a, dict):
        check(a.keys() == b.keys(), path)
        for key in a:
            compare(a[key], b[key], path+'/'+key)
    elif isinstance(a, list):
        for x, y in zip(a, b, strict=True):
            compare(x, y, path)
    elif type(a) is float:
        check(type(b) is float and math.isclose(a, b, abs_tol=1e-12, rel_tol=0), path)
    else:
        check(type(a) is type(b) and a == b, path)


def inventory(folder):
    return {f.relative_to(folder).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in sorted(folder.rglob('*')) if f.is_file() and f != folder/'SHA256SUMS.json'
            and '__pycache__' not in f.parts}


def archive_paths(names):
    paths = {}
    for name in names:
        if not name or name == '.gitignore':
            continue
        if name.startswith('.github/workflows/'):
            target = 'execution/workflows/' + name.removeprefix('.github/workflows/')
        else:
            check(not name.startswith(('execution/', 'bundle/')) and
                  name != 'SHA256SUMS.json', 'Reserved archive path: ' + name)
            target = name
        paths[name] = target
    return paths


def check_coverage(paths, manifest):
    missing = sorted(set(paths.values()) - set(manifest))
    check(not missing, 'Missing tracked files: ' + ', '.join(missing))


def verify(folder):
    manifest = json.loads((folder/'SHA256SUMS.json').read_text('utf8'))
    check(manifest == inventory(folder), 'Archive integrity')
    print(len(manifest), 'files verified')


def compare_offline(ref, fresh):
    def read(path):
        return json.loads(path.read_text('utf8'))
    baseline = read(ref/'run.json')
    sky = baseline.pop('sky')
    compare(baseline,read(fresh/'offline.json'))
    h = read(fresh/'hypotheses.json')
    compare(read(ref/'hypotheses.json'),h)
    for scenario in ('signal','null'):
        check(set(h[scenario]) == {f'H{i}' for i in range(1,8)},scenario)
    return sky


def build():
    from catalogue import summary
    dst = ROOT/'bundle'
    fresh = dst/'execution'
    fresh.mkdir(parents=True)
    names = subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0')
    paths = archive_paths(names)
    for name, relative in paths.items():
        target = dst/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT/name, target)
    for name in ('offline.json','hypotheses.json','tests.log'):
        shutil.copyfile(ROOT/name,fresh/name)
    log = (fresh/'tests.log').read_text('utf8')
    check(log.strip().endswith('OK') and 'Ran ' in log,'Test report')
    ref = dst/'06_Results'
    def read(path):
        return json.loads(path.read_text('utf8'))
    def save(name, value):
        (fresh/name).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n','utf8')
    sky = compare_offline(ref, fresh)
    check(set(sky)=={'gaia','gaia3','eu','desi'},'Sky')
    for row in sky.values():
        check(0 < row['n'] <= row['rows'],'Object count')
        for mode in ('global','local'):
            p = row[mode]['p']
            check(0 < p <= 1 and math.isclose(min(1,8*p),row[mode]['bonferroni']),'p correction')
    with (ref/'catalogue.csv').open(encoding='utf8') as f:
        rows = list(csv.DictReader(f))
    check(len(rows)==len({r['id'] for r in rows})==270,'Catalogue')
    save('catalogue_summary.json',summary(rows))
    obs = read(ref/'observations.json')
    check(len(obs['Roman'])==3 and set(obs['Rubin']['bands'])==set('griz'),'Observations')
    check(sum(v['n'] for v in obs['Rubin']['bands'].values())<=obs['Rubin']['raw'],'Rubin')
    save('provenance.json',dict(
        commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        run=os.getenv('GITHUB_RUN_ID','local'),python=platform.python_version(),
        recomputed=['offline.json','hypotheses.json','catalogue_summary.json'],
        archived=['06_Results/run.json','06_Results/observations.json','06_Results/catalogue.csv'],
        comparison_absolute_tolerance=1e-12, comparison='passed'))
    (fresh/'environment.txt').write_bytes(subprocess.check_output([sys.executable,'-m','pip','list','--format=freeze']))
    manifest = inventory(dst)
    check_coverage(paths, manifest)
    (dst/'SHA256SUMS.json').write_text(json.dumps(manifest,indent=2)+'\n','utf8')
    verify(dst)
    with open(os.getenv('GITHUB_STEP_SUMMARY',os.devnull),'a',encoding='utf8') as f:
        print('VDT · 270 fiches · H1 à H7 · Gaia, Euclid, DESI, Roman et Rubin',file=f)


if __name__=='__main__':
    if sys.argv[1:]==['build']:
        build()
    elif sys.argv[1:]==['compare']:
        compare_offline(ROOT/'06_Results', ROOT)
        print('Offline results match the reference files')
    elif len(sys.argv)==3 and sys.argv[1]=='verify':
        verify(Path(sys.argv[2]))
    else:
        raise SystemExit('bundle.py build | compare | verify DIRECTORY')
