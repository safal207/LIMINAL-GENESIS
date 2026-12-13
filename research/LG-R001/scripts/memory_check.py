"""Extra check of the primary MEMORY lag 32 in two untouched blocks."""

import csv
import sys
from pathlib import Path
from statistics import mean, stdev

ROOT = Path.cwd()
sys.path.insert(
    0, str(Path(sys.argv[1]).resolve() / "liminal-genesis-information-memory")
)
from model import pair

summary = []
with (ROOT / "memory_runs.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["seed", "bond_diff", "probe_diff"])
    for start in [1100000, 2100000]:
        v = []
        for seed in range(start, start + 1000):
            r = pair(seed, 32, "intact")
            v.append(r["alt_moves"] - r["block_moves"])
            w.writerow([seed, r["block_bonds"] - r["alt_bonds"], v[-1]])
        d = mean(v)
        h = 1.96 * stdev(v) / len(v) ** 0.5
        summary.append([start, len(v), 32, d, d - h, d + h])
with (ROOT / "memory_summary.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["first_seed", "n", "lag", "probe_delta", "lo", "hi"])
    w.writerows(summary)
