import pytest
from model import N,K,SETTINGS,MODES,LAGS,delta,bonds,step,histories,pair,events,trajectory
from experiment import calibrate,experiment

@pytest.mark.parametrize('loss,noise',SETTINGS)
@pytest.mark.parametrize('mode',MODES)
def test_conservation_and_replay(loss,noise,mode):
    a=pair(33,mode,loss,noise,40)
    assert a==pair(33,mode,loss,noise,40)
    assert [r['lag'] for r in a]==list(LAGS)
    assert all(abs(r['bond_diff'])<=K and abs(r['probe_diff'])<=16 for r in a)

@pytest.mark.parametrize('seed',range(8))
def test_local_delta(seed):
    for s in histories(seed):
        for i in range(N):
            t=s[:];j=(i+1)%N;t[i],t[j]=t[j],t[i]
            assert delta(s,i)==bonds(t)-bonds(s)
            before=sum(s);step(s,i,0,'neutral');assert sum(s)==before==K

def test_zero_noise_blocks_loss():
    s=[1]*K+[0]*K
    assert step(s,7,0,'local',0,0)==0
    assert step(s,7,0,'local',0,100)==1

def test_unbiased_equivalence():
    s=histories(5)[0];e=events(77,512)
    assert trajectory(s,e,'local',0,100,100)==trajectory(s,e,'slow',0,0,100)==trajectory(s,e,'neutral',0,0,100)

def test_frozen_control():
    s=histories(5)[0];t=trajectory(s,events(1,512),'slow',0,0,0)
    assert all(v==(s,0) for v in t.values())

def test_same_microstate_same_future():
    s=histories(3)[0];e=events(1,512)
    assert trajectory(s,e,'local',25,10,40)==trajectory(s[:],e,'local',25,10,40)

def test_calibration_reproducible():
    assert calibrate(0,10,2)==calibrate(0,10,2)

def test_experiment(tmp_path):
    a=experiment(tmp_path,2,2)
    assert a['pairs']==72 and a['observations']==288
    assert a==experiment(tmp_path,2,2)
    assert all(x['bond_diff']==[0,0,0] for x in a['contrasts'] if x['lag']==0)
