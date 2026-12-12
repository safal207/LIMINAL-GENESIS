"""Digital graph-state maintenance toy model, not biological chemistry."""
import random
import json
from statistics import mean, stdev
from math import sqrt

GRAPHS = {'6': (5,0,1,2,3,4), '4+2': (3,0,1,2,5,4),
          '3+3': (2,0,1,5,3,4), '2+2+2': (1,0,3,2,5,4)}


def run(graph, seed, outage):
    rng = random.Random(seed)
    state = [1]*6
    trace = []
    for t in range(120):
        powered = not outage or not 40 <= t < 80
        old = state[:]
        state = []
        for i, j in enumerate(graph):
            decay, repair = rng.random(), rng.random()
            state.append(int((old[i] and decay >= .08) or
                             (powered and old[j] and repair < .45)))
        trace.append(sum(state))
    return trace


def interval(xs):
    m = mean(xs)
    d = 1.96 * stdev(xs) / sqrt(len(xs))
    return [round(m, 4), round(m-d, 4), round(m+d, 4)]


def experiment():
    results = {}
    for start in (1000, 2000):
        seeds = range(start, start+200)
        rows = {g: [run(p, s, True) for s in seeds] for g,p in GRAPHS.items()}
        controls = {g: [run(p, s, False) for s in seeds] for g,p in GRAPHS.items()}
        results[str(start)] = {}
        for g in GRAPHS:
            a, b = rows[g], controls[g]
            results[str(start)][g] = {
                'pre': round(mean(x[39] for x in a),4),
                'outage_end': round(mean(x[79] for x in a),4),
                'recovery_end': round(mean(x[-1] for x in a),4),
                'powered_end': round(mean(x[-1] for x in b),4),
                'nonzero_end_fraction': mean(x[-1]>0 for x in a),
                'paired_outage_minus_powered': interval([x[-1]-y[-1] for x,y in zip(a,b)]),
                'paired_vs_ring': interval([x[-1]-y[-1] for x,y in zip(a,rows['6'])])}
    return results


def test_equal_degrees():
    for graph in GRAPHS.values():
        assert sorted(graph)==list(range(6))
        assert all(i!=j for i,j in enumerate(graph))


def test_reproducibility():
    assert run(GRAPHS['6'], 42, True)==run(GRAPHS['6'], 42, True)


def test_bounds():
    for graph in GRAPHS.values():
        assert all(0<=x<=6 for x in run(graph, 123, True))


def test_outage_no_growth():
    for graph in GRAPHS.values():
        x=run(graph, 42, True)
        assert all(x[t]<=x[t-1] for t in range(40,80))


def test_common_random_numbers():
    for graph in GRAPHS.values():
        assert run(graph,42,True)[:40]==run(graph,42,False)[:40]


def test_extinction_absorbing():
    for graph in GRAPHS.values():
        for seed in range(20):
            x=run(graph,seed,True)
            if 0 in x:
                assert not any(x[x.index(0):])


if __name__ == '__main__':
    print(json.dumps(experiment(), indent=2))
