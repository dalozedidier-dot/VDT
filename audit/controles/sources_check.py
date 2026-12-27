import zipfile,json,hashlib,pandas as pd,sys
from pathlib import Path as P
c=P("execVDT/cache")
z=zipfile.ZipFile(c/"enz.zip")
print("4TU",z.read("Dataset15_Experimental data.opju")==P("audit.opju").read_bytes())
print("Zenodo",hashlib.md5((c/"corail.zip").read_bytes()).hexdigest(),json.loads((c/"corail.json").read_bytes())["files"][0]["checksum"])
a=pd.read_csv("controleVDT/13_Recifs/suivi.csv")
b=pd.read_csv(zipfile.ZipFile(c/"corail.zip").open("data/processed/manta tow by reef 2021.csv"),encoding="latin1")
print(a.shape,b.shape,b.columns[:10],flush=True)
try:pd.testing.assert_frame_equal(a,b[a.columns]);print("reef OK")
except Exception as e: print(str(e)[:250])
z=zipfile.ZipFile(c/"battery.zip")
tree={x["path"]:x["sha"] for x in json.loads((c/"batteries.json").read_bytes())["tree"]}
def get(n):
 p="archive/cleaned_dataset/"+n
 d=z.read(z.namelist()[0]+p)
 assert hashlib.sha1(b"blob %d\0"%len(d)+d).hexdigest()==tree[p]
 f=c/"cells"/n
 f.parent.mkdir(exist_ok=True,parents=True)
 f.write_bytes(d)
 return f
m=pd.read_csv(get("metadata.csv"))
files=set(m[m.battery_id.isin(["B0005","B0006","B0007","B0018"])].filename)
for n in files:
 assert P(n).name==n
 get("data/"+n)
print("battery",len(files))
from testrun import run
run(("cells","execVDT","14_Batteries/orbite.py cache/cells"))
pd.testing.assert_frame_equal(pd.read_csv("controleVDT/14_Batteries/orbites.csv"),pd.read_csv("execVDT/14_Batteries/orbites.csv"))
print("cells OK")
