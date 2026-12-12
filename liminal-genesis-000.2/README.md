# GENESIS-000.2 — SELF-ORGANIZATION

A bounded, non-biological reaction-network toy model. Six ring patches contain three abstract species, a finite resource store, energy tokens and waste. Each reaction consumes one food and one energy token. A fixed cyclic catalyst graph increases reaction probabilities; degradation and a 75%-rounded-down removal shock perturb the network. The field is a numerical modulation, not a physical field or a DNA mechanism. No organism, fitness objective, learning or reproduction is implemented. No network or external APIs are used.

## Reproduction

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
python experiment.py
```

Two separate seed ranges 1000–1049 and 2000–2049, six arms, 180 steps per run, same initial counts. Controls: no catalyst, shuffled catalyst assignments per patch/tick, no energy, and spatially shuffled field compared with local field. Energy and material ledgers checked every step. Results: `results/runs.csv`, `results/summary.json`, `results/pytest.txt`.

## Findings

600 runs, 108,000 ticks; 32 local tests passed. Mean late-stage population for cycle vs no catalysis: 185.832 vs 9.0315; no energy: 0. Cycle vs shuffled: 185.832 vs 185.6515. Local vs shuffled field: 217.7765 vs 217.6925. In both seed sets, descriptive paired 95% intervals for cycle-minus-shuffled and local-minus-shuffled include zero. Neither structural nor field advantage is established. Recovery threshold: first post-shock tick reaching 90% of pre-shock total; 97% cycle vs 99% shuffled. Relative recovery is misleading for small/zero pre-shock populations; compare absolute tail counts and complete patches instead. The fixed graph is imposed, not emergent. Parameters are exploratory, not independently calibrated. These experiments show conditional maintenance of simulated populations with supplied resources, not spontaneous abiogenesis, physical chemistry, autonomous metabolism or biological intelligence.

Next experiment: enumerate alternative bounded reaction graphs with matched rate budgets, isolate the effect of topology, and measure persistence after energy interruption. Preserve null results.
