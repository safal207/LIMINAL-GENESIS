import pytest
from model import ARMS,MODES,STRENGTHS,NOISES,LAGS,occupancy,signal,drive,events,step,trajectory
from experiment import calibrate,experiment

@pytest.mark.parametrize('arm',ARMS)
@pytest.mark.parametrize('strength',STRENGTHS)
def test_drive(arm,strength):
    d,x=drive(4,arm,strength)
    assert sum(d)==sum(x)==8 and (d,x)==drive(4,arm,strength)

@pytest.mark.parametrize('mode',MODES)
@pytest.mark.parametrize('noise',NOISES)
def test_replay(mode,noise):
    d,x=drive(3,'direct',90); e=events(8,512)
    a=trajectory(d,x,e,mode,noise,40)
    assert a==trajectory(d,x,e,mode,noise,40)
    assert [r['lag'] for r in a]==list(LAGS)
    assert all(0<=r['match']<=16 and 0<=r['moves']<=r['lag'] for r in a)

@pytest.mark.parametrize('channel',['direct','field'])
def test_shuffle(channel):
    d=occupancy(7);order=list(range(15,-1,-1))
    assert sorted(signal(d,channel,order))==sorted(signal(d,channel+'_shuffled',order))

@pytest.mark.parametrize('arm',ARMS)
def test_zero_strength(arm):
    assert drive(7,arm,0)==drive(7,'none',0)

@pytest.mark.parametrize('mode',MODES)
def test_locality(mode):
    s=occupancy(9)
    for i,u in events(12,512):
        old=s[:];m=step(s,i,u,mode,25,30)
        assert sum(s)==8 and m==int(s!=old)
        assert all(s[k]==old[k] for k in range(16) if k not in (i,(i+1)%16))


def test_neutral_equivalence():
    d,x=drive(5,'field',90); e=events(4,512)
    assert trajectory(d,x,e,'local',100,0)==trajectory(d,x,e,'slow',0,100)==trajectory(d,x,e,'neutral',0,0)


def test_frozen():
    d,x=drive(5,'direct',90);r=trajectory(d,x,events(3,512),'slow',0,0)
    assert len({v['match'] for v in r})==1 and all(v['moves']==0 for v in r)


def test_invalid_mode():
    with pytest.raises(ValueError): trajectory(occupancy(1),occupancy(2),[],'bad',0,0)


def test_calibration():
    assert calibrate(90,5,'direct',2)==calibrate(90,5,'direct',2)


def test_small_experiment(tmp_path):
    r=experiment(tmp_path,2,2)
    assert r['trajectories']==240 and r['observations']==960
    assert all(v['local_minus_mode']==[0,0,0] for v in r['contrasts'] if v['lag']==0)
