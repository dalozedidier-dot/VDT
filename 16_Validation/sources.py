"""Téléchargement explicite, sans écrasement des copies déjà acquises."""
import csv, hashlib, shutil, sys, urllib.request
from pathlib import Path

def acquire(root):
    root.mkdir(exist_ok=True,parents=True)
    with Path(__file__).with_name('sources.csv').open(encoding='utf-8-sig') as manifest:
        for r in csv.DictReader(manifest):
            dest=root/r['name']
            temp=dest.with_name(dest.name+'.part')
            src=dest if dest.exists() else temp
            if not dest.exists():
                with urllib.request.urlopen(r['url'],timeout=180) as response,temp.open('wb') as f:
                    shutil.copyfileobj(response,f,1024*1024)
            with src.open('rb') as f:
                if hashlib.file_digest(f,r['algorithm']).hexdigest()!=r['checksum']:raise ValueError(src)
            if src!=dest:src.rename(dest)
            print(dest,'OK',flush=True)
if __name__=='__main__':acquire(Path(sys.argv[1]))
