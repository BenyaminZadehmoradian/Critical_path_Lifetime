import sys, csv, pickle
from pathlib import Path
ROOT=Path('/home/claude/critical_path_lifetime')
sys.path.insert(0,str(ROOT/'scripts')); sys.path.insert(0,str(ROOT/'src'))
import s15_element_model_v2 as S15
import numpy as np
RB=Path('/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs')
runs=[RB/'20261028T073551Z_activity_spread_a35t',RB/'20261028T203546Z_activity_spread_zu3eg']
cfg,_=S15.build_cfg()
A,AG,R=S15.A,S15.AG,S15.R
out={}
for run in runs:
    sp, rate, belpin, slack, part, period, info = S15.load_run(run)
    for f in sorted((run/'reports').glob('des_*_Slow.txt')):
        d=f.name[4:-9]
        fam=AG.family(part[d]); c=cfg[fam]
        res=[]
        for idx,txt in R.split_reports(f.read_text()):
            if (d,idx) not in slack: continue
            els=AG.elements(txt)
            if not els: continue
            sps,rts=sp.get((d,idx),{}),rate.get((d,idx),{})
            bp={k[2]:v for k,v in belpin.items() if k[0]==d and k[1]==idx}
            row={}
            for name,(dfun,ffun) in c['cases'].items():
                row[name]=S15.ageing_v2(els,sps,rts,bp,fam,dfun,ffun,c['g'],c['f_ro'],c['r'])[0]
            dly=sum(e['delay'] for e in els)
            netd=sum(e['delay'] for e in els if e['kind']=='net')
            stat=sum(e['delay'] for e in els if e['kind']=='net' and ((v:=sps.get(A._norm(e['net']))) is None or v<=0.05 or v>=0.95))
            res.append(dict(idx=idx,slack=slack[(d,idx)],dly=dly,stat=stat/netd if netd else 0,**row))
        out[(run.name,d)]=dict(res=res,P=period[d],part=part[d],dur=info.get(d,{}).get('duration_s'))
pickle.dump(out,open('s28_paths.pkl','wb'))
print(len(out))
