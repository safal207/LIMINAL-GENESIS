"""Bounded digital task: structure alone carries cue; resource ledger is separate."""
from random import Random

N, K, DRIVE, HORIZON = 16, 8, 512, 8
LAGS = (0, 32, 128, 512)
NOISES = (5, 25)
ARMS = ('local', 'slow', 'neutral', 'shuffled', 'reset', 'no_signal', 'frozen', 'random', 'bit')


def events(seed, n):
    r = Random(seed)
    return [(r.randrange(N), r.randrange(100)) for _ in range(n)]


def initial(seed):
    occupied = set(Random(seed).sample(range(N), K))
    return [int(i in occupied) for i in range(N)]


def drive(seed, cue, arm):
    s = initial(seed)
    bias = [int((i < K) == (cue == 0)) for i in range(N)]
    if arm == 'shuffled':
        Random(seed+10000).shuffle(bias)
    if arm in ('no_signal', 'random', 'bit'):
        bias = [0]*N
    for i, u in events(seed+20000, DRIVE):
        j = (i+1)%N
        gain = (s[i]-s[j])*(bias[j]-bias[i])
        if s[i]!=s[j] and (gain>=0 or u<10):
            s[i],s[j] = s[j],s[i]
    return initial(seed) if arm == 'reset' else s


def step(s,i,u,mode,noise,p):
    j=(i+1)%N
    if s[i]==s[j]: return 0
    change=(s[j]-s[i])*(s[(i-1)%N]-s[(j+1)%N])
    threshold=(100 if change>=0 else noise) if mode=='local' else p if mode=='slow' else 0 if mode=='frozen' else 100
    if u>=threshold: return 0
    s[i],s[j]=s[j],s[i]
    return 1


def readout(s,tie):
    # Fixed local sensor; no donor, history, target or resource input.
    count=sum(s[:4])
    return 0 if count>2 else 1 if count<2 else tie


def actions(seed,cue,arm,noise,p,lag):
    s=drive(seed,cue,arm)
    mode='local' if arm in ('local','shuffled','reset','no_signal') else arm
    stream=events(seed+30000,lag+HORIZON)
    moves=sum(step(s,i,u,mode,noise,p) for i,u in stream[:lag])
    rng=Random(seed+40000)
    choices=[]
    for i,u in stream[lag:]:
        tie=rng.randrange(2)
        choices.append(cue if arm=='bit' else tie if arm=='random' else readout(s,tie))
        step(s,i,u,mode,noise,p)
    assert sum(s)==K
    return choices,moves


def payoff(choices,target):
    energy=4; received=spent=overflow=active=correct=0
    for a in choices:
        if not energy: break
        reward=4 if a==target else 0
        received+=reward; correct+=a==target; active+=1
        cost=min(2,energy+reward); spent+=cost
        excess=max(0,energy+reward-cost-12); overflow+=excess
        energy+=reward-cost-excess
    assert 4+received==energy+spent+overflow
    return dict(correct=correct,active=active,energy=energy,survived=int(energy>0),received=received,spent=spent,overflow=overflow)
