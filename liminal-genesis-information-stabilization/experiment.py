"""Independent calibration, two disjoint evaluation blocks, paired contrasts."""
import argparse,csv,json
from pathlib import Path
from statistics import mean,stdev
from math import sqrt
from model import ARMS,MODES,STRENGTHS,NOISES,LAGS,drive,events,trajectory


def calibrate(strength,noise,channel,n=16):
    cases=[(*drive(s,a,strength),events(s+400000,512))
           for s in range(100,100+n) for a in (channel,channel+'_shuffled')]
    def mobility(mode,p):
        return mean(trajectory(d,x,e,mode,noise,p)[-1]['moves'] for d,x,e in cases)
    target=mobility('local',100)
    scores={p:mobility('slow',p) for p in range(0,101,5)}
    p=min(scores,key=lambda p:(abs(scores[p]-target),p))
    return dict(p=p,target=target,matched=scores[p])


def interval(d):
    m=mean(d); h=1.96*stdev(d)/sqrt(len(d))
    return [round(x,6) for x in (m,m-h,m+h)]


def experiment(out,n=60,cal_n=16):
    if not 2<=n<=1000 or not 2<=cal_n<=100: raise ValueError('invalid sample sizes')
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    rows=[];summary=[];contrasts=[];calibration=[]
    for strength in STRENGTHS:
        for noise in NOISES:
            cal={c:calibrate(strength,noise,c,cal_n) for c in ('direct','field')}
            calibration.extend(dict(strength=strength,noise=noise,channel=c,**v) for c,v in cal.items())
            for series,start in ((1,13000),(2,15000)):
                seeds=range(start,start+n); g={}
                for seed in seeds:
                    stream=events(seed+400000,512)
                    for arm in ARMS:
                        d,x=drive(seed,arm,strength)
                        p=cal['field' if arm.startswith('field') else 'direct']['p']
                        for mode in MODES:
                            for v in trajectory(d,x,stream,mode,noise,p):
                                row=dict(series=series,strength=strength,noise=noise,seed=seed,arm=arm,mode=mode,**v)
                                rows.append(row);g[seed,arm,mode,v['lag']]=row
                for arm in ARMS:
                    for mode in MODES:
                        for lag in LAGS:
                            v=[g[s,arm,mode,lag] for s in seeds]
                            summary.append(dict(series=series,strength=strength,noise=noise,arm=arm,mode=mode,lag=lag,
                                match=mean(r['match'] for r in v),moves=mean(r['moves'] for r in v)))
                for channel in ('direct','field'):
                    for lag in LAGS:
                        def contrast(s,m):
                            return g[s,channel,m,lag]['match']-g[s,channel+'_shuffled',m,lag]['match']
                        for mode in MODES:
                            contrasts.append(dict(series=series,strength=strength,noise=noise,channel=channel,lag=lag,
                                mode=mode,transfer=interval([contrast(s,mode) for s in seeds]),
                                local_minus_mode=interval([contrast(s,'local')-contrast(s,mode) for s in seeds])))
    result=dict(trajectories=len(rows)//len(LAGS),observations=len(rows),seeds=2*n,calibration=calibration,summary=summary,contrasts=contrasts)
    with (out/'runs.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default='results');p.add_argument('--n',type=int,default=60)
    a=p.parse_args();experiment(a.out,a.n)
