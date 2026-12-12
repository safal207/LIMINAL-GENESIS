"""Finite abstract species; no chemistry, agents, mutation or external access."""
from dataclasses import dataclass
from itertools import permutations
from math import exp
from random import Random

N = 4
GRAPHS = tuple(permutations(range(N)))
RING = (3, 0, 1, 2)
SELF = (0, 1, 2, 3)
CONTROLS = ('shuffled', 'pooled', 'uncatalyzed')

@dataclass(frozen=True)
class Config:
    steps: int = 160
    off: int = 60
    on: int = 90
    feed: int = 2
    capacity: int = 4
    decay: float = .15
    background: float = .03
    strength: float = .22

    def __post_init__(self):
        if not (0 < self.off < self.on <= self.steps - 20 <= 480):
            raise ValueError('invalid horizon')
        if any(type(x) is not int or not 0 <= x <= 20 for x in (self.feed, self.capacity)):
            raise ValueError('invalid resource')
        if not (0 <= self.decay <= 1 and 0 <= self.background <= 1 and 0 <= self.strength <= 10):
            raise ValueError('invalid rate')

class World:
    def __init__(self, rule, seed, cfg=Config()):
        if rule not in GRAPHS + CONTROLS:
            raise ValueError('unknown rule')
        self.rule, self.seed, self.cfg = rule, seed, cfg
        rng = Random(seed)
        self.count = [rng.randrange(4) for _ in range(N)]
        self.initial = sum(self.count)
        self.food = self.energy = self.waste = self.spent = 0
        self.fed = self.injected = self.t = 0
        self.births = self.deaths = 0

    def ledger(self):
        return (self.initial + self.fed == sum(self.count) + self.food + self.waste
                and self.injected == self.energy + self.spent
                and sum(self.count) == self.initial + self.births - self.deaths
                and min(self.count + [self.food, self.energy, self.waste, self.spent]) >= 0
                and max(self.food, self.energy) <= self.cfg.capacity)

    def step(self):
        c = self.cfg
        if self.t >= c.steps:
            raise RuntimeError('horizon reached')
        rng = Random(f'{self.seed}:{self.t}')
        death_seeds = [rng.getrandbits(64) for _ in range(N)]
        draws = [rng.random() for _ in range(N)]
        order = list(range(N)); rng.shuffle(order)
        shuffled = list(range(N)); rng.shuffle(shuffled)
        self.fed += c.feed
        self.food += c.feed
        incoming = c.feed if not c.off <= self.t < c.on else 0
        self.injected += incoming; self.energy += incoming
        overflow = max(0, self.food - c.capacity)
        self.food -= overflow; self.waste += overflow
        overflow = max(0, self.energy - c.capacity)
        self.energy -= overflow; self.spent += overflow
        for j in range(N):
            drng = Random(death_seeds[j])
            loss = sum(drng.random() < c.decay for _ in range(self.count[j]))
            self.count[j] -= loss; self.waste += loss; self.deaths += loss
        old = self.count[:]
        if self.rule == 'uncatalyzed':
            exposure = [0] * N
        elif self.rule == 'pooled':
            exposure = [sum(old) / N] * N
        else:
            graph = shuffled if self.rule == 'shuffled' else self.rule
            exposure = [old[graph[j]] for j in range(N)]
        for j in order:
            prob = 1 - (1 - c.background) * exp(-c.strength * exposure[j])
            if draws[j] < prob and self.food and self.energy:
                self.count[j] += 1; self.births += 1
                self.food -= 1; self.energy -= 1; self.spent += 1
        self.t += 1
        if not self.ledger():
            raise RuntimeError('ledger imbalance')
        return sum(self.count), sum(v > 0 for v in self.count)


def run(rule, seed, cfg=Config()):
    w = World(rule, seed, cfg)
    history = [w.step() for _ in range(cfg.steps)]
    pre = history[cfg.off - 1][0]
    target = max(4, .9 * pre)
    recovery = next((i + 1 for i, h in enumerate(history[cfg.on:]) if h[0] >= target), None)
    tail = history[-20:]
    return dict(pre=pre, outage_end=history[cfg.on - 1][0], tail=sum(h[0] for h in tail)/20,
                diversity=sum(h[1] for h in tail)/20, recovered=int(recovery is not None),
                recovery_steps=recovery, injected=w.injected, fed=w.fed, ledger=w.ledger())
