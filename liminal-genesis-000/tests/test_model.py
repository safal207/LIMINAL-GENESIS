import pytest
from genesis import World, Rules
from genesis.experiment import run, summarize, ARMS

@pytest.mark.parametrize('arm',list(ARMS))
@pytest.mark.parametrize('seed',[0,1,7])
def test_conservation(arm,seed):
    w=World(ARMS[arm],seed)
    for _ in range(60): w.step(); w.check()
    for _ in range(20): w.step(False); w.check()
    assert w.t==80

@pytest.mark.parametrize('arm',list(ARMS))
def test_reproducibility(arm):
    a,b=World(ARMS[arm],42),World(ARMS[arm],42)
    for _ in range(40): a.step(); b.step()
    assert a.metrics()==b.metrics() and a.bonds==b.bonds and a.field==b.field

def test_no_energy_no_bonds():
    w=World(Rules(exposure='none',field_mode='local'))
    for _ in range(100): w.step()
    assert w.formed==w.injected==0

def test_equal_budget():
    a,b=World(Rules()),World(Rules(exposure='uniform'))
    for _ in range(160): a.step(); b.step()
    assert a.injected==b.injected==1920

def test_stop_drive():
    w=World()
    for _ in range(24): w.step()
    old=w.injected
    for _ in range(20): w.step(False)
    assert w.injected==old

def test_unlike_only():
    w=World()
    for _ in range(100): w.step()
    assert all(w.matter[a]!=w.matter[b] for a,b in w.bonds)

def test_break_release():
    w=World(Rules(decay=1,cooling=0,exposure='none'))
    edge=next(e for e in w.edges if w.matter[e[0]]!=w.matter[e[1]])
    w.bonds[edge]=0; w.formed=1; w.injected=w.r.bond_energy
    w.step(False)
    assert w.broken==1 and sum(w.energy)==w.r.bond_energy

def test_pulse_formation():
    w=World(Rules(pulse=1000))
    w.step(); assert w.formed>0 and w.metrics()['largest']>1

@pytest.mark.parametrize('kw',[{'side':1},{'decay':2},{'field_mode':'magic'},{'activation':1},{'exposure':'bad'},{'pulse_every':0}])
def test_invalid(kw):
    with pytest.raises(ValueError): Rules(**kw)

def test_summary():
    rows=run(n=3,drive_ticks=16,quiet_ticks=8)
    s=summarize(rows)
    assert s['runs']==15 and len(s['paired_contrasts'])==12
