"""Purely digital resource accounting and contextual adaptation."""
from dataclasses import dataclass, replace
from enum import Enum
import math


class Channel(str, Enum):
    A = 'A'
    B = 'B'


def integer(value: int, name: str, low: int, high: int) -> None:
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f'{name} must be an integer in [{low}, {high}]')


@dataclass(frozen=True)
class Environment:
    context: str
    a: int
    b: int

    def __post_init__(self):
        if self.context not in ('light', 'dark'):
            raise ValueError('unknown context')
        integer(self.a, 'a', 0, 10)
        integer(self.b, 'b', 0, 10)

    def yield_for(self, channel: Channel) -> int:
        return self.a if channel == Channel.A else self.b


@dataclass(frozen=True)
class Memory:
    count_a: int = 0
    count_b: int = 0
    value_a: float = 0.0
    value_b: float = 0.0

    def __post_init__(self):
        for count, value in ((self.count_a, self.value_a), (self.count_b, self.value_b)):
            if type(count) is not int or count < 0:
                raise ValueError('invalid observation count')
            if not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= 10:
                raise ValueError('invalid value estimate')
            if count == 0 and value != 0:
                raise ValueError('unobserved estimate must be zero')

    def choose(self, learning: bool) -> Channel:
        if learning:
            if self.count_a == 0:
                return Channel.A
            if self.count_b == 0:
                return Channel.B
            # Periodically sample the alternative, only while learning.
            if (self.count_a + self.count_b) % 6 == 0:
                return Channel.B if self.value_a >= self.value_b else Channel.A
        return Channel.A if self.value_a >= self.value_b else Channel.B

    def observe(self, action: Channel, reward: int) -> 'Memory':
        integer(reward, 'reward', 0, 10)
        if action == Channel.A:
            value = reward if self.count_a == 0 else (self.value_a + reward) / 2
            return replace(self, count_a=self.count_a + 1, value_a=value)
        if action == Channel.B:
            value = reward if self.count_b == 0 else (self.value_b + reward) / 2
            return replace(self, count_b=self.count_b + 1, value_b=value)
        raise ValueError('invalid channel')


@dataclass(frozen=True)
class State:
    energy: int = 12
    tick: int = 0
    light: Memory = Memory()
    dark: Memory = Memory()

    def __post_init__(self):
        integer(self.energy, 'energy', 0, 20)
        if type(self.tick) is not int or self.tick < 0:
            raise ValueError('invalid tick')
        if not isinstance(self.light, Memory) or not isinstance(self.dark, Memory):
            raise ValueError('invalid memory')

    @property
    def alive(self) -> bool:
        return self.energy > 0

    def memory(self, context: str) -> Memory:
        if context == 'light':
            return self.light
        if context == 'dark':
            return self.dark
        raise ValueError('unknown context')


@dataclass(frozen=True)
class Transition:
    before: State
    after: State
    context: str
    action: Channel | None
    offered: int
    absorbed: int
    spent: int
    learning: bool

    @property
    def balanced(self) -> bool:
        return self.after.energy == self.before.energy + self.absorbed - self.spent


class Cell:
    CAPACITY = 20
    MAINTENANCE = 3

    @staticmethod
    def step(state: State, environment: Environment, *, learning: bool = True) -> Transition:
        if type(learning) is not bool:
            raise ValueError('learning must be boolean')
        if not state.alive:
            return Transition(state, state, environment.context, None, 0, 0, 0, learning)
        memory = state.memory(environment.context)
        # Policy receives only context and internal memory, not both yields.
        action = memory.choose(learning)
        offered = environment.yield_for(action)
        # Capacity applies at the end of the tick; intake can cover maintenance.
        absorbed = min(offered, Cell.CAPACITY - state.energy + Cell.MAINTENANCE)
        spent = min(Cell.MAINTENANCE, state.energy + absorbed)
        updates = dict(energy=state.energy + absorbed - spent, tick=state.tick + 1)
        if learning:
            # Sensor measures offered resource on selected channel, even if intake is capped.
            updates[environment.context] = memory.observe(action, offered)
        after = replace(state, **updates)
        return Transition(state, after, environment.context, action, offered, absorbed, spent, learning)
