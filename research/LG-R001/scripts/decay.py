"""Average over all neutral futures, conditional on each post-drive state.
One ring edge is uniform. The neutral update always swaps the selected bits.
"""

from pathlib import Path
import numpy as np
from random import Random
import csv
import sys

root = Path.cwd()
sys.path.insert(
    0, str(Path(sys.argv[1]).resolve() / "liminal-genesis-information-heritage")
)
from model import N, K, ARMS, DRIVE, LAGS, occupancy, step, events, signal, overlap

eye = np.eye(N)
M = eye + (np.roll(eye, 1, axis=0) + np.roll(eye, -1, axis=0) - 2 * eye) / N
lam = 1 - (2 - 2 * np.cos(2 * np.pi / N)) / N
assert np.isclose(np.linalg.eigvalsh(M)[-2], lam)
assert N == 2 * K and N == 16
powers = {t: np.linalg.matrix_power(M, t) for t in LAGS}
states = {arm: [] for arm in ARMS}
donors = []
with (root / "heritage_runs.csv").open() as f:
    initial = [r for r in csv.DictReader(f) if r["lag"] == "0"]
assert len(initial) == 2000
for row in initial:
    seed = int(row["seed"])
    d = occupancy(seed)
    donors.append(d)
    start = occupancy(seed + 100000)
    order = list(range(N))
    Random(seed + 200000).shuffle(order)
    proposals = events(seed + 300000, DRIVE)
    for arm in ARMS:
        s = list(start)
        bias = signal(d, arm, order)
        for i, u in proposals:
            step(s, i, u, bias, 90)
        assert overlap(d, s) == int(row[arm])
        states[arm].append(s)
D = np.array(donors) - 0.5
with (root / "decay.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "lag",
            "arm",
            "expected_overlap",
            "expected_shuffled",
            "expected_difference",
            "abs_bound_one_arm_vs_chance",
        ]
    )
    for lag in LAGS:

        def score(arm):
            x = (np.array(states[arm]) - 0.5) @ powers[lag]
            by_seed = 8 + 2 * np.sum(x * D, axis=1)
            assert np.max(np.abs(by_seed - 8)) <= 8 * lam**lag + 1.0e-10
            return by_seed.mean()

        for arm in ["direct", "field"]:
            a, b = score(arm), score(arm + "_shuffled")
            w.writerow([lag, arm, a, b, a - b, 8 * lam**lag])
