from testrun import *
import shutil
for k in ['cleanaudit','ctrl2']:
 for n in ('offline.json','hypotheses.json','tests.log'):shutil.copyfile(w/'execVDT'/n,w/k/n)
 for x,s in [('compare','compare'),('bundle','build'),('verify','verify bundle')]:run((x+k,k,'05_Code/bundle.py '+s))
