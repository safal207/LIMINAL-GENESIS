import pytest
from model import World, Config, GRAPHS, CONTROLS, RING, SELF, run
from experiment import experiment

@pytest.mark.parametrize('rule', GRAPHS + CONTROLS)
def test_ledger_and_budget(rule):
    w=World(rule, 17)
    for _ in range(w.cfg.steps):
        w.step(); assert w.ledger()
    assert w.fed==320 and w.injected==260
    with pytest.raises(RuntimeError): w.step()

@pytest.mark.parametrize('rule', (RING,SELF,*CONTROLS))
def test_reproducibility(rule):
    assert run(rule,42)==run(rule,42)

@pytest.mark.parametrize('kw',[{'off':0},{'on':60},{'steps':10},{'feed':-1},{'decay':2},{'strength':float('nan')}])
def test_validation(kw):
    with pytest.raises(ValueError): Config(**kw)

def test_invalid_rule():
    with pytest.raises(ValueError): World((0,0,0,0),0)

def test_zero_rate_equivalence():
    worlds=[World(r,9,Config(strength=0)) for r in GRAPHS+CONTROLS]
    for _ in range(160):
        assert len({w.step() for w in worlds})==1
        assert len({tuple(w.count) for w in worlds})==1

def test_outage_and_restart():
    w=World(RING,4)
    for _ in range(60): w.step()
    before=w.injected
    for _ in range(30): w.step()
    assert w.injected==before
    w.step(); assert w.injected==before+2

def test_no_resources():
    w=World(RING,3,Config(feed=0))
    for _ in range(160): w.step()
    assert w.births==0 and w.injected==0

def test_no_background_no_seed():
    w=World(RING,0,Config(background=0)); w.count=[0]*4; w.initial=0
    for _ in range(160): w.step()
    assert w.births==0

def test_paired_experiment(tmp_path):
    a=experiment(tmp_path,2,2)
    assert len(a['discovery_scores'])==24 and a['all_ledgers']
    assert a['runs']==48+2*len(a['heldout'])
    assert all(v['fed']==320 and v['injected']==260 for v in a['heldout'].values())
    assert a==experiment(tmp_path,2,2)
