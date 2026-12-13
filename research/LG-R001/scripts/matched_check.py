"""Extra controls using the same model assumptions as finite_ring.py.
For each waiting time independently match total expected successful moves.
Optional: test the frozen optimal rule on new simulations via --repo /path/to/checkout.
"""

import argparse
import csv
import sys
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.stats import binom
from finite_ring import N, K, n, states, idx, i, j, bonds, drive, transition, SETTINGS

ROOT = Path.cwd()


def rotational_average(x):
    means = np.zeros(n)
    for k in range(N):
        means += x[idx[((states << k) | (states >> (N - k))) % (1 << N)]] / N
    return means


def acc(x):
    return 0.5 + 0.25 * np.abs(x[0] - x[1]).sum()


def table(filename, rows):
    with (ROOT / filename).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def validate(repo, decisions):
    # Simulate the published update rules, different starts from the repository.
    sys.path.insert(0, str(repo.resolve() / "liminal-genesis-information-retention"))
    from model import histories, events, trajectory, probe, bonds as count_bonds

    def score(s, rule, sign):
        ix = idx[sum(int(bit) << k for k, bit in enumerate(s))]
        assert ix >= 0
        return float(0.5 + 0.5 * sign * rule[ix])

    rows = []
    for start in [1000000, 2000000]:
        for seed in range(start, start + 1000):
            hist = histories(seed)
            draws = events(seed + 20000, 512)
            row = dict(seed=seed)
            for mode in ("local", "slow", "neutral"):
                (a, ma), (b, mb) = [
                    trajectory(s, draws, mode, 0, 10, 26)[512] for s in hist
                ]
                row[mode + "_accuracy"] = (
                    score(a, decisions[mode], 1) + score(b, decisions[mode], -1)
                ) / 2
                row[mode + "_bond"] = count_bonds(a) - count_bonds(b)
                row[mode + "_probe"] = probe(b, seed) - probe(a, seed)
                row[mode + "_moves"] = ma + mb
            rows.append(row)
    table("fresh_runs.csv", rows)
    summary = []
    for block in (rows[:1000], rows[1000:]):
        for key in ("accuracy", "bond", "probe", "moves"):
            vals = {m: np.array([r[m + "_" + key] for r in block]) for m in decisions}
            vals["local_minus_slow"] = vals["local"] - vals["slow"]
            for m, v in vals.items():
                lo = 1.96 * v.std(ddof=1) / np.sqrt(len(block))
                summary.append(
                    dict(
                        first_seed=block[0]["seed"],
                        n=len(block),
                        mode=m,
                        metric=key,
                        mean=v.mean(),
                        lo=v.mean() - lo,
                        hi=v.mean() + lo,
                    )
                )
    table("fresh_summary.csv", summary)


def main(repo):
    start = np.array(
        [
            rotational_average(drive(v))
            for v in (np.arange(N) < K, np.arange(N) % 2 == 0)
        ]
    )
    neutral = transition(1.0)
    # For constant acceptance p, the number of enabled neutral steps is Binomial(t,p).
    history = np.empty((513, 2, n))
    history[0] = start
    moves = np.zeros(513)
    one = 1 - neutral.diagonal()
    for t in range(1, 513):
        history[t] = (neutral.T @ history[t - 1].T).T
        moves[t] = moves[t - 1] + (history[t - 1] * one).sum()

    def mixture(t, p):
        w = binom.pmf(np.arange(t + 1), t, p)
        return w @ moves[: t + 1], np.tensordot(w, history[: t + 1], axes=1)

    def rule(x):
        d = x[0] - x[1]
        return np.where(abs(d) < 1e-16, 0, np.sign(d))

    rows = []
    decisions = {"neutral": rule(history[512])}
    for lo, noise, slow in SETTINGS:
        threshold = (noise + ((100 - noise) * lo) // 100) / 100
        local = transition(np.where(bonds[j] >= bonds[i], 1.0, threshold))
        one_local = 1 - local.diagonal()
        x = start.copy()
        target = 0.0
        for t in range(1, 513):
            target += (x * one_local).sum()
            x = (local.T @ x.T).T
            if t not in (32, 128, 512):
                continue
            assert moves[t] >= target
            p = brentq(
                lambda p: binom.pmf(np.arange(t + 1), t, p) @ moves[: t + 1] - target,
                0.0,
                1.0,
            )
            expected, y = mixture(t, p)
            ref, z = mixture(t, slow / 100)
            assert abs(expected - target) < 1e-8
            np.testing.assert_allclose(y.sum(axis=1), 1.0, rtol=1.0e-10)
            rows.append(
                dict(
                    loss=lo,
                    noise=noise,
                    lag=t,
                    initial_slow=slow / 100,
                    matched_slow=p,
                    moves_local=target,
                    moves_initial_slow=ref,
                    moves_matched_slow=expected,
                    local_accuracy=acc(x),
                    initial_slow_accuracy=acc(z),
                    matched_slow_accuracy=acc(y),
                    difference_pp=100 * (acc(x) - acc(y)),
                )
            )
            if (lo, noise, t) == (0, 10, 512):
                decisions.update(local=rule(x), slow=rule(z))
    table("matched.csv", rows)
    if repo is not None:
        validate(repo, decisions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path)
    main(parser.parse_args().repo)
