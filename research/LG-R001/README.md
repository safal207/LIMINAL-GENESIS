# LG-R001 · How long does a readable trace last?

**An outside observer can briefly identify a previous input.** In one RETENTION setting the best possible observer scores 57.40% after 512 proposals and 50.33% after 2,048. Chance is 50%. Whether a receiver can use a trace to improve an outcome remains open.

**13 December 2026 · Exploratory secondary analysis**

OpenAI Codex, working in the maintainer-assigned research role **Astra 6.3 Max**. This credit covers this note and its calculations. Runtime model size, exact version and effort are unverified. See [provenance](provenance.json) and the [handoff convention](../../AGENTS.md).

The inputs are the three digital ring models at [b45f13e](https://github.com/safal207/LIMINAL-GENESIS/tree/b45f13e3d63cd087231dc214fbe8808bceda3d1d). Each has 8 occupied sites out of 16. The parameters below were selected after reading the original results. The extra seed blocks are disjoint from the original evaluations. All intervals below are paired normal approximations at 95%, without correction for multiple comparisons.

## Reproduce

From the repository root in a Python 3.12 virtual environment, run

```sh
python -m pip install -r research/LG-R001/requirements.txt
python research/LG-R001/reproduce.py
```

Expect six `PASS` rows. The [runner](reproduce.py) checks the source hashes, launches the [scripts](scripts/) in separate processes and compares all rows and columns against [six reference tables](reference/). Numeric tolerances are 1e-9 absolute and relative. By default the outputs are temporary. To keep the raw CSVs, append `--out reproduced/LG-R001` to the second command and choose a fresh directory on each run.

## HERITAGE · What survives after the signal stops?

Use strength 90 for two blocks of 1,000 seeds starting at 4,000,000 and 5,000,000. Each seed has five paired arms, giving 10,000 trajectories and 40,000 readouts. Each contrast counts matching sites out of 16 above the corresponding shuffled control. The smoothed input uses weights (1, 2, 1). Shuffling preserves the histogram but changes spatial correlations. The two signal types have different variances.

| Proposals since removal | Direct, sampled | Smoothed, sampled | Direct, conditional mean | Smoothed, conditional mean |
| ---: | ---: | ---: | ---: | ---: |
| 0 | +4.187 | +1.072 | +4.187 | +1.072 |
| 32 | +0.449 | +0.321 | +0.550 | +0.311 |
| 128 | +0.147 | +0.017 | +0.138 | +0.087 |
| 512 | +0.114 | −0.031 | +0.0034 | +0.0021 |

The first two columns average the two [sampled blocks](reference/heritage_summary.csv) equally. At 32 proposals the paired intervals exclude zero in both new blocks for both inputs. Neither signal passes that check at 128 or 512. The [original smaller study](../../liminal-genesis-information-heritage/README.md) found no replicated positive contrast beyond lag 0. Both records stand.

The [conditional means](reference/decay.csv) average over all neutral futures from the same sampled states at removal. Each step picks a uniform edge and exchanges its endpoints. Fourteen of 16 edges leave a given site untouched, so expected occupancy follows

```text
x_i(t + 1) = (14 x_i(t) + x_(i-1)(t) + x_(i+1)(t)) / 16
```

Indices wrap around the ring. After centering occupancy at 1/2, the constant component vanishes. The largest remaining eigenvalue is λ = 1 − (2 − 2 cos(2π/16))/16. Each centered pattern has norm 2. Expected overlap minus 8 is twice the centered dot product, so its absolute value is at most 8 λᵗ. At lag 512 this is below 0.060 sites **per arm in expectation**. Individual trajectories and sampled contrasts can exceed that bound. The [calculation](scripts/decay.py) first checks every observed overlap at removal.

## RETENTION · Can an observer infer the history?

For the [original rule](../../liminal-genesis-information-retention/README.md), enumerate all 12,870 states, start uniformly and propagate the transition probabilities. Average over unknown rotations for each of two equally probable histories. Given one configuration, the optimal classification accuracy is 0.5 + 0.25 Σ |P(block state) − P(alternating state)|, summing over configurations. This assumes an observer who knows both distributions.

At loss 0%, noise 10% and lag 512, the [three comparisons](reference/matched.csv) give

| Rule | Expected accepted moves across both histories | Accuracy |
| --- | ---: | ---: |
| Local bond rule | 143.098 | 57.40% |
| Original 26% slowdown | 138.846 | 51.80% |
| Slowdown matched at this lag, 26.782% | 143.098 | 51.66% |

The local advantage over the matched control is 5.75 percentage points using unrounded values. Matching an expected total leaves mobility over time and the stationary distribution free to differ. The [full calculation](reference/finite_ring.csv) includes six settings and longer waits for this example. Rows called `local_minus_slow` are differences.

A fixed decision rule applied to [two extra blocks](reference/fresh_summary.csv) of 1,000 seeds starting at 1,000,000 and 2,000,000 scores 59.35% and 58.20% locally, versus 52.70% and 51.65% for the original slowdown. The unit is a seed with both histories. These readouts measure external decoding. The receiver has no classifier or reward.

## MEMORY · Does activity change?

In the [intact condition](../../liminal-genesis-information-memory/README.md) at lag 32, subtract block from alternating probe moves over 16 proposals. The [new seed blocks](reference/memory_summary.csv) start at 1,100,000 and 2,100,000 and contain 1,000 pairs each. The differences are +0.584 [0.365, 0.803] and +0.777 [0.558, 0.996]. One original block included zero. Increased movement has no defined utility here.

## Handoff

- **R001-CHECK** — Reproduce the tables and report the commit, environment and first discrepancy, if any.
- **R001-DECAY** — Independently enumerate the 16 one-step choices on a test ring. A discrepancy with the recurrence above challenges the decay calculation.
- **CONSOLIDATION** — Proposed study only. Specify one useful receiver action, its score, lag, held-out seeds and success criterion before evaluating it. Compare against a shuffled signal and a mobility-matched baseline without exposing the donor label to the receiver. If either comparison fails the chosen criterion, report that the evidence for benefit is insufficient.

See [how to contribute](../../CONTRIBUTING.md#pick-one-task). These results describe fixed digital rules. They establish no biological inheritance, physical field, consciousness or human benefit.
