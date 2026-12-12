"""Conserved occupancy on a ring; state is only the occupancy tuple.
The external schedule is an abstract bias, not measured physical energy.
"""
from random import Random

N, K, DRIVE, PROBE = 16, 8, 512, 16
LAGS = (0, 32, 128, 512)
ARMS = ('intact', 'scrambled', 'reset', 'sham')


def initial(seed):
    occupied = set(Random(seed).sample(range(N), K))
    return tuple(int(i in occupied) for i in range(N))


def field(kind, phase):
    if kind not in ('block', 'alternating'):
        raise ValueError('unknown history')
    return tuple(int((i-phase) % N < K) if kind == 'block'
                 else int((i-phase) % 2 == 0) for i in range(N))


def schedule(seed, length):
    rng = Random(seed)
    return tuple((rng.randrange(N), rng.randrange(10)) for _ in range(length))


def step(state, edge, draw, bias):
    """One nearest-neighbor exchange. No counter, history or learned weights."""
    j = (edge+1) % N
    if state[edge] == state[j]:
        return state, 0
    gain = (state[edge]-state[j]) * (bias[j]-bias[edge])
    if gain < 0 and draw >= 1:
        return state, 0
    out = list(state)
    out[edge], out[j] = out[j], out[edge]
    return tuple(out), 1


def evolve(state, events, bias):
    activity = 0
    for edge, draw in events:
        state, accepted = step(state, edge, draw, bias)
        activity += accepted
    return state, activity


def bonds(state):
    return sum(state[i]*state[(i+1) % N] for i in range(N))


def permute(state, order):
    return tuple(state[i] for i in order)


def pair(seed, lag, arm):
    if lag not in LAGS or arm not in ARMS:
        raise ValueError('unknown condition')
    start = initial(seed)
    phase = Random(seed+10_000).randrange(N)
    events = schedule(seed+20_000, DRIVE)
    neutral = (0,)*N
    a, _ = evolve(start, events, field('block', phase))
    b, _ = evolve(start, events, field('block' if arm == 'sham' else 'alternating', phase))
    wait = schedule(seed+30_000, lag)
    a, _ = evolve(a, wait, neutral)
    b, _ = evolve(b, wait, neutral)
    order = list(range(N)); Random(seed+40_000).shuffle(order)
    if arm == 'scrambled':
        a, b = permute(a, order), permute(b, order)
    elif arm == 'reset':
        a = b = permute((1,)*K + (0,)*(N-K), order)
    probe = schedule(seed+50_000, PROBE)
    end_a, moves_a = evolve(a, probe, neutral)
    end_b, moves_b = evolve(b, probe, neutral)
    if any(sum(s) != K for s in (start, a, b, end_a, end_b)):
        raise RuntimeError('occupancy not conserved')
    return dict(seed=seed, lag=lag, arm=arm, block_bonds=bonds(a), alt_bonds=bonds(b),
                block_moves=moves_a, alt_moves=moves_b, same_state=int(a == b),
                same_end=int(end_a == end_b), conserved=True)
