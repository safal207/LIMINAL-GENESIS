"""Mutation checks for the standalone CSV scorer."""

import csv
from io import StringIO

import pytest

import experiment
import verify


def sample_row():
    f = StringIO()
    experiment.run_block(392, 2, csv.writer(f))
    return next(csv.DictReader(StringIO(f.getvalue()), fieldnames=experiment.COLUMNS))


def test_scoring_agrees_on_a_synthetic_row():
    row = sample_row()
    outcome, blind = verify.rescore(row, row["target"], int(row["rank"]))
    assert outcome == int(row["credit_units"]) / 720720
    assert blind == int(row["uniform_units"]) / 720720


@pytest.mark.parametrize(
    "key",
    [
        "reward",
        "credit_units",
        "eligible_count",
        "edge",
        "rank",
        "uniform_units",
        "target",
    ],
)
def test_mutations_fail(key):
    row = sample_row()
    target = row["target"]
    rank = int(row["rank"])
    row[key] = "altered"
    with pytest.raises(ValueError, match=key):
        verify.rescore(row, target, rank)


def test_verifier_rejects_unbalanced_state():
    with pytest.raises(ValueError, match="state balance"):
        verify.pairs("1" * 16)


def test_verifier_rejects_missing_rows():
    with pytest.raises(ValueError, match="truncated"):
        verify.check_block(iter(()), 6000000, dict(first_seed=6000000, n=4096))
