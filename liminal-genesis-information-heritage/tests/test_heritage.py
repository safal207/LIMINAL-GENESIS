import pytest
from model import N,K,ARMS,STRENGTHS,LAGS,occupancy,events,signal,step,overlap,run
from experiment import experiment

@pytest.mark.parametrize('arm',ARMS)
@pytest.mark.parametrize('strength',STRENGTHS)
def test_replay_and_bounds(arm,strength):
    r=run(33,arm,strength)
    assert r==run(33,arm,strength)
    assert [v['lag'] for v in r]==list(LAGS)
    assert all(0<=v['match']<=N and v['signal_sum']==32 for v in r)

@pytest.mark.parametrize('arm',['direct','field'])
@pytest.mark.parametrize('seed',range(4))
def test_shuffled_signal_budget(arm,seed):
    d=occupancy(seed); order=list(range(N))[::-1]
    assert sorted(signal(d,arm,order))==sorted(signal(d,arm+'_shuffled',order))

@pytest.mark.parametrize('seed',range(4))
def test_zero_strength_null(seed):
    rows=[run(seed,a,0) for a in ARMS]
    assert all([(v['match'],v['drive_moves']) for v in r]==[(v['match'],v['drive_moves']) for v in rows[0]] for r in rows)

@pytest.mark.parametrize('strength',STRENGTHS)
def test_none_independent(strength):
    assert run(7,'none',strength)==run(7,'none',0)

def test_local_conservation():
    s=list(occupancy(7)); bias=signal(occupancy(9),'field',range(N))
    for i,u in events(12,1000):
        old=s[:]; moved=step(s,i,u,bias,90)
        assert sum(s)==K and set(s)<={0,1}
        assert all(s[k]==old[k] for k in range(N) if k not in (i,(i+1)%N))
        assert moved==int(old!=s)

def test_unfavorable_move():
    s=[1,0]+[0]*14; bias=(4,0)+(0,)*14
    assert step(s,0,10,bias,90)==0
    assert step(s,0,9,bias,90)==1

def test_invalid_conditions():
    with pytest.raises(ValueError): run(1,'unknown',90)
    with pytest.raises(ValueError): run(1,'direct',101)

def test_overlap():
    a=occupancy(4); assert overlap(a,a)==16 and overlap(a,tuple(1-x for x in a))==0

def test_small_experiment(tmp_path):
    r=experiment(tmp_path,2)
    assert r['trajectories']==60 and r['observations']==240
    assert r==experiment(tmp_path,2)
    assert all(v['match']==[0,0,0] for v in r['contrasts'] if v['strength']==0)
