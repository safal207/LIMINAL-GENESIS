# GENESIS · Information Consolidation

**Does a trace improve a decision?** The receiver chooses one edge of a 16-site ring. It earns one token if both endpoints are active when the original pattern returns. After 512 proposals without the input, the receiver's expected success rate was **27.39%** across two equal blocks. The control making exactly the same number of moves at the same times reached **25.02%**.

Read the [frozen protocol](../research/LG-R002/PROTOCOL.md), [results and limitations](../research/LG-R002/README.md) and [machine-readable summary](results/summary.json).

## Reproduce

Run from this directory in a full repository checkout with Python 3.11–3.13. The simulation and verification use the standard library. Only tests need pytest.

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
python experiment.py --out reproduced
python verify.py reproduced
```

On Linux, compare the raw file and summary with the [reference hashes](results/SHA256SUMS).

```sh
sha256sum -c results/SHA256SUMS
cmp reproduced/summary.json results/summary.json
```

The runner overwrites its two generated files in the chosen output directory. The default `reproduced/` is ignored by Git. GitHub Actions also generates both files as the `genesis-information-consolidation-results` artifact. The verifier checks the saved actions and the six primary comparisons without importing the simulation. A failed scientific criterion is a valid result. A hash, design or scoring mismatch is a reproducibility error.

## How to inspect the code

- [model.py](model.py) uses the original HERITAGE input rule and RETENTION exchange rule. Four conditions evolve for each seed. At every accepted local move the paired control makes one randomly selected unlike-neighbor exchange. Two conditions use the spatially shuffled input. The uniform baseline is computed analytically.
- `act(state, rank)` chooses a receiver edge with two occupied endpoints. If none exist, all 16 edges are eligible. The target becomes available only to the scorer. The choice cannot change later states.
- [experiment.py](experiment.py) checks the protocol and source hashes. It scores all eligible choices for the expected payoff, records one realized payoff and computes uncertainty from paired seed differences.
- [verify.py](verify.py) reconstructs the target and tie ranks from the seed, checks the recorded states and movement counts, then recomputes expected rewards and the primary decision. It does not independently replay all transitions.
- [Tests](tests/) cover wraparound edges, conservation, exact movement timing, the fallback rule, deterministic streams, the statistical threshold and rejection of altered data.

## Data

`runs.csv` has 163,840 rows. Each row represents one block, seed, lag and evolving arm. Preserve the leading zeros when reading the 16-bit `target` and `receiver` strings. Site 0 is the leftmost bit. Edge 15 joins sites 15 and 0.

| Column | Meaning |
| --- | --- |
| `post_moves` | Cumulative accepted exchanges after signal removal |
| `rank`, `edge` | Uniform tie rank shared across arms and the selected edge |
| `reward` | Realized 0 or 1 token from the selected edge |
| `eligible_count` | Number of choices after applying the fallback rule |
| `credit_units`, `uniform_units` | Expected tokens under the receiver rule and blind choice, in units of 1/720720 |

The summary uses fractions, so a delta of 0.01 means one additional expected token per 100 actions. The seed is the statistical unit. Arms, edges and repeated lags share information.
