import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.dont_write_bytecode=True
import kit,cars
from kit import *
MODS=[cars]
for n in('small','cars2','big'):
    try:MODS.append(__import__(n))
    except ModuleNotFoundError:pass
def find(n):
    for m in MODS:
        if hasattr(m,n):return getattr(m,n)
out=sys.argv[sys.argv.index('--')+1]
for k in sys.argv[sys.argv.index('--')+2:]:
    t=time.time();P={};W=next(m.WHEELS[k] for m in MODS if k in getattr(m,'WHEELS',{}))
    for q,tag in((1,''),(0,'1')):
        kit.Q=q;reset();find(k)();P['body'+tag]=arrs=list(PARTS)
        # keep pieces from being wiped: write each level as soon as it is made
        kit.HOLD=getattr(kit,'HOLD',{});kit.HOLD['body'+tag]=arrays(arrs)
        for w in dict.fromkeys(x[3] for x in W):reset();find('W_'+w)();kit.HOLD['wheel_'+w+tag]=arrays(list(PARTS),floor=False)
    H=kit.HOLD;kit.arrays=lambda L,**o:H[L];ship(f'{out}/{k}.bin',{n:n for n in H},{'wheels':[list(x) for x in W]});kit.HOLD={};kit.arrays=arrays;print('BUILT',k,round(time.time()-t,1),'s',os.path.getsize(f'{out}/{k}.bin')//1024,'kB')
