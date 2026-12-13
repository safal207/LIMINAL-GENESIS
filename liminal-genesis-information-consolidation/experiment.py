"""Run the frozen LG-R002 evaluation. No fitting, early stopping or seed selection."""

import argparse
import csv
import hashlib
import json
from math import sqrt
from pathlib import Path
from statistics import NormalDist

from model import (
    ARMS,
    EDGES,
    LAGS,
    PRIMARY,
    RANKS,
    credit,
    eligible,
    payoff,
    trajectory,
)

BLOCKS = (6_000_000, 7_000_000)
SIZE = 4096
CONTROLS = ("shuffled", "matched", "uniform")
Z = NormalDist().inv_cdf(1 - 0.05 / 6)
PROTOCOL_HASH = "ce9ead3935dad0591d72a8cdd96c2ec6696c39e3b88bfec13e12dc82253abb56"
COLUMNS = (
    "block",
    "seed",
    "lag",
    "arm",
    "target",
    "receiver",
    "post_moves",
    "rank",
    "edge",
    "reward",
    "eligible_count",
    "credit_units",
    "uniform_units",
)


def verify_inputs():
    root = Path(__file__).resolve().parents[1]
    expected = {
        "research/LG-R002/PROTOCOL.md": PROTOCOL_HASH,
        "liminal-genesis-information-heritage/model.py": "957546caa3a654b8036b0a9f08769072a6fd70b33adfb2506e174fb3de0c453f",
        "liminal-genesis-information-retention/model.py": "c6e650095780cf8384436beee00e545e1f5b9b93cff05cbe1df7cec7ab04b210",
    }
    for path, digest in expected.items():
        data = (root / path).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != digest:
            raise RuntimeError(f"LG-R002 frozen input changed: {path}")


def paired_contrast(differences):
    """Integer sums avoid cancellation. Decisions precede display rounding."""
    n = len(differences)
    if n < 2:
        raise ValueError("A contrast requires at least two paired seeds")
    total = sum(differences)
    squares = sum(x * x for x in differences)
    mean = total / (n * RANKS)
    se = sqrt((n * squares - total * total) / (n - 1)) / (n * RANKS)
    lower = mean - Z * se
    return {
        "delta": round(mean, 12),
        "standard_error": round(se, 12),
        "lower": round(lower, 12),
        "pass": lower > 0 and total * 100 >= n * RANKS,
    }


def decision(blocks):
    if [block["first_seed"] for block in blocks] != list(BLOCKS):
        raise ValueError("Both prescribed blocks are required")
    if any(b["n"] != SIZE or set(b["primary"]) != set(CONTROLS) for b in blocks):
        raise ValueError("Incomplete primary evaluation")
    return all(b["primary"][arm]["pass"] for b in blocks for arm in CONTROLS)


def bits(state):
    return "".join(map(str, state))


def run_block(first, n, writer):
    totals = {lag: {a: [0, 0, 0] for a in ARMS} for lag in LAGS}
    uniform = 0
    diffs = {a: [] for a in CONTROLS}
    for seed in range(first, first + n):
        seen = []
        for target, snapshot, rank, choices in trajectory(seed):
            lag = snapshot.lag
            seen.append(lag)
            tokens = {"uniform": credit(EDGES, target)}
            if lag == 0:
                uniform += tokens["uniform"]
            for a, state, moves, edge in zip(
                ARMS, snapshot.states, snapshot.moves, choices, strict=True
            ):
                options = eligible(state)
                tokens[a] = credit(options, target)
                realized = payoff(edge, target)
                row = totals[lag][a]
                row[0] += tokens[a]
                row[1] += realized
                row[2] += moves
                writer.writerow(
                    (
                        first,
                        seed,
                        lag,
                        a,
                        bits(target),
                        bits(state),
                        moves,
                        rank,
                        edge,
                        realized,
                        len(options),
                        tokens[a],
                        tokens["uniform"],
                    )
                )
            if lag == PRIMARY:
                for control in CONTROLS:
                    diffs[control].append(tokens["local"] - tokens[control])
        if tuple(seen) != LAGS:
            raise RuntimeError(f"Incomplete readout schedule for seed {seed}")

    summaries = []
    for lag in LAGS:
        arms = {}
        for arm, (units, draws, moves) in totals[lag].items():
            arms[arm] = {
                "expected": round(units / (n * RANKS), 12),
                "realized": draws / n,
                "post_moves": moves / n,
            }
        a, b, c, d = (totals[lag][name][0] for name in ARMS)
        summaries.append(
            {
                "lag": lag,
                "arms": arms,
                "uniform": round(uniform / (n * RANKS), 12),
                "interaction": round((a - b - c + d) / (n * RANKS), 12),
            }
        )
    return {
        "first_seed": first,
        "n": n,
        "primary": {arm: paired_contrast(values) for arm, values in diffs.items()},
        "readouts": summaries,
    }


def experiment(out):
    verify_inputs()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "runs.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(COLUMNS)
        blocks = []
        for first in BLOCKS:
            print(f"Running {SIZE} paired seeds from {first}", flush=True)
            blocks.append(run_block(first, SIZE, writer))
    seeds = SIZE * len(BLOCKS)
    summary = {
        "study": "LG-R002",
        "protocol_sha256": PROTOCOL_HASH,
        "seeds": seeds,
        "trajectories": seeds * len(ARMS),
        "readouts": seeds * len(ARMS) * len(LAGS),
        "units_per_token": RANKS,
        "primary_lag": PRIMARY,
        "one_sided_z": round(Z, 12),
        "blocks": blocks,
        "all_six_pass": decision(blocks),
    }
    (out / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("reproduced"))
    result = experiment(parser.parse_args().out)
    print(f"All six pass: {result['all_six_pass']}")
