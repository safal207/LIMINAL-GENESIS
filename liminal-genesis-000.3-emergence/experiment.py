"""Exhaustive discovery then held-out evaluation; seed pairs share resources."""
import argparse
import csv
import json
from pathlib import Path
from random import Random
from statistics import mean
from model import Config, GRAPHS, CONTROLS, RING, SELF, run


def name(rule):
    return rule if isinstance(rule, str) else ''.join(map(str, rule))


def interval(deltas):
    rng = Random(874)
    values = sorted(mean(rng.choices(deltas, k=len(deltas))) for _ in range(2000))
    return [values[50], values[1949]]


def experiment(out, discovery=30, heldout=100):
    if not (2 <= discovery <= 1000 and 2 <= heldout <= 1000):
        raise ValueError('invalid sample sizes')
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    rows = []
    def collect(phase, rules, seeds):
        for seed in seeds:
            for rule in rules:
                rows.append(dict(phase=phase, seed=seed, rule=name(rule), **run(rule, seed)))
    collect('discovery', GRAPHS, range(1000, 1000+discovery))
    scores = {name(g): mean(r['tail'] for r in rows if r['rule']==name(g)) for g in GRAPHS}
    winner = max(GRAPHS, key=lambda g: scores[name(g)])
    rules = tuple(dict.fromkeys((winner, RING, SELF, *CONTROLS)))
    collect('heldout', rules, range(3000, 3000+heldout))
    data = {name(g): {r['seed']:r for r in rows if r['phase']=='heldout' and r['rule']==name(g)} for g in rules}
    summary = {k:{m:mean(r[m] for r in v.values()) for m in ('pre','outage_end','tail','diversity','recovered','injected','fed')} for k,v in data.items()}
    ref = data[name(winner)]
    contrasts = {}
    for key, group in data.items():
        if key == name(winner): continue
        d = [ref[s]['tail']-group[s]['tail'] for s in ref]
        contrasts[key] = dict(mean=mean(d), ci95=interval(d))
    result = dict(config=vars(Config()), discovery_scores=scores, winner=name(winner),
                  heldout=summary, contrasts=contrasts, runs=len(rows),
                  ticks=len(rows)*Config().steps, all_ledgers=all(r['ledger'] for r in rows))
    with (out/'runs.csv').open('w', newline='') as f:
        writer=csv.DictWriter(f, fieldnames=rows[0]); writer.writeheader(); writer.writerows(rows)
    (out/'summary.json').write_text(json.dumps(result, indent=2)+'\n')
    return result

if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('--out',default='results')
    a=p.parse_args(); print(json.dumps(experiment(a.out), indent=2))
