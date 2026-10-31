import csv,pickle
from pathlib import Path
from collections import defaultdict
RB=Path('/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs')
out=pickle.load(open('s28_paths.pkl','rb'))
allp=defaultdict(list)
for rn in {k[0] for k in out}:
    for r in csv.DictReader(open(RB/rn/'design_paths.csv')):
        if r['corner']!='Slow': continue
        allp[(rn,r['design'])].append((int(r['path_index']),float(r['slack_ns']),float(r['datapath_delay_ns'])))
print('part design impl nexported slack100-wns(ns) agedAct_shift kmax_bound kmax_act cand_bound cand_act margin_act% margin_ub%')
for k,v in sorted(out.items(),key=lambda x:x[0][1]):
    res=v['res']; P=v['P']
    wns=min(r['slack'] for r in res)
    aged=min(r['slack']-r['v2_activity'] for r in res)
    kb=max(r['v2_bound']/r['dly'] for r in res)
    ka=max(r['v2_activity']/r['dly'] for r in res)
    top=set(r['idx'] for r in res)
    rest=[p for p in allp[k] if p[0] not in top]
    s100=max(r['slack'] for r in res)
    cb=[p for p in rest if p[1]-kb*p[2]<aged]
    ca=[p for p in rest if p[1]-ka*p[2]<aged]
    # upper bound on margin if every candidate aged at kb
    agedub=min([aged]+[p[1]-kb*p[2] for p in rest])
    crit=P-wns
    print(k[1].split('.')[-1][:6],k[1].rsplit('.',2)[0],len(allp[k]),round(s100-wns,3),round(wns-aged,4),round(kb,4),round(ka,4),len(cb),len(ca),round(100*(wns-aged)/crit,3),round(100*(wns-agedub)/crit,3))
