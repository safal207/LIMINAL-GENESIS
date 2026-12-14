# LG-R002 follow-up: recurrence-only transfer baseline

Status: analytical sensitivity check of archived outputs. Not a new execution, an independent replication, a confidence interval, or a claim of learning.

## Why this follows LG-R002

The frozen receiver chooses before the target returns. Its scoring token is recorded after the choice and is never fed back. Removing scoring cannot change its choices by construction; changing only the scoring weights can change the ranking without demonstrating reward-based adaptation. Keep the historical protocol and results frozen.

## Model and calculation

At lag 512, suppose a target is the original donor with probability p; otherwise it is drawn independently and uniformly from all eight-of-sixteen patterns. The mixture coin and the fallback pattern are independent of every receiver state and action, and are not revealed before the action. The receiver and the movement-matched control make the same choices they would under the frozen setup.

On the independent branch any chosen adjacent edge has probability `(8/16) × (7/15) = 7/30` of both sites being occupied. Thus for each arm A, the mixed expected score is `p × archived_repeat_score_A + (1-p) × 7/30`. Both arms share the same fallback, so the gap is exactly p times the archived gap. Results below use the `expected` fields of the [pinned LG-R002 summary](https://github.com/safal207/LIMINAL-GENESIS/blob/0afd6578fe46bc427cea87380453217e9d8ef10b/liminal-genesis-information-consolidation/results/summary.json), not single-draw results.

| Recurrence | Local minus matched, block 1 (pp) | Local minus matched, block 2 (pp) |
| --- | ---: | ---: |
| 0% | 0.00 | 0.00 |
| 25% | 0.57 | 0.62 |
| 50% | 1.14 | 1.23 |
| 75% | 1.70 | 1.85 |
| 100% | 2.27 | 2.47 |

Under these explicit assumptions, 25% recurrence puts both projected means below the original practical threshold of one percentage point; at 50% the projected means exceed it. This is not a pass against the frozen six-comparison decision rule and does not evaluate structured shifts, learning, or out-of-sample trajectories.

## What remains

1. **R002-REPLAY:** reproduce transition rules in an independent implementation and publish matched per-seed outputs, including dispersion and quantiles. The original code rerunning itself is not independent replication.
2. **R002-TRANSFER:** preregister fresh seed blocks and add a changed target that preserves the donor's occupied adjacent-edge count but changes its spatial location. Verify the eligible target count up front, handle degenerate donors without dropping seeds silently, and compare with the original movement-matched control. Report the two blocks separately and distinguish practical size from uncertainty.
3. **Reward dependence:** treat learning as a separate digital experiment. Compare a receiver allowed to update from rewards with a frozen copy and a reward-blind control, then test on held-out rules. Do not infer cognition from history dependence.
