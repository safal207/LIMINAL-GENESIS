# GENESIS — INFORMATION MEMORY

A bounded digital model of structural history dependence, not a model of DNA, physical wave fields, life or consciousness. The entire dynamical state is a 16-site ring with eight indistinguishable occupied sites. Each tick proposes a nearest-neighbor exchange. During a 512-tick drive, downhill exchanges relative to an imposed binary positional bias are accepted with probability 0.1; other exchanges of unlike sites are accepted. Here downhill means moving from a preferred to a nonpreferred site. The histories use block and alternating bias patterns with the same eight preferred sites, amplitude, duration and proposal budget; phase is randomized per seed. The external bias is not a measured physical energy budget. No adaptive weights, history variable or separate memory exists in the state transition.

## Protocol

Two disjoint blocks of 200 seeds (1000–1199 and 3000–3199). Both histories start at the same random occupancy and receive identical proposal/draw streams, neutral waits of 0, 32, 128 or 512 ticks, and a neutral 16-proposal probe. Four arms: intact, spatially scrambled (same random permutation applied to both states, preserving occupancy), exact reset to one common microstate, and sham (identical drive). 6,400 paired runs / 12,800 trajectories; seeds and drive prefixes reused across conditions, so conditions are not independent. The primary metric is the paired difference in accepted probe exchanges (alternating minus block) at lag 32. Secondary: adjacent occupied pairs (block minus alternating), other lags and paired intact-minus-scrambled contrasts. Intervals are descriptive paired normal-approximation 95% intervals, unadjusted; this exploratory protocol was not externally preregistered. The outcome is not used to update the dynamics.

## Results

| Lag | Series 1: probe difference [95% interval] | Series 2 |
|---|---:|---:|
| 0 | 1.905 [1.380216, 2.429784] | 2.225 [1.711777, 2.738223] |
| 32 | 0.700 [0.219297, 1.180703] | 0.480 [-0.010238, 0.970238] |
| 128 | 0.090 [-0.394740, 0.574740] | 0.215 [-0.285549, 0.715549] |
| 512 | 0.120 [-0.383180, 0.623180] | -0.025 [-0.507994, 0.457994] |

Immediate probe differences replicate, but the primary lag-32 behavioral effect does not exclude zero in both seed blocks. At lag 32, the structural bond differences are 0.435 [0.229585, 0.640415] and 0.530 [0.325842, 0.734158]. The paired intact-minus-scrambled bond contrasts at lag 32 are 0.290 [0.022529, 0.557471] and 0.435 [0.160411, 0.709589]. The immediate intact-minus-scrambled probe contrasts are 2.115 [1.388887, 2.841113] and 2.055 [1.374304, 2.735696]. At lag 32 the probe disruption contrast does not replicate in both blocks. Exact reset and sham give identical outcomes for every pair. Occupancy is conserved in all trajectories. One secondary scrambled bond contrast at lag 512 in series 1 excludes zero; this does not replicate in series 2. No durable behavioral memory is established.

## Reproduce

From this directory:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
python experiment.py --out reproduced
sha256sum -c results/SHA256SUMS
```

29 local tests passed. CI generates and publishes the full CSV and JSON and verifies both SHA-256 digests on Python 3.13. Full local outputs are in the downloadable module archive. The fixed bias and neutral diffusion are imposed, not emergent; only the resulting configurations emerge under those rules. The full microstate is Markovian: identical state and inputs imply identical future, so this is not evidence of information outside the state. Equal bias budgets do not imply equal work or physical energy. Next: test structural retention under noise and different interaction rules, with independent parameters and no externally maintained bias.
