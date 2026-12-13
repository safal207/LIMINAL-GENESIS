"""Fresh paired comparisons at strength 90. Reads only the published Python model."""

import csv
import sys
from pathlib import Path
from statistics import mean, stdev
from math import sqrt

ROOT = Path.cwd()
sys.path.insert(
    0, str(Path(sys.argv[1]).resolve() / "liminal-genesis-information-heritage")
)
from model import run, ARMS, LAGS


def write(name, data):
    with (ROOT / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=data[0].keys())
        w.writeheader()
        w.writerows(data)


all_rows = []
summary = []
for start in (4000000, 5000000):
    block = []
    for seed in range(start, start + 1000):
        obs = {arm: run(seed, arm, 90) for arm in ARMS}
        for idx, t in enumerate(LAGS):
            block.append(
                dict(seed=seed, lag=t, **{arm: obs[arm][idx]["match"] for arm in ARMS})
            )
    all_rows.extend(block)
    for t in LAGS:
        rows = [r for r in block if r["lag"] == t]
        for arm in ("direct", "field"):
            x = [r[arm] for r in rows]
            y = [r[arm + "_shuffled"] for r in rows]
            diffs = [a - b for a, b in zip(x, y)]
            d = mean(diffs)
            h = 1.96 * stdev(diffs) / sqrt(len(diffs))
            summary.append(
                dict(
                    first_seed=start,
                    n=len(rows),
                    lag=t,
                    arm=arm,
                    signal=mean(x),
                    shuffled=mean(y),
                    none=mean(r["none"] for r in rows),
                    paired_delta=d,
                    lo=d - h,
                    hi=d + h,
                )
            )
write("heritage_runs.csv", all_rows)
write("heritage_summary.csv", summary)
