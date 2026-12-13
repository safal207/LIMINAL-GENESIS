"""Finite ring model; the receiver state is only its occupancy array."""
from random import Random
N, K = 16, 8
ARMS = ('direct', 'direct_shuffled', 'field', 'field_shuffled', 'none')
MODES = ('local', 'slow', 'neutral')
STRENGTHS, NOISES = (50, 90), (5, 25)
LAGS = (0, 32, 128, 512)


def events(seed, n):
    rng = Random(seed)
    return [(rng.randrange(N), rng.randrange(100)) for _ in range(n)]


def occupancy(seed):
    occupied = set(Random(seed).sample(range(N), K))
    return [int(i in occupied) for i in range(N)]


def signal(donor, arm, order):
    if arm not in ARMS:
        raise ValueError('unknown arm')
    if arm == 'none':
        return [2]*N
    if arm.startswith('direct'):
        values = [4*x for x in donor]
    else:
        values = [donor[(i-1)%N]+2*donor[i]+donor[(i+1)%N] for i in range(N)]
    return [values[i] for i in order] if arm.endswith('shuffled') else values


def drive(seed, arm, strength):
    donor, state = occupancy(seed), occupancy(seed+100000)
    order = list(range(N)); Random(seed+200000).shuffle(order)
    bias = signal(donor, arm, order)
    for i,u in events(seed+300000,512):
        j = (i+1)%N
        gain = (state[i]-state[j])*(bias[j]-bias[i])
        if state[i]!=state[j] and u < 100-strength*max(0,-gain)//4:
            state[i],state[j] = state[j],state[i]
    return donor,state


def step(s,i,u,mode,noise,slow):
    j=(i+1)%N
    if s[i]==s[j]: return 0
    change=(s[j]-s[i])*(s[(i-1)%N]-s[(j+1)%N])
    threshold = (100 if change>=0 else noise) if mode=='local' else slow if mode=='slow' else 100
    if u>=threshold: return 0
    s[i],s[j]=s[j],s[i]
    return 1


def trajectory(donor,start,stream,mode,noise,slow):
    if mode not in MODES or not 0<=noise<=100 or not 0<=slow<=100:
        raise ValueError('invalid post-drive rule')
    s=start[:]; moves=0; rows=[]
    for t in range(len(stream)+1):
        if t in LAGS:
            assert sum(s)==sum(donor)==K
            rows.append(dict(lag=t,match=sum(a==b for a,b in zip(s,donor)),moves=moves))
        if t<len(stream):
            i,u=stream[t]; moves+=step(s,i,u,mode,noise,slow)
    return rows
