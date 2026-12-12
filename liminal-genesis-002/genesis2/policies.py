"""All policies see only context and the reward from their selected arm."""
from collections import deque
from math import log, sqrt
from random import Random
from .model import CONTEXTS

class Original:
    """GENESIS-001 EMA policy, same tie break and exploration rule."""
    def __init__(self, seed=0, frozen=False):
        self.frozen = frozen
        self.count = {c: [0, 0] for c in CONTEXTS}
        self.value = {c: [0., 0.] for c in CONTEXTS}

    def choose(self, c):
        n, v = self.count[c], self.value[c]
        if not self.frozen:
            if 0 in n:
                return n.index(0)
            if sum(n) % 6 == 0:
                return int(v[0] >= v[1])
        return int(v[1] > v[0])

    def observe(self, c, a, r):
        if not self.frozen:
            n, v = self.count[c], self.value[c]
            v[a] = (v[a] + r) / 2 if n[a] else r
            n[a] += 1

class RandomPolicy:
    def __init__(self, seed=0):
        self.rng = Random(seed)
    def choose(self, c):
        return self.rng.randrange(2)
    def observe(self, c, a, r):
        pass

class WindowUCB:
    """Contextual sliding-window UCB; window measured in context visits."""
    def __init__(self, seed=0, window=40):
        self.history = {c: deque(maxlen=window) for c in CONTEXTS}
    def choose(self, c):
        h = self.history[c]
        scores = []
        for a in range(2):
            v = [r for arm, r in h if arm == a]
            scores.append(sum(v)/len(v)/10 + sqrt(2*log(max(2, len(h)))/len(v)) if v else float('inf'))
        return int(scores[1] > scores[0])
    def observe(self, c, a, r):
        self.history[c].append((a, r))

class DiscountedThompson:
    """Discounted beta pseudo-posterior for bounded fractional rewards."""
    def __init__(self, seed=0, gamma=.96):
        self.rng = Random(seed)
        self.gamma = gamma
        self.evidence = {c: [[0.,0.], [0.,0.]] for c in CONTEXTS}
    def choose(self, c):
        v = [self.rng.betavariate(1+s, 1+f) for s,f in self.evidence[c]]
        return int(v[1] > v[0])
    def observe(self, c, a, r):
        for arm in self.evidence[c]:
            arm[0] *= self.gamma
            arm[1] *= self.gamma
        self.evidence[c][a][0] += r/10
        self.evidence[c][a][1] += 1-r/10

class Genesis:
    """Bounded per-context EMA, periodic probes, residual-triggered reset.

    A large prediction error on two consecutive observations of an arm
    invalidates both estimates for that context. No regime or clock input.
    """
    def __init__(self, seed=0):
        self.count = {c: [0,0] for c in CONTEXTS}
        self.value = {c: [0.,0.] for c in CONTEXTS}
        self.strikes = {c: [0,0] for c in CONTEXTS}
        self.visits = {c: 0 for c in CONTEXTS}
        self.resets = 0
    def choose(self, c):
        n, v = self.count[c], self.value[c]
        if 0 in n:
            return n.index(0)
        best = int(v[1] > v[0])
        return 1-best if self.visits[c] % 8 == 0 else best
    def observe(self, c, a, r):
        n, v, s = self.count[c], self.value[c], self.strikes[c]
        s[a] = s[a] + 1 if n[a] >= 3 and abs(r-v[a]) >= 3 else 0
        self.visits[c] += 1
        if s[a] >= 2:
            self.resets += 1
            self.count[c] = [0,0]
            self.value[c] = [0.,0.]
            self.strikes[c] = [0,0]
            n, v = self.count[c], self.value[c]
        v[a] = .75*v[a] + .25*r if n[a] else float(r)
        n[a] = min(3, n[a]+1)
