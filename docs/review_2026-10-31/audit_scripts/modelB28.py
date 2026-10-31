import sys
from pathlib import Path
import numpy as np
ROOT=Path('/home/claude/critical_path_lifetime')
sys.path.insert(0,str(ROOT/'scripts')); sys.path.insert(0,str(ROOT/'src'))
import s24_usp_sensitivity as B24
M=B24.M; A,AG,R=M.A,M.AG,M.R
run=Path('/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261028T203546Z_activity_spread_zu3eg')
dm=B24.d_model(); lw,rw,_,ms,_,_=B24.resource_edges()
fD,_=B24.make_fun(dm,0.05); fL,_=B24.make_fun(lw/ms,0.05); fR,_=B24.make_fun(rw/ms,0.05)
g=M.P['f16']['g_delay']; fro=M.P['f16']['f_RO']; r=M.P['f16']['r']; aL=g/(1-fro*(1-r))
sp, rate, belpin, slack, part, period, info = M.load_run(run)
res={}
for f in sorted((run/'reports').glob('des_*_Slow.txt')):
    d=f.name[4:-9]
    paths=[(slack[(d,i)],AG.elements(t),sp.get((d,i),{})) for i,t in R.split_reports(f.read_text()) if (d,i) in slack]
    paths=[p for p in paths if p[1]]
    wns=min(p[0] for p in paths); crit=period[d]-wns
    mA=wns-min(s-B24.path_age(e,q,lambda v:aL*fD(v),lambda v:aL*r*fD(v)) for s,e,q in paths)
    mB=wns-min(s-B24.path_age(e,q,lambda v:g*fL(v),lambda v:g*fR(v)) for s,e,q in paths)
    res[d]=(100*mA/crit,100*mB/crit)
for b in ('aes','picorv32','sha256','chacha'):
    ks=sorted(k for k in res if k.startswith(b+'.'))
    a=[res[k][0] for k in ks]; bb=[res[k][1] for k in ks]
    print(b,[k.split('.')[1][:8] for k in ks]); print('  A',[round(x,3) for x in a],'max/min',round(max(a)/min(a),2)); print('  B',[round(x,3) for x in bb],'max/min',round(max(bb)/min(bb),2))
