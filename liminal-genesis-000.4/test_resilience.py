from resilience import GRAPHS,TABLE,noise,initial,run,experiment,summarize


def test_matched_degrees():
    for p in GRAPHS.values():
        assert sorted(p)==list(range(6))
        assert all(i!=j for i,j in enumerate(p))


def test_table():
    for g,p in GRAPHS.items():
        for s in range(64):
            assert TABLE[g][s]==sum(((s>>j)&1)<<i for i,j in enumerate(p))


def test_initial():
    for n in (3,6):
        assert initial(1,n).bit_count()==n
        assert initial(1,n)==initial(1,n)


def test_reproducibility():
    assert noise(5,.08,.45,10)==noise(5,.08,.45,10)


def test_outage_same_exact_state():
    draws=noise(42,.08,.45,60)
    a=[run(g,initial(42,3),draws,20)[:21] for g in GRAPHS]
    assert all(x==a[0] for x in a)


def test_no_growth_outage():
    a=run('6',63,noise(42,.08,.45,60),20)
    assert all(y & x == y for x,y in zip(a[:20],a[1:21]))


def test_absorbing_zero():
    for g in GRAPHS:
        assert run(g,0,[(63,63)]*5,0)==[0]*6


def test_no_decay():
    assert run('6',63,noise(42,0,.45,10),10)==[63]*11


def test_zero_repair():
    for g in GRAPHS:
        d=noise(42,.08,0,20)
        assert run(g,63,d,10)==run(g,63,d,0)


def test_control_dominates():
    for g in GRAPHS:
        d=noise(42,.08,.45,60)
        a=run(g,63,d,20); b=run(g,63,d,0)
        assert all(x & y==x for x,y in zip(a,b))


def test_full_repair():
    assert run('6',1,[(63,63)]*5,0)[-1]==63


def test_summary_small():
    rows=list(experiment(n=2)); s=summarize(rows)
    assert len(rows)==432
    assert s['runs']==1728 and s['comparisons']==162
    assert all(r['loss']>=0 for r in rows)
    assert all(r['ring_relative_resilience']==0 for r in rows if r['graph']=='6')
    assert all(r['conditional_final'] is None for r in rows if r['survivors']==0)
