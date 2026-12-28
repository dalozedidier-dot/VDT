"""Simulations contrefactuelles exploratoires, sans mesure biologique nouvelle."""
from mecanisme import BASE, np, pd
import sys
sys.path.insert(0,str(BASE))
from kriukov import advance

def main():
    rt=np.arange(10,61)/5
    zero=rt*0
    initial=(zero,zero+100e-6,zero+5e-6)
    exposed,_=advance(initial,rt,.001,1800)
    doses=np.array([.2,.4,.6,.8,1.,1.2])
    frames=[]
    for minutes in (30,60,90,120):
        exposed,trace=advance(exposed,rt,0.,1800)
        n,g,x=exposed
        deviation=np.abs(trace[-301:]-5).max(0)
        drift=np.abs(np.diff(trace[-301:],axis=0)).max(0)*60
        setups=[exposed,(zero,g,x),initial]
        state=tuple(np.concatenate([np.tile(v[i],len(doses)) for v in setups]) for i in range(3))
        _,p=advance(state,np.tile(rt,3*len(doses)),np.tile(np.repeat(doses*.001,len(rt)),3),1800)
        low=p[-301:].min(0).reshape(3,len(doses),-1)
        for dose,vals in zip(doses,low.transpose(1,0,2)):
            frames.append(pd.DataFrame(dict(wash_min=minutes,rt_min=rt,dose_mM=dose,
                nd_uM=n*1e6,tr_uM=x*1e6,deviation=deviation,drift=drift,
                exposed=vals[0],nd_reset=vals[1],naive=vals[2])))
    a=pd.concat(frames,ignore_index=True)
    a.to_csv('panel_retour.csv',index=False)
    rows=[]
    for tol in [.1,.5,1.]:
        for level in [15,20,25,30]:
            for minutes,b in a.groupby('wash_min'):
                d=b[(b.deviation<=tol)&(b.drift<=.1)]
                rows.append([minutes,tol,level,d.rt_min.nunique(),len(d),
                    ((d.exposed>=level)!=(d.naive>=level)).sum(),
                    ((d.nd_reset>=level)!=(d.naive>=level)).sum(),
                    (d.exposed-d.naive).abs().max(),(d.nd_reset-d.naive).abs().max()])
    s=pd.DataFrame(rows,columns=['wash_min','tolerance','threshold','times','pairs','changed','changed_after_reset','max_diff','max_diff_after_reset'])
    s.to_csv('sensibilite_retour.csv',index=False)
    print(s.query('tolerance==1 and threshold==20').to_string(index=False))
if __name__=='__main__':main()
