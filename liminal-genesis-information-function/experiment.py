"""Paired evaluation with independent mobility calibration and exact cue reliability mixture."""
import argparse,csv,json
from pathlib import Path
from statistics import mean,stdev
from math import sqrt
from model import ARMS,NOISES,LAGS,HORIZON,actions,payoff,drive,events,step


def calibrate(noise,lag,n=24):
    cases=[(drive(s,c,'local'),events(s+30000,lag)) for s in range(100,100+n) for c in (0,1)]
    def mobility(mode,p):
        total=[]
        for start,stream in cases:
            x=start[:];total.append(sum(step(x,i,u,mode,noise,p) for i,u in stream))
        return mean(total)
    target=mobility('local',100)
    scores={p:mobility('slow',p) for p in range(0,101,2)} if lag else {100:0}
    p=min(scores,key=lambda p:(abs(scores[p]-target),p))
    return dict(noise=noise,lag=lag,p=p,target=target,matched=scores[p])


def interval(d):
    m=mean(d);h=1.96*stdev(d)/sqrt(len(d))
    return [round(x,6) for x in (m,m-h,m+h)]


def experiment(out,n=120,cal_n=24):
    if not 2<=n<=1000 or not 2<=cal_n<=100: raise ValueError('invalid sample sizes')
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    rows=[];summary=[];contrasts=[];calibration=[]
    for noise in NOISES:
        for lag in LAGS:
            cal=calibrate(noise,lag,cal_n);calibration.append(cal)
            for series,start in ((1,17000),(2,19000)):
                group={}
                for seed in range(start,start+n):
                    for arm in ARMS:
                        case=[]
                        for cue in (0,1):
                            a,moves=actions(seed,cue,arm,noise,cal['p'],lag)
                            for match in (0,1):
                                target=cue if match else 1-cue
                                row=dict(series=series,noise=noise,lag=lag,seed=seed,arm=arm,cue=cue,match=match,moves=moves,
                                         planned_correct=sum(x==target for x in a),**payoff(a,target))
                                rows.append(row);case.append(row)
                        group[seed,arm]=case
                for reliability in (0.5,0.75,1.0):
                    def metric(seed,arm,key):
                        g=group[seed,arm]
                        return sum(r[key]*(reliability if r['match'] else 1-reliability) for r in g)/2
                    for arm in ARMS:
                        summary.append(dict(series=series,noise=noise,lag=lag,reliability=reliability,arm=arm,
                          **{k:mean(metric(s,arm,k) for s in range(start,start+n)) for k in ('planned_correct','correct','energy','survived','received','active','moves')}))
                    for control in ARMS[1:]:
                        contrasts.append(dict(series=series,noise=noise,lag=lag,reliability=reliability,control=control,
                            **{k:interval([metric(s,'local',k)-metric(s,control,k) for s in range(start,start+n)]) for k in ('planned_correct','energy','survived')}))
    result=dict(seeds=2*n,episodes=len(rows),calibration=calibration,summary=summary,contrasts=contrasts)
    with (out/'runs.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default='results');p.add_argument('--n',type=int,default=120)
    a=p.parse_args();experiment(a.out,a.n)
