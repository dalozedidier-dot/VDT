import sys,os,subprocess,pathlib,time,concurrent.futures as cf
w=pathlib.Path(__file__).resolve().parent
env=dict(os.environ,PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',MPLBACKEND='Agg',PYTHONPATH=str(w/'epi/packages')+os.pathsep+str(w/'depaudit'))
def run(spec):
 name,cwd,s=spec
 f=w/'logVDT'/(name+'.log')
 st=time.time()
 with f.open('wb') as h:
  try:r=subprocess.run([sys.executable,*s.split()],cwd=w/cwd,stdout=h,stderr=subprocess.STDOUT,env=env,timeout=900).returncode
  except Exception as e:r=str(e)
 msg=f'{name}\t{r}\t{time.time()-st:.1f}\t{cwd}\t{s}'
 print(msg,flush=True)
 with open(w/'logVDT'/(name+'.status'),'w') as f:f.write(msg)
def seq(tasks):
 for item in tasks:run(item)
if __name__=='__main__':
 root='execVDT'
 groups=[[(n,root,'-m unittest discover -s '+d+' -v') for n,d in zip(['socle','cosmo','acc','enzmain'],['05_Code','09_Cosmologie/scripts','09_Cosmologie/acceleration','15_Enzymes'])]+[('enz2','ctrl2','-m unittest discover -s 15_Enzymes -v'),('epi1','ctrl3','-m unittest discover -s experiments/epigenetic_memory -v'),('epi2','ctrl3','-m unittest discover -s experiments/epigenetic_memory/phase2 -v')],
 [('v09',root,'07_Replication/v09.py'),('cohorte',root,'13_Recifs/cohorte.py --check'),('recifs',root,'13_Recifs/recifs.py --check'),('tendances',root,'14_Batteries/tendances.py')],
 [('run',root,'05_Code/run.py --out offline.json'),('hypotheses',root,'05_Code/hypotheses.py'),('bao',root,'09_Cosmologie/scripts/bao_test.py'),('history',root,'09_Cosmologie/scripts/history_check.py')],
 [('enzymes','ctrl2','15_Enzymes/replication.py ../VDT/15_Enzymes/source.opju')],
 [('temp'+str(i),root+'/11_Temporalisation/'+s.split('/')[0],s.split('/')[1]+'.py') for i,s in enumerate(['controles/test_h4','orbital/test_orbital','audit/audit','audit/horloge_interne','detection/detecteur','detection/detecteur_lisse','filtrage/test_filtre','filtrage/inversion'])]]
 groups[3][0]=('enzymes','ctrl2','15_Enzymes/replication.py ../audit.opju')
 with cf.ThreadPoolExecutor(4) as pool:list(pool.map(seq,groups))
