"""Bounded toy world: fixed lattice, abstract energy tokens, no chemistry claim."""
from dataclasses import dataclass
import random
from collections import Counter

@dataclass(frozen=True)
class Rules:
    side: int = 8
    capacity: int = 6
    bond_energy: int = 2
    activation: int = 5
    pulse: int = 96
    pulse_every: int = 8
    decay: float = .025
    cooling: int = 1
    field_mode: str = 'off' # off, local, shuffled
    exposure: str = 'pulse' # pulse, uniform, none
    def __post_init__(self):
        if not (2 <= self.side <= 32 and 1 <= self.bond_energy <= self.activation <= self.capacity <= 100 and 0 <= self.pulse <= 10000 and self.pulse_every >= 1 and 0 <= self.decay <= 1 and 0 <= self.cooling <= self.capacity):
            raise ValueError('invalid rules')
        if self.field_mode not in ('off','local','shuffled') or self.exposure not in ('pulse','uniform','none'):
            raise ValueError('invalid mode')

class World:
    def __init__(self, rules=Rules(), seed=0):
        self.r = rules
        self.n = rules.side ** 2
        self.rng = random.Random(seed)
        self.noise = random.Random(seed + 1000003)
        self.shuffle = random.Random(seed + 2000003)
        self.matter = tuple(self.rng.randrange(2) for _ in range(self.n))
        self.edges = tuple((i,j) for i in range(self.n) for j in (i+1,i+rules.side) if j < self.n and (j!=i+1 or i//rules.side==j//rules.side))
        self.neighbors = [[] for _ in range(self.n)]
        for a,b in self.edges:
            self.neighbors[a].append(b); self.neighbors[b].append(a)
        self.energy = [0]*self.n
        self.field = [0.0]*self.n
        self.bonds = {} # edge -> birth tick
        self.t = self.injected = self.dissipated = self.formed = self.broken = 0
        self.initial_matter = Counter(self.matter)
    def _deposit(self,i,amount):
        accepted = min(amount,self.r.capacity-self.energy[i])
        self.energy[i]+=accepted
        self.dissipated+=amount-accepted
    def step(self, drive=True):
        r=self.r; self.t+=1
        # All arms consume identical random draws, independent of bond state.
        targets = [self.rng.randrange(self.n) for _ in range(r.pulse)]
        draws = [self.noise.random() for _ in self.edges]
        order=list(range(len(self.edges))); self.rng.shuffle(order)
        if drive and r.exposure!='none' and (r.exposure=='uniform' or (self.t-1)%r.pulse_every==0):
            # Equal injected budget over each complete pulse period.
            k = r.pulse if r.exposure=='pulse' else r.pulse//r.pulse_every + int((self.t-1)%r.pulse_every < r.pulse%r.pulse_every)
            self.injected+=k
            for i in targets[:k]: self._deposit(i,1)
        previous=self.field[:]
        if r.field_mode!='off':
            # Dimensionless, bounded proxy signal from stored bonds; no physical field energy.
            degree=Counter(v for e in self.bonds for v in e)
            self.field=[min(1.0,.4*previous[i]+.3*sum(previous[j] for j in self.neighbors[i])/len(self.neighbors[i])+.3*degree[i]/len(self.neighbors[i])) for i in range(self.n)]
            if r.field_mode=='shuffled': self.shuffle.shuffle(self.field)
        for ix in order:
            a,b=self.edges[ix]; e=(a,b)
            if e in self.bonds:
                if draws[ix]<r.decay:
                    del self.bonds[e]; self.broken+=1
                    # Stored energy returns to local sites, overflow dissipates.
                    self._deposit(a,r.bond_energy//2); self._deposit(b,r.bond_energy-r.bond_energy//2)
                continue
            # Only unlike types bind; local field can lower activation, not supply energy.
            threshold=max(r.bond_energy,r.activation-int(4*(self.field[a]+self.field[b])/2))
            if self.matter[a]!=self.matter[b] and self.energy[a]+self.energy[b]>=threshold:
                take=min(self.energy[a],r.bond_energy)
                self.energy[a]-=take; self.energy[b]-=r.bond_energy-take
                self.bonds[e]=self.t; self.formed+=1
        for i in range(self.n):
            loss=min(r.cooling,self.energy[i]); self.energy[i]-=loss; self.dissipated+=loss
        self.check()
    def check(self):
        assert self.injected==sum(self.energy)+self.r.bond_energy*len(self.bonds)+self.dissipated
        assert all(0<=x<=self.r.capacity for x in self.energy)
        assert Counter(self.matter)==self.initial_matter
        assert self.formed-self.broken==len(self.bonds)
        assert all(0<=x<=1 for x in self.field)
    def metrics(self):
        parent=list(range(self.n))
        def root(i):
            while parent[i]!=i: i=parent[i]
            return i
        for a,b in self.bonds: parent[root(a)]=root(b)
        sizes=Counter(root(i) for i in range(self.n))
        return {'tick':self.t,'bonds':len(self.bonds),'largest':max(sizes.values()),'aged_bonds':sum(self.t-birth>=16 for birth in self.bonds.values()),'injected':self.injected,'free':sum(self.energy),'bound':self.r.bond_energy*len(self.bonds),'dissipated':self.dissipated,'formed':self.formed,'broken':self.broken}
