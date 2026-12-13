# GENESIS — INFORMATION RETENTION

A bounded digital ring of 16 sites with eight conserved particles. The full state is the occupancy array; no history buffer, learning or hidden memory is used. Two imposed drive patterns (block and alternating) operate for 512 proposals on the same initial state and event stream. After drive removal, compare local bond-preserving exchanges with neutral exchanges and a uniformly slowed control. All arms receive the same 512 proposals and random draws; a neutral 16-proposal probe measures behavior at lags 0, 32, 128 and 512. No physical energy accounting is claimed.

## Design

Two bond-loss acceptance settings (0%, 25%) crossed with three noise settings (0%, 10%, 30%). Noise adds a uniform escape probability for bond-losing exchanges: effective acceptance = noise + floor((100-noise)*loss/100). Neutral and slowed controls are independent of bond change. On calibration seeds 100–123, choose the uniform acceptance probability on a 2-percentage-point grid closest to the mean total accepted moves of both histories at lag 512. This does not exactly match the number of moves at each lag or individual trajectory. The initial pilot used a 10-point grid and evaluation seeds 1000–1079 and 3000–3079; after inspecting its calibration mismatch, refine the grid and use fresh evaluation blocks 5000–5079 and 7000–7079. Pilot outputs are preserved in the local archive. Evaluation comprises 2,880 paired runs / 5,760 trajectories and 11,520 lag observations. There are 160 independent evaluation seeds; reused seeds and neutral arms make observations dependent. No external preregistration. Paired normal-approximation 95% intervals are descriptive and unadjusted for the sensitivity grid.

## Results

At loss=0%, noise=10%, lag=512, local bond contrast (block minus alternating) is 0.375 and 0.300 in the two blocks; slowed control -0.025 and -0.2375. Paired local-minus-slow structural contrast: 0.400 [0.028378, 0.771622] and 0.5375 [0.144658, 0.930342]. Accepted moves (both histories combined) local/slow: 142.2125/141.275 and 141.1875/140.725. Probe contrast local-minus-slow: 0.8125 [-0.313593, 1.938593] and 0.6625 [-0.445555, 1.770555]. No replicated positive probe contrast against the slowed control at any nonzero lag across the six settings. Only one of 18 setting/lag comparisons has a positive structural contrast with both nominal intervals excluding zero; two comparisons have negative structural contrasts in both blocks (loss=0, noise=0, lags 32 and 128). These exploratory results do not establish a general or confirmatory advantage. The local rule changes the stationary distribution and activity over time; matching aggregate mobility does not isolate a unique memory mechanism. No biological intelligence or physical field is modeled.

## Reproduce

From this directory:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
python experiment.py --out reproduced
sha256sum -c results/SHA256SUMS
```

32 local tests passed. CI verifies the full generated summary and CSV, not just selected means. Full data and pilot results are in the local archive. Next: test spatial-pattern decoding on held-out histories, mobility-matched controls at each lag, and independent lattice sizes.
