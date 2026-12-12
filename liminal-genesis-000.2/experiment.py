import csv
import json
from pathlib import Path
from statistics import mean
from model import Config, MODES, run

# Frozen design, two independent sets of paired seeds, including no-energy control.
def experiment(out=Path('results'), n=50):
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for series,start in ((1,1000),(2,2000)):
        for seed in range(start,start+n):
            for mode in (*MODES,'no_energy'):
                row=run('cycle' if mode=='no_energy' else mode,seed,Config(energy_feed=0) if mode=='no_energy' else Config())
                rows.append(dict(row,mode=mode,series=series))
    with (out/'runs.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    summary=[]
    for series in (1,2):
        for mode in (*MODES,'no_energy'):
            g=[r for r in rows if r['series']==series and r['mode']==mode]
            summary.append(dict(series=series,mode=mode,n=len(g),**{k:mean(r[k] for r in g) for k in ('pre','post','tail_total','tail_complete','recovered','ledger')}))
    contrasts=[]
    for series in (1,2):
        for a,b in [('cycle','disabled'),('cycle','shuffled'),('local_field','shuffled_field')]:
            g={m:{r['seed']:r for r in rows if r['series']==series and r['mode']==m} for m in (a,b)}
            diffs=[g[a][s]['tail_total']-g[b][s]['tail_total'] for s in g[a]]
            # Paired normal approximation; descriptive, not preregistered significance claim.
            from statistics import stdev
            d=mean(diffs); se=stdev(diffs)/len(diffs)**.5 if len(diffs)>1 else 0
            contrasts.append(dict(series=series,a=a,b=b,mean=d,ci95=[d-1.96*se,d+1.96*se]))
    result={'config':vars(Config()),'summary':summary,'contrasts':contrasts,'runs':len(rows)}
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__':
    print(json.dumps(experiment(),indent=2))
