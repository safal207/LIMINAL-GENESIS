import pytest
from model import ARMS,NOISES,LAGS,drive,actions,step,readout,payoff,initial,events
from experiment import calibrate,experiment

@pytest.mark.parametrize('arm',ARMS)
@pytest.mark.parametrize('cue',[0,1])
def test_replay(arm,cue):
    assert sum(drive(7,cue,arm))==8
    a=actions(7,cue,arm,5,40,128)
    assert a==actions(7,cue,arm,5,40,128)
    assert len(a[0])==8 and set(a[0])<={0,1} and 0<=a[1]<=128

@pytest.mark.parametrize('mode',['local','slow','neutral','frozen'])
def test_locality(mode):
    s=initial(9)
    for i,u in events(12,512):
        old=s[:];m=step(s,i,u,mode,5,40)
        assert sum(s)==8 and m==int(s!=old)
        assert all(s[k]==old[k] for k in range(16) if k not in (i,(i+1)%16))

@pytest.mark.parametrize('arm',['reset','no_signal','random'])
def test_cue_blind(arm):
    assert actions(2,0,arm,25,40,32)==actions(2,1,arm,25,40,32)

@pytest.mark.parametrize('cue',[0,1])
def test_bit(cue):
    assert actions(7,cue,'bit',5,0,512)[0]==[cue]*8

@pytest.mark.parametrize('target',[0,1])
def test_energy(target):
    for choices in ([0]*8,[1]*8,[0,1]*4):
        r=payoff(choices,target)
        assert 4+r['received']==r['energy']+r['spent']+r['overflow']
        assert 0<=r['energy']<=12 and r['active']<=8
    assert payoff([target]*8,target)['energy']==12
    assert payoff([1-target]*8,target)['active']==2


def test_readout_local():
    assert readout([1,1,1,0]+[0]*12,1)==0
    assert readout([0,0,1,0]+[1]*12,0)==1
    assert readout([1,1,0,0]+[0]*12,1)==1


def test_calibration():
    assert calibrate(5,32,2)==calibrate(5,32,2)


def test_small_experiment(tmp_path):
    r=experiment(tmp_path,2,2)
    assert r['episodes']==4*2*4*9*4
    assert all(v['planned_correct']==4 for v in r['summary'] if v['reliability']==0.5)
    assert all(v['survived']==1 for v in r['summary'] if v['arm']=='bit' and v['reliability']==1)
    assert all(v['planned_correct']==[0,0,0] for v in r['contrasts'] if v['reliability']==0.5)
