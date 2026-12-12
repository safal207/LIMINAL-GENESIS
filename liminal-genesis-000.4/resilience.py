"""Bounded digital graph model; no biological or physical energy model."""
import csv
import itertools
import json
import random
from pathlib import Path
from statistics import mean, stdev
from math import sqrt

GRAPHS = {'6': (5,0,1,2,3,4), '4+2': (3,0,1,2,5,4),
          '3+3': (2,0,1,5,3,4), '2+2+2': (1,0,3,2,5,4)}
TABLE = {g: tuple(sum(((s >> j) & 1) << i for i,j in enumerate(p))
                  for s in range(64)) for g,p in GRAPHS.items()}
DECAYS = (.04,.08,.16)
REPAIRS = (.25,.45,.65)
DURATIONS = (5,20,40)
RECOVERY = 40


def noise(seed, decay, repair, ticks):
    rng = random.Random(seed)
    return [(sum((rng.random() >= decay) << i for i in range(6)),
             sum((rng.random() < repair) << i for i in range(6)))
            for _ in range(ticks)]


def initial(seed, count):
    return sum(1 << i for i in random.Random(seed + 100000).sample(range(6),count))


def run(g, state, draws, outage):
    trace = [state]
    for t,(keep,repair) in enumerate(draws):
        state = (state & keep) | ((TABLE[g][state] & repair) if t >= outage else 0)
        trace.append(state)
    return trace


def ci(values):
    m = mean(values)
    d = 1.96 * stdev(values) / sqrt(len(values)) if len(values)>1 else 0
    return [m,m-d,m+d]


def experiment(n=100):
    for start,decay,repair,duration,count in itertools.product(
            (1000,2000),DECAYS,REPAIRS,DURATIONS,(3,6)):
        data = {g: [] for g in GRAPHS}
        for seed in range(start,start+n):
            state = initial(seed,count)
            draws = noise(seed,decay,repair,duration+RECOVERY)
            for g in GRAPHS:
                a = run(g,state,draws,duration)
                b = run(g,state,draws,0)
                data[g].append((a[duration].bit_count(),a[-1].bit_count(),b[-1].bit_count()))
        ring = data['6']
        for g,rows in data.items():
            survivors = [a for s,a,b in rows if s>0]
            contrasts = [(r[1]-r[2])-(a-b) for r,(s,a,b) in zip(ring,rows)]
            final_diff = [r[1]-a for r,(s,a,b) in zip(ring,rows)]
            c = ci(contrasts)
            f = ci(final_diff)
            yield dict(seed_group=start,decay=decay,repair=repair,outage=duration,
                       initial=count,graph=g,n=n,survivors=len(survivors),
                       outage_end=mean(s for s,a,b in rows),final=mean(a for s,a,b in rows),
                       control_final=mean(b for s,a,b in rows),
                       conditional_final=mean(survivors) if survivors else None,
                       loss=mean(b-a for s,a,b in rows),
                       ring_final_diff=f[0],ring_final_lo=f[1],ring_final_hi=f[2],
                       ring_relative_resilience=c[0],relative_lo=c[1],relative_hi=c[2])


def summarize(rows):
    comparisons = [r for r in rows if r['graph']!='6']
    groups = {}
    for g in GRAPHS:
        a = [r for r in rows if r['graph']==g]
        groups[g] = {k:mean(r[k] for r in a) for k in ('outage_end','final','control_final','loss','ring_relative_resilience')}
    # Replication: same setting must have same directional interval exclusion in both blocks.
    pairs = {}
    for r in comparisons:
        key = tuple(r[k] for k in ('decay','repair','outage','initial','graph'))
        pairs.setdefault(key,[]).append(r)
    return dict(rows=len(rows),runs=sum(2*r['n'] for r in rows),
                ticks=sum(2*r['n']*(r['outage']+RECOVERY) for r in rows),
                groups=groups,comparisons=len(pairs),
                replicated_positive=sum(all(r['relative_lo']>0 for r in p) for p in pairs.values()),
                replicated_negative=sum(all(r['relative_hi']<0 for r in p) for p in pairs.values()),
                nominal=dict(note='Exploratory paired normal intervals, unadjusted; not confirmatory.'))


if __name__ == '__main__':
    rows = list(experiment())
    out = Path(__file__).parent
    with (out/'results.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    summary=summarize(rows)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
