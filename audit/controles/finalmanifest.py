import csv,json,hashlib,yaml,fitz,docx,io,re,posixpath,subprocess,math,urllib.parse,collections
from pathlib import Path as P
o=P('../outputs/Audit_VDT')
def git(*a):return subprocess.check_output(['git','-C','controleVDT',*a])
rows=[];links=[];cache={}
for ref,wd in [('main','cleanaudit'),('origin/codex/audit-enzymes','ctrl2'),('origin/codex/epi-vdt','ctrl3')]:
 files=dict((n.decode(),meta.split()[2].decode()) for meta,n in (s.split(b'\t',1) for s in git('ls-tree','-rz',ref).split(b'\0') if s))
 for f,h in files.items():
  if h not in cache:cache[h]=git('cat-file','blob',h)
  d=cache[h]; ext=P(f).suffix;stat='ok';info='';bundle=''
  if wd:
   target=f.replace('.github/workflows/','execution/workflows/')
   p=P(wd)/'bundle'/target
   bundle=('identique' if p.read_bytes()==d else 'CRLF' if p.read_bytes().replace(b'\r\n',b'\n')==d.replace(b'\r\n',b'\n') else 'différent') if p.is_file() else 'absent'
  try:
   if ext=='.png':
    from PIL import Image
    im=Image.open(io.BytesIO(d));info=str(im.size);im.verify()
   elif ext=='.pdf':
    doc=fitz.open(stream=d,filetype='pdf');info=f'{len(doc)} pages, {sum(len(x.get_text()) for x in doc)} caractères'
   elif ext=='.docx':info=str(len(docx.Document(io.BytesIO(d)).paragraphs))+' paragraphes'
   else:
    t=d.decode('utf-8-sig');info=str(len(t.splitlines()))+' lignes'
    if ext=='.py':compile(t,f,'exec')
    if ext=='.json':json.loads(t)
    if ext=='.yml':yaml.safe_load(t)
    if ext=='.csv':
     r=list(csv.reader(io.StringIO(t),strict=True));bad=sum(len(x)!=len(r[0]) for x in r)
     info=f'{len(r)-1} lignes hors en-tête, {len(r[0])} colonnes, {bad} irrégulières, {len(r)-1-len(set(map(tuple,r[1:])))} répétitions exactes'
     if bad:stat='structure'
    if ext=='.md':
     for url in re.findall(r'\]\(([^)]+)\)',t):
      dest=urllib.parse.unquote(url.split('#')[0])
      if not dest:continue
      path=posixpath.normpath(posixpath.join(posixpath.dirname(f),dest)).lstrip('/')
      links.append([ref,f,url,'externe' if ':' in dest else 'présent' if path in files or any(x.startswith(path+'/') for x in files) else 'à revoir'])
  except Exception as e:stat=str(e)[:110]
  rows.append([ref,f,h,hashlib.sha256(d).hexdigest(),len(d),stat,info,bundle])
 print(ref,len(files),collections.Counter(x[-1] for x in rows if x[0]==ref))
print(len(cache),[r[1:2]+r[5:6] for r in rows if r[5]!='ok'][:6],collections.Counter(l[-1] for l in links))
for file,heads,data in [('inventaire','branche chemin git sha256 octets lecture détail archive',rows),('liens','branche fichier lien état',links)]:
 with (o/(file+'.csv')).open('w',encoding='utf-8-sig',newline='') as fp:
  w=csv.writer(fp);w.writerow(heads.split());w.writerows(data)

