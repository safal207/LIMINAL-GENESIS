import pytest
from model import N, K, LAGS, ARMS, initial, field, schedule, step, evolve, bonds, pair
from experiment import experiment

@pytest.mark.parametrize('kind',['block','alternating'])
@pytest.mark.parametrize('phase',[0,1,7,15])
def test_equal_bias(kind,phase):
    f=field(kind,phase)
    assert len(f)==N and sum(f)==K and set(f)=={0,1}

@pytest.mark.parametrize('lag',LAGS)
@pytest.mark.parametrize('arm',ARMS)
def test_pair_conserved_and_reproducible(lag,arm):
    r=pair(123,lag,arm)
    assert r['conserved'] and r==pair(123,lag,arm)
    assert 0<=r['block_moves']<=16 and 0<=r['alt_moves']<=16
    if arm in ('reset','sham'):
        assert r['same_state']==r['same_end']==1
        assert r['block_moves']==r['alt_moves'] and r['block_bonds']==r['alt_bonds']

def test_local_swap_and_conservation():
    s=initial(12)
    for e,d in schedule(13,1000):
        t,m=step(s,e,d,(0,)*N)
        assert sum(t)==K
        assert all(t[i]==s[i] for i in range(N) if i not in (e,(e+1)%N))
        assert m==int(s!=t)
        s=t


def test_same_microstate_same_future():
    s=initial(99); events=schedule(8,50)
    assert evolve(s,events,(0,)*N)==evolve(tuple(s),events,(0,)*N)


def test_macrostate_insufficient():
    a=(1,)*K+(0,)*(N-K); b=(1,0)*K
    assert sum(a)==sum(b)==K and bonds(a)==7 and bonds(b)==0
    assert step(a,0,0,(0,)*N)[1]==0 and step(b,0,0,(0,)*N)[1]==1


def test_bad_conditions():
    with pytest.raises(ValueError): pair(1,1,'intact')
    with pytest.raises(ValueError): pair(1,0,'unknown')
    with pytest.raises(ValueError): field('unknown',0)


def test_small_experiment(tmp_path):
    r=experiment(tmp_path,2)
    assert r['conserved'] and r['pairs']==64 and r['trajectories']==128
    assert len(r['summary'])==32 and r==experiment(tmp_path,2)
