"""LG-R002. Keep the receiver's choice separate from the returning target."""

from dataclasses import dataclass
from importlib.util import module_from_spec, spec_from_file_location
from math import lcm
from pathlib import Path
from random import Random


def _load(stage):
    """Reuse the frozen sibling modules without importing two modules named model."""
    path = (
        Path(__file__).resolve().parents[1]
        / f"liminal-genesis-information-{stage}"
        / "model.py"
    )
    spec = spec_from_file_location(f"genesis_{stage}", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


heritage = _load("heritage")
retention = _load("retention")
N, K = 16, 8
EDGES = tuple(range(N))
RANKS = lcm(*range(1, N + 1))
LAGS = (0, 32, 128, 512, 2048)
PRIMARY = 512
ARMS = ("local", "shuffled", "matched", "matched_shuffled")
INPUTS = ("direct", "direct_shuffled")


def _check_state(state):
    if len(state) != N or sum(state) != K or any(x not in (0, 1) for x in state):
        raise ValueError("Invalid 16-site state or particle count")


def occupied_edges(state):
    """An edge is named by its clockwise starting site."""
    return tuple(i for i in EDGES if state[i] and state[(i + 1) % N])


def eligible(state):
    _check_state(state)
    return occupied_edges(state) or EDGES


def select(options, rank):
    if not 0 <= rank < RANKS:
        raise ValueError("Tie rank outside the frozen range")
    return options[rank * len(options) // RANKS]


def act(state, rank):
    """The receiver never receives the target, seed, drive label or score."""
    return select(eligible(state), rank)


def payoff(edge, target):
    return target[edge] * target[(edge + 1) % N]


def credit(options, target):
    """Exact expected tokens, measured in units of 1/RANKS."""
    return sum(payoff(i, target) for i in options) * (RANKS // len(options))


def matched_move(state, rank):
    """One uniformly ranked unequal edge, with no bond test."""
    edges = [i for i in EDGES if state[i] != state[(i + 1) % N]]
    i = select(edges, rank)
    j = (i + 1) % N
    state[i], state[j] = state[j], state[i]
    return 1


def prepare(seed):
    donor = heritage.occupancy(seed)
    initial = heritage.occupancy(seed + 100000)
    order = list(EDGES)
    Random(seed + 200000).shuffle(order)
    proposals = heritage.events(seed + 300000, 512)
    driven = []
    for arm in INPUTS:
        state = list(initial)
        bias = heritage.signal(donor, arm, order)
        for i, u in proposals:
            heritage.step(state, i, u, bias, 90)
        _check_state(state)
        driven.append(tuple(state))
    return donor, tuple(driven)


@dataclass(frozen=True)
class Snapshot:
    lag: int
    states: tuple[tuple[int, ...], ...]
    moves: tuple[int, ...]


def wait(driven, events, ranks, lags=LAGS):
    """Run the four post-drive arms without the target or any reward signal."""
    if len(driven) != 2:
        raise ValueError("Expected direct and shuffled starting states")
    for state in driven:
        _check_state(state)
    if not lags or lags[0] != 0 or tuple(sorted(set(lags))) != tuple(lags):
        raise ValueError("Lags must increase from zero")
    states = [list(s) for s in (*driven, *driven)]
    moves = [0] * len(ARMS)
    yield Snapshot(0, tuple(map(tuple, states)), tuple(moves))
    for tick in range(1, lags[-1] + 1):
        edge, draw = next(events)
        rank = next(ranks)
        for a in (0, 1):
            if retention.step(states[a], edge, draw, "local", loss=0, noise=10):
                moves[a] += 1
                moves[a + 2] += matched_move(states[a + 2], rank)
                if moves[a] != moves[a + 2]:
                    raise RuntimeError("Movement schedule mismatch")
        if tick in lags:
            for state in states:
                _check_state(state)
            yield Snapshot(tick, tuple(map(tuple, states)), tuple(moves))


def trajectory(seed):
    donor, driven = prepare(seed)
    proposals = iter(heritage.events(seed + 400000, max(LAGS)))
    move_rng = Random(seed + 500000)
    action_rng = Random(seed + 600000)
    ranks = (move_rng.randrange(RANKS) for _ in range(max(LAGS)))
    for snapshot in wait(driven, proposals, ranks):
        rank = action_rng.randrange(RANKS)
        choices = tuple(act(state, rank) for state in snapshot.states)
        yield donor, snapshot, rank, choices
