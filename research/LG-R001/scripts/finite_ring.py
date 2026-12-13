"""Finite-state cross-check of LIMINAL GENESIS MEMORY / RETENTION on a 16-site ring.
Uses all states and the model's ideal random transition probabilities, not seed sampling.
Run with Python 3, numpy, scipy. No downloads or external data.
"""

import csv
from pathlib import Path
import numpy as np
from scipy import sparse
from itertools import combinations
from math import comb

N, K = 16, 8
# (bond loss %, noise %, frozen slow control %) from the published calibration
SETTINGS = [
    (0, 0, 6),
    (0, 10, 26),
    (0, 30, 52),
    (25, 0, 46),
    (25, 10, 56),
    (25, 30, 68),
]
LAGS = (0, 32, 128, 512, 1024, 2048, 4096)
states = np.array([sum(1 << j for j in c) for c in combinations(range(N), K)])
n = len(states)
assert n == comb(N, K) == 12870
idx = np.full(1 << N, -1)
idx[states] = np.arange(n)
bits = (states[:, None] >> np.arange(N)) & 1
bonds = (bits * np.roll(bits, -1, axis=1)).sum(axis=1)
i, e = np.nonzero(bits != np.roll(bits, -1, axis=1))
j = idx[states[i] ^ (1 << e) ^ (1 << ((e + 1) % N))]
assert (j >= 0).all()


def transition(acceptance):
    w = np.broadcast_to(np.array(acceptance, dtype=float), i.shape) / N
    assert (w >= 0).all() and (w <= 1 / N).all()
    M = sparse.csr_matrix((w, (i, j)), shape=(n, n))
    M += sparse.diags(1 - np.bincount(i, weights=w, minlength=n))
    np.testing.assert_allclose(np.asarray(M.sum(axis=1)).ravel(), 1, atol=2e-14)
    return M


def drive(weights):
    # Fix the phase by rotation symmetry of the start, observations and neutral rules.
    preference = bits @ weights
    M = transition(np.where(preference[j] < preference[i], 0.1, 1.0)).T.tocsr()
    p = np.full(n, 1 / n)
    for _ in range(512):
        p = M @ p
    assert abs(p.sum() - 1) < 1e-11 and p.min() >= 0
    return p


def main():
    def mix_phases(dist):
        # The history type is unknown and equally likely. The phase is also unknown.
        # Average over all rotations before scoring any single-state classification.
        result = np.zeros(n)
        for k in range(N):
            rotated = ((states << k) & ((1 << N) - 1)) | (states >> (N - k))
            result += dist[idx[rotated]] / N
        assert abs(1 - result.sum()) < 1.0e-10
        return result

    a = mix_phases(drive(np.arange(N) < K))
    b = mix_phases(drive(np.arange(N) % 2 == 0))
    neutral = transition(1.0)
    one = 1 - neutral.diagonal()
    np.testing.assert_allclose(one, 1 - bonds / K)
    # Expected count of moves during the 16-step neutral probe.
    probe = np.zeros(n)
    for _ in range(16):
        probe = one + neutral @ probe

    def track(M, limit=512):
        fall = 1 - M.diagonal()
        MT = M.T.tocsr()
        x, y = a.copy(), b.copy()
        acc = 0.0
        out = {}
        for t in range(limit + 1):
            if t in LAGS:
                assert max(abs(1 - x.sum()), abs(1 - y.sum())) < 1e-10
                out[t] = np.array(
                    [
                        np.sum((x - y) * bonds),
                        np.sum((y - x) * probe),
                        acc,
                        0.5 + 0.25 * np.abs(x - y).sum(),
                        0.5 + 0.25 * np.abs(np.bincount(bonds, weights=x - y)).sum(),
                    ]
                )
            if t == limit:
                break
            acc += np.sum((x + y) * fall)
            x, y = MT @ x, MT @ y
        return out

    result = []

    def record(label, lo, noise, slow, series):
        for lag, (v, w, m, af, ab) in series.items():
            result.append(
                dict(
                    mode=label,
                    loss=lo,
                    noise=noise,
                    slow=slow,
                    lag=lag,
                    bonds_block_minus_alt=v,
                    probe_alt_minus_block=w,
                    combined_moves=m,
                    accuracy_full=af,
                    accuracy_bonds=ab,
                )
            )

    record("neutral", "", "", "", track(neutral, 4096))
    for lo, noise, slow in SETTINGS:
        limit = 4096 if (lo, noise) == (0, 10) else 512
        threshold = (noise + ((100 - noise) * lo) // 100) / 100
        local = track(transition(np.where(bonds[j] >= bonds[i], 1.0, threshold)), limit)
        control = track(transition(slow / 100), limit)
        record("local", lo, noise, slow, local)
        record("slow", lo, noise, slow, control)
        record(
            "local_minus_slow",
            lo,
            noise,
            slow,
            {t: local[t] - control[t] for t in local},
        )
    with Path("finite_ring.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=result[0].keys())
        writer.writeheader()
        writer.writerows(result)


if __name__ == "__main__":
    main()
