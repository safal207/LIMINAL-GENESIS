"""Finite non-biological ring; local swaps, no assignment from donor to receiver."""
from random import Random

N, K = 16, 8
ARMS = ('direct', 'direct_shuffled', 'field', 'field_shuffled', 'none')
STRENGTHS = (0, 50, 90)
LAGS = (0, 32, 128, 512)
DRIVE = 512


def occupancy(seed):
    sites = set(Random(seed).sample(range(N), K))
    return tuple(int(i in sites) for i in range(N))


def events(seed, count):
    rng = Random(seed)
    return [(rng.randrange(N), rng.randrange(100)) for _ in range(count)]


def signal(donor, arm, order):
    if arm not in ARMS:
        raise ValueError('unknown arm')
    if arm == 'none':
        return (2,)*N
    if arm.startswith('direct'):
        values = tuple(4*x for x in donor)
    else:
        values = tuple(donor[(i-1)%N]+2*donor[i]+donor[(i+1)%N] for i in range(N))
    return tuple(values[i] for i in order) if arm.endswith('shuffled') else values


def step(state, i, u, bias, strength):
    j = (i+1)%N
    if state[i] == state[j]:
        return 0
    gain = (state[i]-state[j])*(bias[j]-bias[i])
    threshold = 100 - strength*max(0,-gain)//4
    if u >= threshold:
        return 0
    state[i], state[j] = state[j], state[i]
    return 1


def overlap(a,b):
    return sum(x==y for x,y in zip(a,b))


def run(seed, arm, strength):
    if strength not in STRENGTHS:
        raise ValueError('unknown strength')
    donor = occupancy(seed)
    receiver = list(occupancy(seed+100000))
    order = list(range(N)); Random(seed+200000).shuffle(order)
    bias = signal(donor,arm,order)
    initial = overlap(donor,receiver)
    moves = sum(step(receiver,i,u,bias,strength) for i,u in events(seed+300000,DRIVE))
    neutral = (2,)*N
    rows = []
    stream = events(seed+400000,max(LAGS))
    for t in range(max(LAGS)+1):
        if t in LAGS:
            if sum(receiver)!=K:
                raise RuntimeError('matter balance failed')
            rows.append(dict(lag=t,match=overlap(donor,receiver),initial=initial,
                             drive_moves=moves,signal_sum=sum(bias),signal_sq=sum(x*x for x in bias)))
        if t < max(LAGS):
            i,u=stream[t]; step(receiver,i,u,neutral,0)
    return rows
