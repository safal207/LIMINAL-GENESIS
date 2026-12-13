"""Recompute LG-R001 from the three original models and verify all six tables."""

import argparse
import csv
import hashlib
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MODEL_HASHES = {
    "heritage": "957546caa3a654b8036b0a9f08769072a6fd70b33adfb2506e174fb3de0c453f",
    "memory": "dae91d6dd6a8208404fd96cd15cc28c8f8aca62ab74ca8fb18fac9302aa90c77",
    "retention": "c6e650095780cf8384436beee00e545e1f5b9b93cff05cbe1df7cec7ab04b210",
}
JOBS = (
    ("finite_ring.py",),
    ("matched_check.py", "--repo", REPO),
    ("memory_check.py", REPO),
    ("heritage_check.py", REPO),
    ("decay.py", REPO),
)
TABLES = (
    "finite_ring.csv",
    "matched.csv",
    "fresh_summary.csv",
    "memory_summary.csv",
    "heritage_summary.csv",
    "decay.csv",
)


def verify_inputs():
    for stage, expected in MODEL_HASHES.items():
        path = REPO / f"liminal-genesis-information-{stage}" / "model.py"
        data = path.read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != expected:
            raise SystemExit(
                f"{path} differs from b45f13e. Check out the original model for LG-R001."
            )


def matches(actual, expected):
    if actual == expected:
        return True
    try:
        return math.isclose(float(actual), float(expected), rel_tol=1e-9, abs_tol=1e-9)
    except ValueError:
        return False


def compare(actual, reference):
    with actual.open(newline="") as a, reference.open(newline="") as b:
        rows, expected = list(csv.reader(a)), list(csv.reader(b))
    if len(expected) < 2 or len(rows) != len(expected) or rows[0] != expected[0]:
        raise ValueError(f"{actual.name} has different columns or row count")
    for line, (got, want) in enumerate(zip(rows[1:], expected[1:]), start=2):
        if len(got) != len(want) or len(want) != len(expected[0]):
            raise ValueError(f"{actual.name} line {line} has the wrong width")
        for key, x, y in zip(expected[0], got, want):
            if not matches(x, y):
                raise ValueError(
                    f"{actual.name} line {line} {key} expected {y}, got {x}"
                )
    print(f"PASS  {actual.name} ({len(rows)-1} rows)")


def reproduce(out):
    # Separate interpreters prevent the three unrelated model.py imports colliding.
    env = dict(
        os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1"
    )
    env.pop("PYTHONOPTIMIZE", None)  # Keep the numerical checks enabled.
    for script, *args in JOBS:
        print(f"Running {script}", flush=True)
        subprocess.run(
            [sys.executable, HERE / "scripts" / script, *args],
            cwd=out,
            env=env,
            check=True,
        )
    for table in TABLES:
        compare(out / table, HERE / "reference" / table)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out", type=Path, help="Keep raw and summary CSVs in a new directory"
    )
    args = parser.parse_args()
    verify_inputs()
    if args.out:
        if args.out.exists():
            parser.error("--out must be a new directory")
        args.out.mkdir(parents=True)
        reproduce(args.out.resolve())
    else:
        with tempfile.TemporaryDirectory() as tmp:
            reproduce(Path(tmp))


if __name__ == "__main__":
    main()
