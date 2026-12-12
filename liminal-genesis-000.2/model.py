"""Bounded toy reaction network. No physical units, fitness function or organism."""
from dataclasses import dataclass
import math
import random

MODES = ('cycle', 'disabled', 'shuffled', 'local_field', 'shuffled_field')

@dataclass(frozen=True)
class Config:
    patches: int = 6
    steps: int = 180
    shock_at: int = 80
    feed: int = 4
    energy_feed: int = 4
    decay: float = .08
    background: float = .04
    catalytic_strength: float = .18
    field_strength: float = .12
    capacity: int = 12
    seed_count: int = 4
    def __post_init__(self):
        if not (1 <= self.patches <= 64 and 0 < self.shock_at < self.steps <= 2000):
            raise ValueError('invalid simulation bounds')
        if min(self.feed, self.energy_feed, self.capacity, self.seed_count) < 0:
            raise ValueError('negative resource')
        if not 0 <= self.decay <= 1 or not 0 <= self.background <= 1:
            raise ValueError('invalid probability')
        if not all(math.isfinite(v) and v >= 0 for v in (self.catalytic_strength,self.field_strength)):
            raise ValueError('invalid strength')

class World:
    def __init__(self, mode='cycle', seed=0, cfg=Config()):
        if mode not in MODES: raise ValueError('unknown mode')
        self.mode, self.cfg, self.seed = mode, cfg, seed
        self.counts = [[cfg.seed_count]*3 for _ in range(cfg.patches)]
        self.food = [0]*cfg.patches
        self.energy = [0]*cfg.patches
        self.waste = self.spent = self.feed_total = self.injected = self.t = 0
        self.initial = cfg.patches*3*cfg.seed_count
    def ledger(self):
        return (self.initial+self.feed_total == sum(map(sum,self.counts))+sum(self.food)+self.waste
                and self.injected == sum(self.energy)+self.spent
                and min(self.food+self.energy+[v for p in self.counts for v in p]) >= 0)
    def step(self):
        c=self.cfg
        if self.t >= c.steps: raise RuntimeError('horizon reached')
        # Independent streams per tick/patch: shared exogenous randomness across arms.
        rng=random.Random((self.seed+1)*10000019+self.t*7919)
        if self.t == c.shock_at:
            for p in self.counts:
                for j,n in enumerate(p):
                    removed=n*3//4; p[j]-=removed; self.waste+=removed
        old=[p[:] for p in self.counts]
        field=[sum(old[(i-1)%c.patches])+sum(old[(i+1)%c.patches]) for i in range(c.patches)]
        order=list(range(c.patches)); rng.shuffle(order)
        if self.mode=='shuffled_field': field=[field[i] for i in order]
        for i,p in enumerate(self.counts):
            prng=random.Random((self.seed+1)*10000019+self.t*7919+i*104729)
            self.feed_total+=c.feed; self.injected+=c.energy_feed
            self.food[i]+=c.feed; self.energy[i]+=c.energy_feed
            # fixed resource storage; overflow is explicitly accounted for
            overflow=max(0,self.food[i]-c.capacity); self.food[i]-=overflow; self.waste+=overflow
            overflow=max(0,self.energy[i]-c.capacity); self.energy[i]-=overflow; self.spent+=overflow
            # Draw fixed per-species random numbers independently of prior actions.
            for j in range(3):
                drng=random.Random(prng.getrandbits(64))
                losses=sum(drng.random()<c.decay for _ in range(p[j]))
                p[j]-=losses; self.waste+=losses
            permutation=[0,1,2]; prng.shuffle(permutation)
            attempts=[0,1,2]; prng.shuffle(attempts)
            for j in attempts:
                u=prng.random()
                catalyst=old[i][(j-1)%3]
                if self.mode=='shuffled': catalyst=old[i][permutation[j]]
                strength=0 if self.mode=='disabled' else c.catalytic_strength*catalyst
                if self.mode.endswith('_field'): strength+=c.field_strength*field[i]/6
                prob=1-(1-c.background)*math.exp(-strength)
                if u<prob and self.food[i]>0 and self.energy[i]>0:
                    p[j]+=1; self.food[i]-=1; self.energy[i]-=1; self.spent+=1
        self.t+=1
        if not self.ledger(): raise RuntimeError('ledger imbalance')
        return self.metrics()
    def metrics(self):
        # A complete patch has at least one of each reaction species.
        return {'total':sum(map(sum,self.counts)), 'complete':sum(all(p) for p in self.counts)}

def run(mode, seed, cfg=Config()):
    w=World(mode,seed,cfg); history=[w.step() for _ in range(cfg.steps)]
    pre=history[cfg.shock_at-1]['total']; post=history[cfg.shock_at]['total']
    tail=history[-20:]; final=sum(h['total'] for h in tail)/len(tail)
    recovery=next((i for i,h in enumerate(history[cfg.shock_at:]) if h['total']>=.9*pre),None) if pre else None
    return {'mode':mode,'seed':seed,'pre':pre,'post':post,'tail_total':final,
            'tail_complete':sum(h['complete'] for h in tail)/len(tail),
            'recovered':int(recovery is not None),'recovery_steps':recovery,'ledger':w.ledger()}
