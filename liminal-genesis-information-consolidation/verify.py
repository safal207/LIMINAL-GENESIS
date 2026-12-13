"""Re-score saved rows without importing the simulator or the experiment code."""

import argparse
import csv
import json
from math import isclose, sqrt
from pathlib import Path
from random import Random
from statistics import NormalDist, mean, stdev

SCALE = 720720
SITES = tuple(range(16))
ARMS = ("local", "shuffled", "matched", "matched_shuffled")
CONTROL_NAMES = ("shuffled", "matched", "uniform")


def require(ok, context):
    if not ok:
        raise ValueError(f"LG-R002 verification failed at {context}")


def pairs(pattern):
    require(
        len(pattern) == 16 and pattern.count("1") == pattern.count("0") == 8,
        "state balance",
    )
    wrapped = pattern + pattern[0]
    return [i for i in SITES if wrapped[i : i + 2] == "11"]


def rescore(row, target, rank):
    """Use strings and integer interval widths to audit the recorded decision."""
    options = pairs(row["receiver"]) or SITES
    wins = set(pairs(target))
    selected = options[rank // (SCALE // len(options))]
    units = len(wins.intersection(options)) * SCALE // len(options)
    blind = len(wins) * SCALE // 16
    expected = {
        "target": target,
        "rank": str(rank),
        "eligible_count": str(len(options)),
        "edge": str(selected),
        "reward": str(int(selected in wins)),
        "credit_units": str(units),
        "uniform_units": str(blind),
    }
    for key, value in expected.items():
        require(row[key] == value, (row["seed"], row["lag"], row["arm"], key))
    return units / SCALE, blind / SCALE


def check_block(rows, first, block):
    require(block["first_seed"] == first and block["n"] == 4096, "seed block")
    deltas = {key: [] for key in CONTROL_NAMES}
    for seed in range(first, first + 4096):
        donor_sites = set(Random(seed).sample(range(16), 8))
        target = "".join(str(int(i in donor_sites)) for i in SITES)
        ties = Random(seed + 600000)
        previous = [0] * 4
        last_lag = 0
        for lag in (0, 32, 128, 512, 2048):
            rank = ties.randrange(SCALE)
            observed, moves, values = [], [], {}
            for j, arm in enumerate(ARMS):
                r = next(rows, None)
                require(r is not None, "truncated CSV")
                key = (int(r["block"]), int(r["seed"]), int(r["lag"]), r["arm"])
                require(key == (first, seed, lag, arm), key)
                observed.append(r["receiver"])
                moves.append(int(r["post_moves"]))
                require(0 <= moves[j] - previous[j] <= lag - last_lag, key)
                values[arm], values["uniform"] = rescore(r, target, rank)
            require(lag != 0 or observed[:2] == observed[2:], "different matched start")
            require(moves[:2] == moves[2:], "different matched move count")
            previous, last_lag = moves, lag
            if lag == 512:
                for name in deltas:
                    deltas[name].append(values["local"] - values[name])

    decisions = []
    for name, differences in deltas.items():
        center = mean(differences)
        error = stdev(differences) / sqrt(len(differences))
        lower = center - NormalDist().inv_cdf(1 - 0.05 / 6) * error
        verdict = lower > 0 and center >= 0.01
        ref = block["primary"][name]
        for k, v in (("delta", center), ("standard_error", error), ("lower", lower)):
            require(isclose(ref[k], v, abs_tol=1e-12, rel_tol=0), (first, name, k))
        require(ref["pass"] == verdict, (first, name, "decision"))
        decisions.append(verdict)
    return decisions


def verify(folder):
    summary = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
    require(summary["primary_lag"] == 512 and len(summary["blocks"]) == 2, "design")
    require(
        (summary["seeds"], summary["trajectories"], summary["readouts"])
        == (8192, 32768, 163840),
        "counts",
    )
    checks = []
    with (folder / "runs.csv").open(newline="", encoding="utf-8") as file:
        rows = csv.DictReader(file)
        for i, start in enumerate((6000000, 7000000)):
            checks.extend(check_block(rows, start, summary["blocks"][i]))
        require(next(rows, None) is None, "extra CSV rows")
    require(
        len(checks) == 6 and all(checks) == summary["all_six_pass"], "overall verdict"
    )
    print("Verified 163840 readouts and all six primary comparisons.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=Path("reproduced"))
    verify(parser.parse_args().folder)
