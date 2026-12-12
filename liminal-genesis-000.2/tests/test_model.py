import pytest
from model import Config, MODES, World, run

@pytest.mark.parametrize('mode',MODES)
def test_ledger(mode):
    w=World(mode,4)
    for _ in range(w.cfg.steps):
        w.step(); assert w.ledger()

@pytest.mark.parametrize('mode',MODES)
def test_reproducibility(mode):
    assert run(mode,10)==run(mode,10)

@pytest.mark.parametrize('mode',MODES)
def test_no_energy(mode):
    w=World(mode,7,Config(energy_feed=0))
    for _ in range(w.cfg.steps): w.step()
    assert w.metrics()['total']==0 and w.spent==0

@pytest.mark.parametrize('mode',MODES)
def test_zero_seed_no_background(mode):
    w=World(mode,1,Config(seed_count=0,background=0))
    for _ in range(w.cfg.steps): w.step()
    assert w.metrics()['total']==0

@pytest.mark.parametrize('kwargs',[{'patches':0},{'steps':10},{'feed':-1},{'decay':2},{'background':-1},{'field_strength':float('nan')}])
def test_invalid_config(kwargs):
    with pytest.raises(ValueError): Config(**kwargs)

def test_shock_is_accounted():
    w=World('disabled',0,Config(decay=0,background=0,shock_at=1))
    assert w.step()['total']==72
    assert w.step()['total']==18
    assert w.waste>=54 and w.ledger()

def test_horizon():
    w=World(cfg=Config(steps=2,shock_at=1));w.step();w.step()
    with pytest.raises(RuntimeError): w.step()

def test_unknown_mode():
    with pytest.raises(ValueError): World('unknown')

def test_field_is_not_energy():
    w=World('local_field',2,Config(energy_feed=0))
    w.step();assert w.injected==0 and w.spent==0

def test_no_feed():
    w=World('cycle',3,Config(feed=0))
    for _ in range(w.cfg.steps): w.step()
    assert w.metrics()['total']==0 and w.feed_total==0

def test_controls():
    # With no catalytic or field influence, every arm uses the same transitions.
    cfg=Config(catalytic_strength=0,field_strength=0)
    w=[World(m,3,cfg) for m in MODES]
    for _ in range(cfg.steps): assert len({tuple(x.step().values()) for x in w})==1
