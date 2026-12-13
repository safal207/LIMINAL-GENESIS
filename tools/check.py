"""Reproduce HERITAGE or run each GENESIS test suite in its own interpreter."""

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
HERITAGE = ROOT / "liminal-genesis-information-heritage"


def verify(out, manifest):
    expected = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, name = line.split()
        if name in expected:
            raise ValueError(f"Duplicate reference for {name}")
        expected[name] = digest
    if set(expected) != {"reproduced/runs.csv", "reproduced/summary.json"}:
        raise ValueError("Expected the two HERITAGE reference hashes")
    for name, digest in expected.items():
        path = out / Path(name).name
        data = path.read_bytes()
        if path.suffix == ".json" and os.linesep == "\r\n":
            # The model writes JSON in text mode. Its reference uses LF.
            data = data.replace(b"\r\n", b"\n")
        actual = hashlib.sha256(data).hexdigest()
        if actual != digest:
            raise ValueError(f"{name} expected SHA-256 {digest}, got {actual}")
        print(f"PASS  {path.name}  {actual}")


def quickstart():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        subprocess.run(
            [sys.executable, "experiment.py", "--out", out], cwd=HERITAGE, check=True
        )
        verify(out, HERITAGE / "results" / "SHA256SUMS")
        summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
        print(
            f"HERITAGE  {summary['seeds']} seeds, {summary['trajectories']} trajectories, "
            f"{summary['observations']} observations"
        )


def run_tests():
    if importlib.util.find_spec("pytest") is None:
        raise SystemExit('Install pytest with python -m pip install "pytest>=8,<10"')
    stages = sorted(p for p in ROOT.glob("liminal-genesis-*") if p.is_dir())
    if not stages:
        raise SystemExit("No experiment directories found")
    failed = []
    env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
    for stage in stages:
        print(f"\n{stage.name}", flush=True)
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"], cwd=stage, env=env
        )
        if result.returncode:
            failed.append(stage.name)
    if failed:
        raise SystemExit("Failed suites: " + ", ".join(failed))
    print(f"\nPASS  {len(stages)} experiment suites")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tests", action="store_true", help="Run all experiment tests instead"
    )
    if parser.parse_args().tests:
        run_tests()
    else:
        quickstart()
