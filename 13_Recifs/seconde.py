"""Une observation par récif et par paire, sans réutilisation dans une analyse."""
from pathlib import Path
import pandas as pd
import numpy as np
from itertools import product
d=pd.read_csv(Path(__file__).with_name('suivi.csv'),dtype={'REEF_ID':str})
p=d.pivot(index='REEF_ID',columns='REPORT_YEAR',values='MEAN_LIVE_CORAL')
reg=d.groupby('REEF_ID').Region.first()
for threshold in [.8,.9,1.]:
    a,b=[],[]
    for y in range(1985,2021):
        for reef,v in p.reindex(columns=range(y-2,y+2)).dropna().iterrows():
            start,low,now,end=v
            if min(start,now)<=0: continue
            row=(reef,y,now,int(end<=.7*now),reg[reef])
            if low<=.7*start and now>=threshold*start and now>low: a.append(row)
            if min(start,low)>=.9*now and max(start,low)<=1.1*now: b.append(row)
    for regional in [True,False]:
        for tol in [2,5]:
            pairs=sorted((abs(x[2]-z[2]),x,z) for x,z in product(a,b)
                         if x[0]!=z[0] and x[1]==z[1] and abs(x[2]-z[2])<=tol
                         and (not regional or x[4]==z[4]))
            used=set()
            out=[]
            for dist,x,z in pairs:
                if x[0] in used or z[0] in used: continue
                used.update([x[0],z[0]])
                out.append((x[3],z[3]))
            print(threshold,regional,tol,len(a),len(out),np.sum(out,axis=0))
