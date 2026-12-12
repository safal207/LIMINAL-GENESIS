import csv, json, statistics, random
from dataclasses import replace
from pathlib import Path
from .model import Rules, World

ARMS={'pulse_off':Rules(),'uniform_off':Rules(exposure='uniform'),'no_drive':Rules(exposure='none'),'pulse_local':Rules(field_mode='local'),'pulse_shuffled':Rules(field_mode='shuffled')}

def run(n=100, seed_start=1000, drive_ticks=160, quiet_ticks=80):
    rows=[]
    for seed in range(seed_start,seed_start+n):
        for arm,r in ARMS.items():
            w=World(r,seed)
            for _ in range(drive_ticks): w.step()
            before=w.metrics(); original=set(w.bonds.items())
            for _ in range(quiet_ticks): w.step(False)
            after=w.metrics()
            rows.append(dict(seed=seed,arm=arm,**{'drive_'+k:v for k,v in before.items()},**{'quiet_'+k:v for k,v in after.items()},surviving_original=len(original & set(w.bonds.items()))))
    return rows

def summarize(rows):
    metrics=['drive_bonds','drive_largest','drive_aged_bonds','quiet_bonds','quiet_largest','surviving_original','drive_injected']
    summary={a:{m:statistics.mean(r[m] for r in rows if r['arm']==a) for m in metrics} for a in ARMS}
    # Paired bootstrap across seeds, descriptive unadjusted intervals.
    contrasts={}; rng=random.Random(314159)
    for a,b in [('pulse_off','uniform_off'),('pulse_off','no_drive'),('pulse_local','pulse_off'),('pulse_local','pulse_shuffled')]:
        aa={r['seed']:r for r in rows if r['arm']==a}; bb={r['seed']:r for r in rows if r['arm']==b}
        for m in ['drive_bonds','drive_largest','surviving_original']:
            d=[aa[s][m]-bb[s][m] for s in sorted(aa)]; n=len(d)
            boot=sorted(statistics.mean(rng.choices(d,k=n)) for _ in range(2000))
            contrasts[f'{a}-{b}:{m}']={'mean':statistics.mean(d),'ci95':[boot[50],boot[1949]]}
    return {'runs':len(rows),'summary':summary,'paired_contrasts':contrasts}

if __name__=='__main__':
    out=Path('results'); out.mkdir(exist_ok=True)
    for name,start in [('primary',1000),('replication',2000)]:
        rows=run(seed_start=start)
        with (out/f'{name}.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
        report=summarize(rows); (out/f'{name}.json').write_text(json.dumps(report,indent=2)); print(name,json.dumps(report['summary'],indent=2))
