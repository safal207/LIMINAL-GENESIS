"""Paired histories, disjoint seed blocks, primary lag 32, fixed analysis."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean, stdev
from math import sqrt
from model import LAGS, ARMS, DRIVE, PROBE, N, K, pair


def describe(d):
    m = mean(d)
    half = 1.96*stdev(d)/sqrt(len(d))
    return [round(x, 6) for x in (m, m-half, m+half)]


def experiment(out, n=200):
    if not 2 <= n <= 1000:
        raise ValueError('invalid sample size')
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    rows = [dict(series=series, **pair(seed, lag, arm))
            for series, start in ((1, 1000), (2, 3000))
            for seed in range(start, start+n) for lag in LAGS for arm in ARMS]
    summaries = []
    for series in (1, 2):
        for lag in LAGS:
            for arm in ARMS:
                g = [r for r in rows if (r['series'], r['lag'], r['arm']) == (series, lag, arm)]
                summaries.append(dict(series=series, lag=lag, arm=arm, n=len(g),
                    block_moves=mean(r['block_moves'] for r in g), alt_moves=mean(r['alt_moves'] for r in g),
                    move_contrast=describe([r['alt_moves']-r['block_moves'] for r in g]),
                    bond_contrast=describe([r['block_bonds']-r['alt_bonds'] for r in g]),
                    same_state=mean(r['same_state'] for r in g), same_end=mean(r['same_end'] for r in g)))
    disruption = []
    for series in (1, 2):
        for lag in LAGS:
            groups = {arm: {r['seed']: r for r in rows if (r['series'], r['lag'], r['arm']) == (series, lag, arm)}
                      for arm in ('intact', 'scrambled')}
            a, b = groups['intact'], groups['scrambled']
            disruption.append(dict(series=series, lag=lag,
                moves=describe([(a[s]['alt_moves']-a[s]['block_moves'])-(b[s]['alt_moves']-b[s]['block_moves']) for s in a]),
                bonds=describe([(a[s]['block_bonds']-a[s]['alt_bonds'])-(b[s]['block_bonds']-b[s]['alt_bonds']) for s in a])))
    result = dict(sites=N, particles=K, drive=DRIVE, probe=PROBE, primary_lag=32,
                  pairs=len(rows), trajectories=2*len(rows), conserved=all(r['conserved'] for r in rows),
                  summary=summaries, disruption=disruption)
    with (out/'runs.csv').open('w', newline='') as f:
        w=csv.DictWriter(f, fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
    (out/'summary.json').write_text(json.dumps(result, indent=2)+'\n')
    return result


if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('--out', default='results'); p.add_argument('--n', type=int, default=200)
    a=p.parse_args(); print(json.dumps(experiment(a.out, a.n), indent=2))
