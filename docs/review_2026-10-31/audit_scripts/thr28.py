import sys, statistics as stt
from pathlib import Path
ROOT=Path('/home/claude/critical_path_lifetime')
sys.path.insert(0,str(ROOT/'scripts')); sys.path.insert(0,str(ROOT/'src'))
import s15_element_model_v2 as S15
A,AG,R=S15.A,S15.AG,S15.R
RB=Path('/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs')
cfg,_=S15.build_cfg()
designs=sys.argv[2].split(',')
run=RB/sys.argv[1]
sp, rate, belpin, slack, part, period, info = S15.load_run(run)
data={}
for f in sorted((run/'reports').glob('des_*_Slow.txt')):
    d=f.name[4:-9]
    if d.split('.')[0] not in designs: continue
    fam=AG.family(part[d]); c=cfg[fam]
    lst=[]
    for idx,txt in R.split_reports(f.read_text()):
        if (d,idx) not in slack: continue
        els=AG.elements(txt)
        if els: lst.append((idx,els,{k[2]:v for k,v in belpin.items() if k[0]==d and k[1]==idx}))
    data[d]=(fam,c,lst)
for thr in (-1,0.0,0.01,0.02,0.05,0.10):
    A.SP_STATIC=thr
    res={}
    for d,(fam,c,lst) in data.items():
        dfun,ffun=c['cases']['v2_activity']
        ages=[(slack[(d,i)], S15.ageing_v2(els,sp.get((d,i),{}),rate.get((d,i),{}),bp,fam,dfun,ffun,c['g'],c['f_ro'],c['r'])[0]) for i,els,bp in lst]
        wns=min(s for s,_ in ages); aged=min(s-a for s,a in ages)
        res[d]=100*(wns-aged)/(period[d]-wns)
    print('thr',thr, {k.split('.')[0]+'.'+k.split('.')[1]:round(v,3) for k,v in res.items()})
