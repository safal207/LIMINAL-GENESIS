from dataclasses import asdict, replace
import json
import random
import pytest
from genesis import Cell, State, Environment, Memory, Channel
from genesis.experiment import LIGHT, DARK, run, restore, experiment


def test_initial_state():
    s = State()
    assert s.alive and s.energy == 12 and s.tick == 0
    assert s.light == s.dark == Memory()


@pytest.mark.parametrize('energy,offered,expected', [(12,5,14),(12,1,10),(20,10,20),(1,0,0),(1,5,3)])
def test_energy_accounting(energy, offered, expected):
    t = Cell.step(State(energy=energy), Environment('light', offered, 0))
    assert t.after.energy == expected
    assert t.balanced
    assert t.spent <= Cell.MAINTENANCE
    assert t.absorbed <= offered


def test_death_absorbing():
    dead = Cell.step(State(energy=1), Environment('light',0,0)).after
    assert not dead.alive
    t = Cell.step(dead, Environment('light',10,10))
    assert t.after == dead and t.action is None and t.balanced


def test_context_memory_isolation():
    t = Cell.step(State(), DARK)
    assert t.after.dark.count_a == 1 and t.after.light == Memory()
    assert t.before == State()


def test_explore_and_exploit():
    s, records = run(State(), [DARK] * 3, learning=True)
    assert [t.action for t in records] == [Channel.A, Channel.B, Channel.B]
    assert s.dark.value_b == 5 and s.dark.value_a == 1


def test_no_oracle():
    s = State()
    a = Cell.step(s, Environment('light',0,10), learning=False)
    b = Cell.step(s, Environment('light',10,0), learning=False)
    assert a.action == b.action == Channel.A


def test_frozen_policy_no_learning():
    trained, _ = run(State(), [LIGHT,DARK]*12, learning=True)
    t = Cell.step(trained, Environment('dark',10,0), learning=False)
    assert t.action == Channel.B and t.after.dark == trained.dark
    assert t.after.light == trained.light


def test_learning_can_recover_after_reversal():
    trained, _ = run(State(), [LIGHT,DARK]*12, learning=True)
    # Maintenance cost would kill a repeatedly incorrect cell at yield 1;
    # use a separate viable reversal scenario with a low yield of 3.
    reversed_dark = Environment('dark',6,3)
    recovered, _ = run(replace(trained, energy=20), [reversed_dark]*40, learning=True)
    assert recovered.alive
    assert recovered.dark.choose(False) == Channel.A


def test_json_round_trip_and_exact_trace():
    trained, _ = run(State(), [LIGHT,DARK]*12, learning=True)
    restored = restore(json.loads(json.dumps(asdict(trained))))
    assert restored == trained
    assert run(restored,[DARK,LIGHT]*8,learning=False) == run(trained,[DARK,LIGHT]*8,learning=False)


@pytest.mark.parametrize('args',[('invalid',1,2),('light',-1,2),('dark',1,11),('light',True,2),('light',1.5,2)])
def test_bad_environment(args):
    with pytest.raises(ValueError):
        Environment(*args)


@pytest.mark.parametrize('value',[-1,21,True,1.5])
def test_bad_energy(value):
    with pytest.raises(ValueError):
        State(energy=value)


@pytest.mark.parametrize('kwargs',[{'count_a':-1},{'value_a':float('nan')},{'count_b':0,'value_b':1},{'count_a':1,'value_a':11}])
def test_bad_memory(kwargs):
    with pytest.raises(ValueError):
        Memory(**kwargs)


def test_randomized_energy_invariants():
    rng = random.Random(42)
    for _ in range(50):
        s = State(energy=rng.randint(0,20))
        for _ in range(100):
            env = Environment(rng.choice(['light','dark']),rng.randint(0,10),rng.randint(0,10))
            t = Cell.step(s,env,learning=rng.choice([True,False]))
            assert t.balanced and 0 <= t.after.energy <= 20
            assert 0 <= t.absorbed <= t.offered and 0 <= t.spent <= 3
            if not t.learning:
                assert (s.light,s.dark) == (t.after.light,t.after.dark)
            if not s.alive:
                assert t.after == s and t.action is None
            s = t.after


def test_autonomy_acceptance():
    result = experiment()
    assert result['passed'] and all(result['criteria'].values())
    assert result['balanced']['learned']['accuracy'] == 1.0
    assert result['balanced']['baseline']['accuracy'] == .5
    assert not result['challenge']['baseline']['survived']
