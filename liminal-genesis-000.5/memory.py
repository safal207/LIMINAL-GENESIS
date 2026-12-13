"""Exact finite digital ring model, not biological memory."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json

N = 8
STATES = tuple(s for s in range(1 << N) if s.bit_count() == 4)
EDGES = tuple((i, (i+1) % N) for i in range(N))
LAGS = (0, 8, 32, 128)
DRIVE = 64

def swap(s, i, j):
    return s ^ ((1 << i) | (1 << j)) if ((s >> i) ^ (s >> j)) & 1 else s

def bonds(s):
    return sum(bool(s & (1 << i)) and bool(s & (1 << j)) for i,j in EDGES)

def bias(history, phase):
    return sum(1 << ((i+phase) % N) for i in (range(4) if history == 0 else range(0,N,2)))

def kernel(mode, target=0):
    result = {}
    for s in STATES:
        row = Counter()
        if mode == 'drive':
            denom = 32
            for i,j in EDGES:
                t = swap(s,i,j)
                w = 1 if (t & target).bit_count() < (s & target).bit_count() else 4
                row[t] += w
                row[s] += 4-w
        elif mode == 'local':
            denom = 128
            for i,j in EDGES:
                row[swap(s,i,j)] += 16
        elif mode == 'matched':
            denom = 128
            d = sum(swap(s,i,j) != s for i,j in EDGES)
            for i,j in combinations(range(N),2):
                t = swap(s,i,j)
                if t != s:
                    row[t] += d
            row[s] += denom-16*d
        else:
            raise ValueError(mode)
        result[s] = tuple((t,w) for t,w in sorted(row.items()) if w)
    return result, denom

def advance(dist, k):
    out = Counter()
    for s,p in dist.items():
        for t,w in k[s]:
            out[t] += p*w
    return out

def driven(history, steps=DRIVE):
    total = Counter()
    for phase in range(N):
        k,_ = kernel('drive', bias(history,phase))
        dist = Counter({s:1 for s in STATES})
        for _ in range(steps):
            dist = advance(dist,k)
        total.update(dist)
    return total

def accuracy(a,b):
    # Fixed receiver: choose block if at least two adjacent occupied pairs.
    return (Fraction(sum(w for s,w in a.items() if bonds(s)>=2),sum(a.values()))
            + Fraction(sum(w for s,w in b.items() if bonds(s)<2),sum(b.values())))/2

def bayes(a,b):
    sa,sb=sum(a.values()),sum(b.values())
    return sum(max(Fraction(a[s],sa),Fraction(b[s],sb)) for s in STATES)/2

def score(acc,q):
    return q*acc+(1-q)*(1-acc)

def experiment():
    a,b=driven(0),driven(1)
    out=[]
    # Full random permutation of four occupied sites is uniform over all 70 states.
    shuffled = Counter({s:1 for s in STATES})
    reset = Counter({15:1})
    for mode in ('local','matched'):
        k,_=kernel(mode)
        x,y=a.copy(),b.copy()
        for lag in range(max(LAGS)+1):
            if lag in LAGS:
                ac=accuracy(x,y)
                out.append(dict(mode=mode,lag=lag,accuracy=float(ac),bayes=float(bayes(x,y)),
                    shuffled=float(accuracy(shuffled,shuffled)),reset=float(accuracy(reset,reset)),
                    sham=float(accuracy(x,x)),count_only=0.5,
                    score_q75=float(score(ac,Fraction(3,4))),score_q50=float(score(ac,Fraction(1,2))),
                    score_q25=float(score(ac,Fraction(1,4)))))
            if lag<max(LAGS):
                x,y=advance(x,k),advance(y,k)
    return {'states':len(STATES),'drive':DRIVE,'lags':list(LAGS),'rows':out}

if __name__ == '__main__':
    print(json.dumps(experiment(),indent=2,sort_keys=True))
