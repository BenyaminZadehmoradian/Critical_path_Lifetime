import sys, csv, pickle, statistics as stt
from pathlib import Path
import numpy as np
ROOT=Path('/home/claude/critical_path_lifetime')
sys.path.insert(0,str(ROOT/'scripts')); sys.path.insert(0,str(ROOT/'src'))
import s27_budget_v2 as S
base=Path('/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs')
try:
    d28,d16=pickle.load(open('s27_dc.pkl','rb'))
except Exception:
    d28,d16=S.collect_28(base),S.collect_16(base); pickle.dump((d28,d16),open('s27_dc.pkl','wb'))
dists=S.amp_dists()
# per-design implementation values (S28 deduped spread set), activity case
PART={'7s':'xc7a35tcpg236-1','usp':'xczu3eg-sbva484-1-i'}
imp={}
for r in csv.DictReader(open(ROOT/'studies/S28_implementation_spread/impl_factors.csv')):
    if r['case']=='activity': imp.setdefault((r['part'],r['design']),{})[r['impl']]=float(r['margin_over_design_median'])
med={}
for r in csv.DictReader(open(ROOT/'studies/S28_implementation_spread/spread.csv')):
    if r['case']=='activity': med[(r['part'],r['design'])]=float(r['median_pct_crit'])
ref={}
for r in csv.DictReader(open(ROOT/'studies/S22_per_design_margins/per_design.csv')):
    if r['workload']=='random': ref[(r['part'],r['design'])]=float(r['activity_pct_of_critical_delay'])
orig=S.margins
MODE='pooled'
def margins(dc,c):
    c=dict(c)
    if MODE!='pooled' and 'impl' in c:
        b=dc['design'].split('.')[0]; key=(PART[dc['fam']],b)
        u=c['impl_u']
        xs=np.sort(np.array(list(imp[key].values())))*med[key]
        if MODE=='perdesign_rel_ref': xs=xs/ref[key]          # m_i / m_ref: sample this design's implementations
        elif MODE=='perdesign_rel_median': xs=xs/med[key]
        c['impl']=xs[np.minimum((u*len(xs)).astype(int),len(xs)-1)]
    return orig(dc,c)
S.margins=margins
oinputs=S.inputs
KLO=None
def inputs(fam,amp=None):
    inp=oinputs(fam,amp)
    if MODE!='pooled':
        f,desc,src=inp['impl']; inp['impl_u']=(lambda u:u,desc,src); inp['impl']=(lambda u:np.ones_like(u),'',''); 
    if fam=='usp' and KLO is not None:
        inp['kappa']=(S.lin(KLO,S.kappa_20y_dc0()),'','')
    return inp
def run(mode,klo=None,N=8192,amp='loguniform_near_nominal'):
    global MODE,KLO; MODE=mode; KLO=klo
    rng=np.random.default_rng(1)
    out={}
    for fam,dcs,a in (('usp',d16,None),('7s',d28,dists[amp])):
        inp=inputs(fam,a)
        names=list(inp)
        rows=[]
        for dc in dcs:
            fA,fAc,S1,ST,_,_=S.sobol(dc,inp,N,rng,nboot=2)
            q=np.percentile(100*fAc,[5,50,95])
            sti={n:ST[j] for j,n in enumerate(names)}
            rows.append((dc['design'],q,sti))
        for wl in ('random','idle'):
            rs=[r for r in rows if r[0].endswith(wl)]
            print(mode,klo,fam,wl,'median P5/P50/P95 crit',[round(stt.median(r[1][i] for r in rs),2) for i in range(3)],'max P95',round(max(r[1][2] for r in rs),2),
                  'ST impl med', round(stt.median(r[2].get('impl_u',r[2].get('impl',0)) for r in rs),3),'ST kappa',round(stt.median(r[2].get('kappa',0) for r in rs),3) if fam=='usp' else '')
            if fam=='usp' and wl=='random':
                for r in rs: print('   ',r[0],[round(x,2) for x in r[1]], 'ST impl',round(r[2].get('impl_u',r[2].get('impl',0)),3))
run('pooled')
run('perdesign_rel_median')
run('perdesign_rel_ref')
run('pooled',klo=2.99)
run('perdesign_rel_ref',klo=2.99)
