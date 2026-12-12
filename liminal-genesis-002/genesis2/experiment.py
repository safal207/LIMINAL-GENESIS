"""Paired, seeded evaluation; environment oracle is never passed to policies."""
import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from random import Random
from statistics import mean, stdev
from math import sqrt
from .model import State, step
from .policies import Original, RandomPolicy, WindowUCB, DiscountedThompson, Genesis

SCENARIOS = ('stationary', 'abrupt', 'gradual', 'rapid', 'scarcity')
POLICIES = {'genesis_002': Genesis, 'genesis_001': Original,
            'sliding_ucb': WindowUCB, 'discounted_thompson': DiscountedThompson,
            'random': RandomPolicy}
HORIZON = 400

@dataclass(frozen=True)
class Frame:
    context: str
    means: tuple[float,float]
    yields: tuple[int,int]
    switch: bool = False

def schedule(scenario, seed, horizon=HORIZON):
    if scenario not in SCENARIOS or horizon < 1:
        raise ValueError('invalid scenario or horizon')
    rng = Random(seed)
    # Separate randomness for regime, context and measurement noise.
    ctx, noise = Random(seed+10_000), Random(seed+20_000)
    direction = rng.choice((-1,1))
    next_switch = rng.randint(45,90) if scenario in ('abrupt','scarcity') else rng.randint(8,22)
    frames = []
    for t in range(horizon):
        switched = scenario in ('abrupt','scarcity','rapid') and t == next_switch
        if switched:
            direction *= -1
            next_switch += rng.randint(8,22) if scenario == 'rapid' else rng.randint(45,90)
        c = ctx.choice(('light','dark'))
        if scenario == 'gradual':
            # triangular wave, phase offset per seed
            phase = (t + seed % 120) % 120
            delta = direction * (phase/15-2 if phase < 60 else 6-phase/15)
        else:
            delta = direction * (3 if scenario == 'scarcity' else 2)
        if c == 'dark':
            delta = -delta
        center = 4 if scenario == 'scarcity' else 5
        mu = (center+delta, center-delta)
        # Unbiased stochastic rounding of fractional means, plus symmetric noise.
        def sample(x):
            base = int(x)
            return base + int(noise.random() < x-base) + noise.choice((-1,0,1))
        frames.append(Frame(c, mu, tuple(sample(x) for x in mu), switched))
    return frames

def evaluate(policy, frames, *, learning=True):
    state = State()
    regrets, optimal = [], []
    reward = active = 0
    balanced = True
    for f in frames:
        tr = step(state, policy, f.context, f.yields, learning=learning)
        state = tr.after
        a = tr.action
        balanced &= tr.balanced
        reward += tr.offered
        active += a is not None
        # Death is penalized over the FULL horizon, not dropped from denominator.
        regrets.append(max(f.means) - (f.means[a] if a is not None else 0))
        optimal.append(a is not None and f.means[a] == max(f.means))
    recoveries = []
    for i,f in enumerate(frames):
        if not f.switch:
            continue
        end = next((j for j in range(i+1,min(i+40,len(frames))) if frames[j].switch), min(i+40,len(frames)))
        if end-i < 10:
            continue
        latency = next((j+10-i for j in range(i,end-9) if sum(optimal[j:j+10]) >= 8), None)
        recoveries.append(latency)
    return dict(regret=sum(regrets), optimal_rate=mean(optimal), total_reward=reward,
                survived=state.alive, active_steps=active, final_energy=state.energy,
                ledger_valid=balanced, resets=getattr(policy,'resets',0),
                eligible_switches=len(recoveries), recovered=sum(x is not None for x in recoveries),
                recovery_steps=sum(x for x in recoveries if x is not None))

def run(seeds=100, start_seed=1000, horizon=HORIZON):
    if seeds < 2 or horizon < 1:
        raise ValueError('need at least two seeds and positive horizon')
    rows = []
    for scenario in SCENARIOS:
        for seed in range(start_seed,start_seed+seeds):
            frames = schedule(scenario, seed, horizon)
            for name, cls in POLICIES.items():
                rows.append(dict(scenario=scenario,seed=seed,policy=name,
                                 **evaluate(cls(seed+30_000),frames)))
    summaries = []
    for scenario in SCENARIOS:
        group = [r for r in rows if r['scenario']==scenario]
        ref = {r['seed']:r['regret'] for r in group if r['policy']=='genesis_002'}
        for name in POLICIES:
            rs = [r for r in group if r['policy']==name]
            diff = [ref[r['seed']]-r['regret'] for r in rs]
            md, half = mean(diff), 1.96*stdev(diff)/sqrt(len(diff))
            eligible, recovered = sum(r['eligible_switches'] for r in rs), sum(r['recovered'] for r in rs)
            summaries.append(dict(scenario=scenario,policy=name,mean_regret=mean(r['regret'] for r in rs),
                optimal_rate=mean(r['optimal_rate'] for r in rs),survival_rate=mean(r['survived'] for r in rs),
                mean_reward=mean(r['total_reward'] for r in rs),mean_resets=mean(r['resets'] for r in rs),
                recovery_rate=recovered/eligible if eligible else None,
                mean_recovery_steps=sum(r['recovery_steps'] for r in rs)/recovered if recovered else None,
                eligible_switches=eligible,paired_genesis_minus_control=md,approx_95ci=[md-half,md+half]))
    g = [r for r in summaries if r['policy']=='genesis_002']
    criteria = {'all_ledgers_valid':all(r['ledger_valid'] for r in rows),
                'abrupt_survival_at_least_95pct':next(r for r in g if r['scenario']=='abrupt')['survival_rate']>=.95,
                'abrupt_recovery_at_least_80pct':(next(r for r in g if r['scenario']=='abrupt')['recovery_rate'] or 0)>=.8,
                'improves_original_in_abrupt':next(r for r in summaries if r['scenario']=='abrupt' and r['policy']=='genesis_001')['approx_95ci'][1]<0,
                'beats_both_strong_controls_in_abrupt':all(r['approx_95ci'][1]<0 for r in summaries if r['scenario']=='abrupt' and r['policy'] in ('sliding_ucb','discounted_thompson'))}
    return rows, dict(seeds=seeds,start_seed=start_seed,horizon=horizon,criteria=criteria,summary=summaries)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seeds',type=int,default=100)
    p.add_argument('--start-seed',type=int,default=1000)
    p.add_argument('--horizon',type=int,default=HORIZON)
    p.add_argument('--output',type=Path,default=Path('results'))
    a=p.parse_args()
    rows,summary=run(a.seeds,a.start_seed,a.horizon)
    a.output.mkdir(parents=True,exist_ok=True)
    (a.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    with (a.output/'runs.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    print(json.dumps(summary['criteria'],indent=2))

if __name__=='__main__':
    main()
