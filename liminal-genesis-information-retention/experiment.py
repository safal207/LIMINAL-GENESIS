"""Independent calibration and two disjoint evaluation seed blocks."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean, stdev
from math import sqrt
from model import SETTINGS, MODES, LAGS, pair, histories, events, trajectory


def total_moves(seed, mode, loss, noise, slow):
    stream=events(seed+20000,max(LAGS))
    return sum(trajectory(s,stream,mode,loss,noise,slow)[512][1] for s in histories(seed))


def calibrate(loss, noise, n=24):
    seeds=range(100,100+n)
    target=mean(total_moves(s,'local',loss,noise,100) for s in seeds)
    candidates={p:mean(total_moves(s,'slow',loss,noise,p) for s in seeds) for p in range(0,101,2)}
    chosen=min(candidates,key=lambda p:(abs(candidates[p]-target),p))
    return dict(slow=chosen,target=target,matched=candidates[chosen])


def interval(d):
    m=mean(d); h=1.96*stdev(d)/sqrt(len(d))
    return [round(x,6) for x in (m,m-h,m+h)]


def experiment(out, n=80, calibration_n=24):
    if not 2<=n<=1000 or not 2<=calibration_n<=100:
        raise ValueError('invalid sample sizes')
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    rows=[]; calibration=[]; summary=[]; contrasts=[]
    for loss,noise in SETTINGS:
        cal=calibrate(loss,noise,calibration_n)
        calibration.append(dict(loss=loss,noise=noise,**cal))
        for series,start in ((1,5000),(2,7000)):
            group={}
            for mode in MODES:
                group[mode]={}
                for seed in range(start,start+n):
                    for r in pair(seed,mode,loss,noise,cal['slow']):
                        row=dict(series=series,loss=loss,noise=noise,mode=mode,seed=seed,**r)
                        rows.append(row);group[mode][seed,r['lag']]=row
                for lag in LAGS:
                    g=[group[mode][s,lag] for s in range(start,start+n)]
                    summary.append(dict(series=series,loss=loss,noise=noise,mode=mode,lag=lag,
                        bonds=interval([r['bond_diff'] for r in g]),probe=interval([r['probe_diff'] for r in g]),
                        moves=mean(r['moves'] for r in g)))
            for control in ('slow','neutral'):
                for lag in LAGS:
                    a,b=group['local'],group[control]
                    contrasts.append(dict(series=series,loss=loss,noise=noise,control=control,lag=lag,
                        **{metric:interval([a[s,lag][metric]-b[s,lag][metric] for s in range(start,start+n)])
                           for metric in ('bond_diff','probe_diff','moves')}))
    result=dict(pairs=len(rows)//len(LAGS),observations=len(rows),calibration=calibration,summary=summary,contrasts=contrasts)
    with (out/'runs.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default='results');p.add_argument('--n',type=int,default=80)
    a=p.parse_args();experiment(a.out,a.n)
