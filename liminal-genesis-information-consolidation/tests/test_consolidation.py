"""Invariant and decision tests. Small runs never use the evaluation blocks."""

import csv
from io import StringIO
from itertools import combinations
from math import isclose, sqrt
from random import Random
from statistics import mean, stdev

import pytest

import experiment as ex
import model as m

ALT = (1, 0) * 8
BLOCK = (1,) * 8 + (0,) * 8


def test_protocol_and_frozen_models():
    ex.verify_inputs()
    assert ex.BLOCKS == (6_000_000, 7_000_000)
    assert ex.SIZE == 4096
    assert m.LAGS == (0, 32, 128, 512, 2048)
    assert m.PRIMARY == 512
    assert m.RANKS == 720720
    assert isclose(ex.Z, 2.3939797998185104)


def test_all_stream_ranges_are_disjoint():
    starts = sorted(
        first + offset for first in ex.BLOCKS for offset in range(0, 600001, 100000)
    )
    assert min(b - a for a, b in zip(starts, starts[1:])) >= ex.SIZE


def test_wraparound_can_collect():
    s = (1,) + (0,) * 8 + (1,) * 7
    assert 15 in m.eligible(s)
    assert m.act(s, m.RANKS - 1) == 15
    assert m.payoff(15, s) == 1
    assert m.payoff(15, BLOCK) == 0


def test_empty_candidate_set_falls_back_to_uniform():
    assert m.eligible(ALT) == m.EDGES
    assert m.credit(m.eligible(ALT), BLOCK) * 16 == 7 * m.RANKS


def test_no_rewarding_target_kept():
    for s in (ALT, BLOCK):
        assert m.credit(m.eligible(s), ALT) == 0
        assert m.payoff(m.act(s, 42), ALT) == 0


def test_choosing_an_edge_does_not_depend_on_donor():
    receiver = list(BLOCK)
    before = receiver.copy()
    edge = m.act(receiver, 42)
    assert m.payoff(edge, BLOCK) != m.payoff(edge, ALT)
    assert m.act(receiver, 42) == edge
    assert receiver == before


def test_uniform_rank_bins_for_every_possible_size():
    for size in range(1, 17):
        options = tuple(range(size))
        width, rem = divmod(m.RANKS, size)
        assert rem == 0
        for i in options:
            assert m.select(options, i * width) == i
            assert m.select(options, (i + 1) * width - 1) == i


@pytest.mark.parametrize("rank", [-1, m.RANKS])
def test_bad_ranks(rank):
    with pytest.raises(ValueError):
        m.act(BLOCK, rank)


@pytest.mark.parametrize("state", [(), (0,) * 16, (2, -1) * 8])
def test_invalid_receivers(state):
    with pytest.raises(ValueError):
        m.act(state, 0)


def test_uniform_target_chance_by_enumeration():
    successes = count = 0
    for occupied in combinations(range(16), 8):
        count += 1
        successes += int(15 in occupied and 0 in occupied)
    assert count == 12870
    assert successes * 30 == 7 * count


def test_different_occupancy_patterns_can_have_same_overlap_but_different_payoff():
    s1 = tuple(map(int, "1111000010101010"))
    s2 = tuple(map(int, "1010101011110000"))
    assert m.heritage.overlap(s1, BLOCK) == m.heritage.overlap(s2, BLOCK)
    assert m.credit(m.eligible(s1), BLOCK) != m.credit(m.eligible(s2), BLOCK)


@pytest.mark.parametrize("seed", [31, 56, 812])
def test_drive_agrees_with_heritage(seed):
    donor, driven = m.prepare(seed)
    for arm, state in zip(m.INPUTS, driven):
        ref = m.heritage.run(seed, arm, 90)[0]
        assert m.heritage.overlap(donor, state) == ref["match"]


def test_exact_movement_schedule_including_rejections():
    events = m.heritage.events(334, 300)
    rng = Random(991)
    ranks = (rng.randrange(m.RANKS) for _ in events)
    initial = (BLOCK, ALT)
    snapshots = list(m.wait(initial, iter(events), ranks, tuple(range(301))))
    assert snapshots[0].states == initial + initial
    for prev, cur in zip(snapshots, snapshots[1:]):
        assert cur.moves[:2] == cur.moves[2:]
        for j in range(4):
            changed = [i for i in m.EDGES if prev.states[j][i] != cur.states[j][i]]
            assert len(changed) == 2 * (cur.moves[j] - prev.moves[j])
            if changed:
                assert (changed[1] - changed[0]) % 16 in (1, 15)
            assert sum(cur.states[j]) == 8
    assert snapshots[-1].moves[0] > 0
    assert snapshots[-1].moves[0] < 300


