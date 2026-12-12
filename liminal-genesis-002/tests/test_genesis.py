import json
from pathlib import Path
import pytest
from genesis2.model import State, step, CAPACITY
from genesis2.policies import Genesis, Original, WindowUCB, DiscountedThompson, RandomPolicy
from genesis2.experiment import schedule, evaluate, run, SCENARIOS, POLICIES, Frame

@pytest.mark.parametrize('energy', [0, 1, 12, 20])
@pytest.mark.parametrize('reward', [0, 1, 3, 10])
def test_ledger_and_capacity(energy, reward):
    t = step(State(energy), Genesis(), 'light', (reward, reward))
    assert t.balanced and 0 <= t.after.energy <= CAPACITY
    assert 0 <= t.absorbed <= t.offered
    assert t.after.tick == int(energy > 0)

@pytest.mark.parametrize('value', [-1, 21, True, 1.5])
def test_invalid_state(value):
    with pytest.raises(ValueError):
        State(value)

@pytest.mark.parametrize('context,yields', [('unknown',(1,2)), ('light',(-1,2)), ('light',(1,)), ('dark',(1,11)), ('dark',(True,1))])
def test_invalid_environment(context,yields):
    with pytest.raises(ValueError):
        step(State(), Genesis(), context, yields)

def test_death_absorbing():
    p = Genesis()
    t = step(State(1), p, 'light', (0,0))
    assert not t.after.alive
    nxt = step(t.after,p,'light',(10,10))
    assert nxt.after == t.after and nxt.action is None
    assert p.visits['light'] == 1

def test_no_oracle_access():
    class Spy:
        def choose(self, context):
            assert context == 'light'
            return 1
        def observe(self, context, action, reward):
            assert (context,action,reward) == ('light',1,2)
    t = step(State(),Spy(),'light',(10,2))
    assert t.offered == 2

def test_learning_disabled():
    p = Genesis()
    for _ in range(10):
        step(State(),p,'light',(7,3))
    before = json.dumps(p.__dict__,sort_keys=True)
    step(State(),p,'light',(3,7),learning=False)
    assert json.dumps(p.__dict__,sort_keys=True) == before

def test_context_memory_isolation():
    p = Genesis()
    for _ in range(5):
        p.observe('light',0,8)
    assert p.count['dark'] == [0,0]
    assert p.value['dark'] == [0.,0.]

def test_change_detection():
    p = Genesis()
    for _ in range(5):
        p.observe('light',0,8)
    p.observe('light',0,1)
    p.observe('light',0,1)
    assert p.resets == 1
    assert p.choose('light') == 1
    assert p.resets == 1

def test_recovery_after_reversal():
    p = Genesis()
    state = State()
    actions = []
    for i in range(100):
        tr = step(state,p,'light',(7,3) if i<50 else (3,7))
        state = tr.after
        actions.append(tr.action)
    assert state.alive and p.resets >= 1
    assert actions[-20:].count(1) >= 16

@pytest.mark.parametrize('scenario', SCENARIOS)
def test_schedule_reproducibility(scenario):
    a = schedule(scenario,1000)
    assert a == schedule(scenario,1000)
    assert a != schedule(scenario,1001)
    assert len(a) == 400
    assert all(0 <= v <= 10 for f in a for v in f.yields)

@pytest.mark.parametrize('cls', POLICIES.values())
def test_all_policies_valid(cls):
    p = cls(123)
    for i in range(500):
        c = ('light','dark')[i%2]
        a = p.choose(c)
        assert type(a) is int and a in (0,1)
        p.observe(c,a,i%11)

def test_death_penalized_full_horizon():
    frames = [Frame('light',(0,7),(0,7)) for _ in range(10)]
    class Bad:
        def choose(self,c): return 0
        def observe(self,c,a,r): pass
    r = evaluate(Bad(),frames)
    assert not r['survived'] and r['active_steps'] == 4
    assert r['regret'] == 70 and r['optimal_rate'] == 0

def test_small_experiment_paired():
    rows, summary = run(3,123,100)
    assert len(rows) == 3*5*5
    assert summary['criteria']['all_ledgers_valid']
    assert len(summary['summary']) == 25
    assert all(len({r['seed'] for r in rows if r['scenario']==s and r['policy']==p})==3 for s in SCENARIOS for p in POLICIES)
    assert (rows,summary) == run(3,123,100)

def test_original_reference_equivalence():
    # Compare against the actual 001 source when bundled next to 002.
    import sys
    root = Path(__file__).resolve().parents[2]/'liminal-genesis-001'
    if not root.exists():
        pytest.skip('original source not installed alongside 002')
    sys.path.insert(0,str(root))
    try:
        from genesis.cell import Cell, State as OldState, Environment
        for scenario in SCENARIOS:
            state, old, p = State(), OldState(), Original()
            for f in schedule(scenario,1000):
                t = step(state,p,f.context,f.yields)
                o = Cell.step(old,Environment(f.context,*f.yields))
                assert t.action == (None if o.action is None else int(o.action.value=='B'))
                assert t.after.energy == o.after.energy
                state,old = t.after,o.after
    finally:
        sys.path.remove(str(root))
