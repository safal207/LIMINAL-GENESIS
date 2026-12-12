"""Bounded, offline digital cell. All resources are abstract integer units."""
from dataclasses import dataclass
from typing import Protocol

CONTEXTS = ('light', 'dark')
CAPACITY = 20
MAINTENANCE = 3

class Policy(Protocol):
    def choose(self, context: str) -> int: ...
    def observe(self, context: str, action: int, reward: int) -> None: ...

@dataclass(frozen=True)
class State:
    energy: int = 12
    tick: int = 0

    def __post_init__(self):
        if type(self.energy) is not int or not 0 <= self.energy <= CAPACITY:
            raise ValueError('invalid energy')
        if type(self.tick) is not int or self.tick < 0:
            raise ValueError('invalid tick')

    @property
    def alive(self):
        return self.energy > 0

@dataclass(frozen=True)
class Transition:
    before: State
    after: State
    action: int | None
    offered: int
    absorbed: int
    spent: int

    @property
    def balanced(self):
        return self.after.energy == self.before.energy + self.absorbed - self.spent

def step(state: State, policy: Policy, context: str, yields: tuple[int, int], *, learning: bool = True) -> Transition:
    if context not in CONTEXTS or len(yields) != 2 or any(type(x) is not int or not 0 <= x <= 10 for x in yields):
        raise ValueError('invalid environment')
    if type(learning) is not bool:
        raise ValueError('invalid learning flag')
    if not state.alive:
        return Transition(state, state, None, 0, 0, 0)
    action = policy.choose(context)
    if type(action) is not int or action not in (0, 1):
        raise ValueError('invalid action')
    offered = yields[action]
    absorbed = min(offered, CAPACITY - state.energy + MAINTENANCE)
    spent = min(MAINTENANCE, state.energy + absorbed)
    after = State(state.energy + absorbed - spent, state.tick + 1)
    if learning:
        policy.observe(context, action, offered)
    return Transition(state, after, action, offered, absorbed, spent)
