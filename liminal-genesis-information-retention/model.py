"""Bounded ring model: occupancy is the entire dynamical state."""
from random import Random

N, K = 16, 8
LAGS = (0, 32, 128, 512)
SETTINGS = tuple((loss, noise) for loss in (0, 25) for noise in (0, 10, 30))
MODES = ('local', 'slow', 'neutral')


def events(seed, n):
    rng = Random(seed)
    return [(rng.randrange(N), rng.randrange(100)) for _ in range(n)]


def bonds(s):
    return sum(s[i]*s[(i+1)%N] for i in range(N))


def delta(s, i):
    j = (i+1)%N
    return (s[j]-s[i])*(s[(i-1)%N]-s[(j+1)%N])


def step(s, i, u, mode, loss=0, noise=0, slow=100):
    j = (i+1)%N
    if s[i] == s[j]:
        return 0
    if mode == 'local':
        threshold = 100 if delta(s,i) >= 0 else noise + (100-noise)*loss//100
    elif mode == 'slow':
        threshold = slow
    elif mode == 'neutral':
        threshold = 100
    else:
        raise ValueError('unknown mode')
    if u >= threshold:
        return 0
    s[i], s[j] = s[j], s[i]
    return 1


def histories(seed):
    rng = Random(seed)
    start = [0]*N
    for i in rng.sample(range(N), K):
        start[i] = 1
    phase = rng.randrange(N)
    outputs = []
    for kind in ('block','alternating'):
        bias = [int((i-phase)%N < K) if kind == 'block' else int((i-phase)%2 == 0) for i in range(N)]
        s = start[:]
        for i,u in events(seed+10000,512):
            j = (i+1)%N
            gain = (s[i]-s[j])*(bias[j]-bias[i])
            if s[i]!=s[j] and (gain>=0 or u<10):
                s[i],s[j] = s[j],s[i]
        outputs.append(s)
    return outputs


def trajectory(start, stream, mode, loss, noise, slow):
    s = start[:]
    moves = 0
    snapshots = {0:(s[:],moves)}
    for t,(i,u) in enumerate(stream,1):
        moves += step(s,i,u,mode,loss,noise,slow)
        if t in LAGS:
            snapshots[t] = (s[:],moves)
    return snapshots


def probe(s, seed):
    s = s[:]
    return sum(step(s,i,u,'neutral') for i,u in events(seed+30000,16))


def pair(seed, mode, loss, noise, slow):
    a,b = histories(seed)
    stream = events(seed+20000,max(LAGS))
    ta,tb = (trajectory(s,stream,mode,loss,noise,slow) for s in (a,b))
    rows = []
    for lag in LAGS:
        sa,ma = ta[lag]; sb,mb = tb[lag]
        assert sum(sa)==sum(sb)==K
        rows.append(dict(lag=lag,bond_diff=bonds(sa)-bonds(sb),
                         probe_diff=probe(sb,seed)-probe(sa,seed), moves=ma+mb,
                         same=int(sa==sb)))
    return rows
