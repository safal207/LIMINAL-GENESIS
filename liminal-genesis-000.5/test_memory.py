from fractions import Fraction
from memory import *
import pytest

@pytest.mark.parametrize('mode',['drive','local','matched'])
def test_kernel(mode):
    k,d=kernel(mode,bias(0,0))
    for s,row in k.items():
        assert sum(w for t,w in row)==d
        assert all(t in STATES and w>0 for t,w in row)

def test_mobility():
    a,_=kernel('local'); b,_=kernel('matched')
    for s in STATES:
        assert sum(w for t,w in a[s] if t!=s)==sum(w for t,w in b[s] if t!=s)

def test_uniform_stationary_local():
    a,_=kernel('local')
    assert advance(Counter({s:1 for s in STATES}),a)==Counter({s:128 for s in STATES})

def test_no_drive():
    assert driven(0,0)==driven(1,0)

def test_bias_budget():
    assert all(bias(h,p).bit_count()==4 for h in (0,1) for p in range(N))

def test_mass():
    assert sum(driven(0,3).values())==N*len(STATES)*32**3

def test_sham_and_reset():
    x=Counter({15:1}); assert accuracy(x,x)==bayes(x,x)==Fraction(1,2)

def test_bayes_bound():
    x,y=driven(0,4),driven(1,4)
    assert Fraction(1,2)<=bayes(x,y)<=1
    assert accuracy(x,y)<=bayes(x,y)

def test_score():
    assert score(Fraction(3,4),Fraction(1,2))==Fraction(1,2)
    assert score(Fraction(3,4),Fraction(1,4))==Fraction(3,8)

def test_report():
    r=experiment(); assert r['states']==70 and len(r['rows'])==8
    for row in r['rows']:
        assert row['sham']==row['reset']==row['count_only']==row['shuffled']==.5
        assert row['accuracy']<=row['bayes']+1e-12
