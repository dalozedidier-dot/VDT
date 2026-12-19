"""Aggregate temporal accessibility. No contact identifiers exported."""
import sys
import hashlib
from pathlib import Path
from urllib.request import urlretrieve
import zipfile
import numpy as np
import csv


def reach(events,n):
    origins=[1<<i for i in range(n)]
    for contacts in events:
        new=origins.copy()
        for i,j in contacts:
            new[i]|=origins[j]
            new[j]|=origins[i]
        origins=new
    return [v^(1<<i) for i,v in enumerate(origins)]


def run(path):
    if not path.exists():
        urlretrieve("https://sociopatterns.org/assets/data/workplace_InVS_tij.dat.zip",path)
    if hashlib.sha256(path.read_bytes()).hexdigest()!="bf818f7e819864e134c90ed82f2cda6ca9d9548d43fe4d05002ac068c91258c0":
        raise ValueError("Unexpected archive")
    rows=[]
    with zipfile.ZipFile(path) as z:
        a=np.loadtxt(z.open("tij_InVS.dat"),dtype=int)
    nodes,ij=np.unique(a[:,1:].ravel(),return_inverse=True)
    ij=ij.reshape(-1,2).tolist()
    n=len(nodes)
    assert reach([[(0,1),(1,2)]],3)[2]==2
    assert reach([[(0,1)],[(1,2)]],3)[2]==3
    for hours in (1,2,4,8,24):
        windows={}
        for t,(i,j) in zip(a[:,0],ij):
            windows.setdefault(int((t-1)//(3600*hours)),{}).setdefault(t,[]).append((i,j))
        for w,groups in windows.items():
            events=[groups[t] for t in sorted(groups)]
            forward=reach(events,n)
            backward=reach(events[::-1],n)
            count=sum(v.bit_count() for v in forward)
            assert count==sum(v.bit_count() for v in backward)
            changed=sum((i^j).bit_count() for i,j in zip(forward,backward))//2
            same=sum(i!=j and i.bit_count()==j.bit_count() for i,j in zip(forward,backward))
            direct=sum(v.bit_count() for v in reach([[e for g in events for e in g]],n))
            rows.append([hours,w,len(events),sum(map(len,events)),direct,count,changed,same])
    return rows


if __name__=="__main__":
    result=run(Path(sys.argv[1]))
    path=Path(__file__).with_name("fenetres.csv")
    if "--check" in sys.argv:
        with path.open() as f:
            data=list(csv.reader(f))[1:]
        assert result==[list(map(int,r)) for r in data]
    else:
        with path.open("w",newline="") as f:
            writer=csv.writer(f,lineterminator="\n")
            writer.writerow("hours window timestamps records direct reachable replaced equal_size_changed".split())
            writer.writerows(result)
    for h in (1,2,4,8,24):
        a=np.array([r for r in result if r[0]==h])
        print(h,len(a),a.sum(axis=0),sum(a[:,6]>0))
