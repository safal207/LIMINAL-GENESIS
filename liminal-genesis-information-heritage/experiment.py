"""Two independent seed blocks, matched arms, descriptive paired intervals."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean, stdev
from math import sqrt
from model import ARMS, STRENGTHS, LAGS, DRIVE, N, K, run


def interval(d):
    m=mean(d); h=1.96*stdev(d)/sqrt(len(d))
    return [round(x,6) for x in (m,m-h,m+h)]


def experiment(out, n=100):
    if not 2<=n<=1000:
        raise ValueError('invalid sample size')
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    rows=[]; summary=[]; contrasts=[]
    for series,start in ((1,9000),(2,11000)):
        seeds=range(start,start+n)
        for strength in STRENGTHS:
            groups={}
            for arm in ARMS:
                g={}
                for seed in seeds:
                    for r in run(seed,arm,strength):
                        row=dict(series=series,strength=strength,arm=arm,seed=seed,**r)
                        rows.append(row); g[seed,r['lag']]=row
                groups[arm]=g
                for lag in LAGS:
                    v=[g[s,lag] for s in seeds]
                    summary.append(dict(series=series,strength=strength,arm=arm,lag=lag,
                        match=mean(r['match'] for r in v),gain=interval([r['match']-r['initial'] for r in v]),
                        drive_moves=mean(r['drive_moves'] for r in v)))
            for a,b in (('direct','direct_shuffled'),('field','field_shuffled'),('direct','none'),('field','none')):
                for lag in LAGS:
                    contrasts.append(dict(series=series,strength=strength,a=a,b=b,lag=lag,
                        match=interval([groups[a][s,lag]['match']-groups[b][s,lag]['match'] for s in seeds])))
    result=dict(sites=N,particles=K,drive=DRIVE,trajectories=len(rows)//len(LAGS),observations=len(rows),
                seeds=2*n,summary=summary,contrasts=contrasts)
    with (out/'runs.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default='results');p.add_argument('--n',type=int,default=100)
    a=p.parse_args();experiment(a.out,a.n)