def test_local_acceptance_boundary_and_no_feedback():
    snapshots = list(
        m.wait((BLOCK, BLOCK), iter([(7, 10), (7, 9)]), iter([0, 0]), (0, 1, 2))
    )
    assert snapshots[1].moves == (0, 0, 0, 0)
    assert snapshots[2].moves == (1, 1, 1, 1)
    assert snapshots[0].states == (BLOCK,) * 4


def test_equal_histories_follow_equal_paths():
    events = iter(m.heritage.events(89, 128))
    ranks = iter(range(128))
    for snap in m.wait((BLOCK, BLOCK), events, ranks, (0, 32, 128)):
        assert snap.states[0] == snap.states[1]
        assert snap.states[2] == snap.states[3]


def test_matched_move_is_uniform_over_unequal_edges():
    for start in (BLOCK, ALT, (1, 1, 0, 0) * 4):
        options = [i for i in m.EDGES if start[i] != start[(i + 1) % 16]]
        for k, edge in enumerate(options):
            s = list(start)
            assert m.matched_move(s, k * m.RANKS // len(options)) == 1
            changed = {i for i in m.EDGES if s[i] != start[i]}
            assert changed == {edge, (edge + 1) % 16}


def test_repeatability_and_readout_invariance():
    run = list(m.trajectory(45))
    assert run == list(m.trajectory(45))
    assert run != list(m.trajectory(46))
    _, driven = m.prepare(45)
    rng = Random(500045)
    sparse = list(
        m.wait(
            driven,
            iter(m.heritage.events(400045, 2048)),
            (rng.randrange(m.RANKS) for _ in range(2048)),
            (0, 2048),
        )
    )
    assert run[-1][1] == sparse[-1]


def test_contrast_uses_paired_sample_standard_deviation():
    values = [m.RANKS // 4, 0, -m.RANKS // 4, m.RANKS]
    c = ex.paired_contrast(values)
    d = [v / m.RANKS for v in values]
    se = stdev(d) / sqrt(len(values))
    assert c["delta"] == mean(d)
    assert abs(c["standard_error"] - se) < 1e-12
    assert abs(c["lower"] - (mean(d) - ex.Z * se)) < 1e-12
    assert not c["pass"]


def test_threshold_and_uncertainty_are_both_required():
    assert not ex.paired_contrast([0] * 100)["pass"]
    assert not ex.paired_contrast([m.RANKS // 100] * 100)["pass"]
    assert ex.paired_contrast([m.RANKS // 100 + 1] * 100)["pass"]
    assert not ex.paired_contrast([m.RANKS, 0])["pass"]
    with pytest.raises(ValueError):
        ex.paired_contrast([0])


def test_failure_of_any_single_primary_contrast_blocks_success():
    blocks = [
        dict(
            first_seed=first,
            n=ex.SIZE,
            primary={name: {"pass": True} for name in ex.CONTROLS},
        )
        for first in ex.BLOCKS
    ]
    assert ex.decision(blocks)
    for block in blocks:
        for comparison in block["primary"].values():
            comparison["pass"] = False
            assert not ex.decision(blocks)
            comparison["pass"] = True
    with pytest.raises(ValueError):
        ex.decision(blocks[:1])
    blocks[1]["n"] -= 1
    with pytest.raises(ValueError):
        ex.decision(blocks)


def test_all_arms_and_lags_written_on_small_block():
    f = StringIO()
    block = ex.run_block(34, 3, csv.writer(f))
    rows = list(csv.DictReader(StringIO(f.getvalue()), fieldnames=ex.COLUMNS))
    assert len(rows) == 3 * 4 * 5
    assert set(r["arm"] for r in rows) == set(m.ARMS)
    assert set(block["primary"]) == set(ex.CONTROLS)
    assert [r["lag"] for r in block["readouts"]] == list(m.LAGS)
    for r in rows:
        i = int(r["edge"])
        assert int(r["reward"]) == int(
            r["target"][i] == r["target"][(i + 1) % 16] == "1"
        )
