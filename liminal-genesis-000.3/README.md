# GENESIS-000.3 — PERSISTENCE

Exploratory digital graph-state model, separate from the previous reaction-network toy model. Six binary nodes begin active. All four graphs have six directed edges, in-degree and out-degree one, and no self-loops. Local state decay and powered neighbor restoration use identical probabilities across graphs. No biological chemistry, reproduction or learning is modeled. Power is a Boolean gate, not a physical energy ledger.

Two disjoint seed sets (1000–1199 and 2000–2199), 4 graph types, 2 power schedules, 120 ticks: 3,200 runs and 384,000 ticks. Common random numbers pair trials. Outage ticks 40–79 inclusive (zero-based). Control: uninterrupted power. Re-run:

```sh
python -m pip install pytest
python -m pytest -q test_persistence.py
python test_persistence.py > results.json
```

Local test result: 6 passed.

Mean active nodes at final tick after outage / uninterrupted power:

| Topology | Seed set 1000 | Seed set 2000 |
|---|---:|---:|
| 6-cycle | 0.900 / 5.110 | 1.110 / 5.165 |
| 4+2 | 0.440 / 3.855 | 0.595 / 3.785 |
| 3+3 | 0.300 / 3.905 | 0.560 / 4.005 |
| 2+2+2 | 0.170 / 1.915 | 0.275 / 1.880 |

For the 6-cycle, final nonzero fractions following outage were 0.18 and 0.21. All other topologies also lost activity. The paired descriptive normal-approximation 95% intervals for each fragmented topology minus the ring final activity exclude zero in both seed sets. These are exploratory, unadjusted intervals, not a confirmatory inference.

The connected graph maintains more digital activity under these rules, but also has greater baseline activity without an outage. This does not isolate a topology-specific outage resilience effect. Extinction is absorbing by construction; restoration of power alone cannot restart a fully inactive graph. The topology is imposed, not emergent. Parameters are arbitrary. No inference about actual life or biological intelligence follows.

Next: match the state at outage onset, vary graph labeling and parameters, compare recovery conditional on remaining activity, and independently validate.
 
Background reading (not validation of this model):
- https://pubmed.ncbi.nlm.nih.gov/35691485/
- https://doi.org/10.1002/cplx.20191
