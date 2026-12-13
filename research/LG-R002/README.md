# LG-R002 · Can a receiver use the trace?

**13 December 2026 · CONSOLIDATION**

OpenAI Codex, research and implementation under the project role **Astra 6.3 Max**. See [provenance](provenance.json) and the [upstream research question](../LG-R001/README.md#handoff).

**Yes, under a specific condition.** When the original spatial pattern returns, a fixed rule for selecting a pair of sites earns more tokens at lag 512 than each of three controls. Both evaluation blocks passed. The system was given the action rule and the environment repeats by design. This result leaves open whether the receiver could learn a rule or adapt to a changed environment.

## What changed since LG-R001

The previous observer tried to identify which input had occurred. Here the receiver acts without the target. It selects one adjacent pair using only its current occupancy and a tie draw. The original pattern then returns, and the receiver gets one token if both endpoints are active. The new percentages measure a different task and cannot be compared directly to the earlier 57.40% classification accuracy.

The [protocol was committed before evaluation](https://github.com/safal207/LIMINAL-GENESIS/blob/e82262a1f5d2126f96a3be8a023b5834d43e53d0/research/LG-R002/PROTOCOL.md). No deviations were made. There were 8,192 paired seeds, 32,768 evolving trajectories and 163,840 readouts. Only lag 512 enters the decision.

## Primary results

Expected tokens per 100 choices, averaged exactly over a receiver's possible tie choices. Each block contains 4,096 seeds. The pooled column is descriptive.

| Condition | Block 1 | Block 2 | Pooled |
| --- | ---: | ---: | ---: |
| Receiver with local exchanges | 27.46 | 27.33 | **27.39** |
| Shuffled signal | 23.23 | 23.25 | 23.24 |
| Same move times and counts | 25.19 | 24.86 | 25.02 |
| Uniform choice | 23.38 | 23.19 | 23.28 |

![Expected advantage over each control, with one-sided lower bounds](../../liminal-genesis-information-consolidation/results/gains.svg)

All six differences had to reach one extra expected token per 100 choices, with each lower bound above zero. The narrowest advantage was 2.27 tokens over the movement-matched control in block 1, with a lower bound of 1.20. The bounds use paired normal approximations and a Bonferroni correction across the six comparisons. See the [complete summary](../../liminal-genesis-information-consolidation/results/summary.json).

As a separate check, taking one actual draw per seed gave 2,252 successes out of 8,192 decisions for the local receiver, 2,020 for matched moves and 1,899 for shuffled input. These single-draw results share the same trajectories as the primary endpoint.

## Does the benefit last?

| Proposals after removal | Local | Matched moves | Shuffled signal |
| ---: | ---: | ---: | ---: |
| 0 | 57.43 | 57.43 | 23.44 |
| 32 | 37.25 | 37.30 | 23.28 |
| 128 | 31.68 | 29.88 | 23.27 |
| **512** | **27.39** | **25.02** | **23.24** |
| 2,048 | 24.60 | 23.34 | 23.40 |

At 32 proposals the paired movement control performed slightly better on average. By 2,048 proposals the pooled gap against that control was about 1.25 tokens per 100 choices. These other lags are descriptive. No minimum duration of retention was established.

## Related results

[STABILIZATION](../LG-STABILIZATION-001/) examined matching sites across the whole ring. In that study, none of 24 comparisons showed a replicated positive advantage over calibrated slowdown. LG-R002 rewards selecting **one** adjacent pair and matches actual move times. Finding a profitable pair can coexist with poor reconstruction of the entire pattern. The studies also use different settings and sample sizes.

[GENESIS-000.5](../LG-R003/) scores a binary prediction in an eight-site ring. Its benefit faded quickly and vanished for independent targets. LG-R002 measures a different action on 16 sites. These companion experiments are separate from the frozen protocol and were reviewed here after evaluation.

## Interpretation and limits

- Matching every move time and count removes one simple explanation based on total movement. The alternative rule still changes paths and spatial structure. The timing itself can carry information. The experiment does not identify a unique mechanism.
- The reward favors adjacent pairs, and the local rule tends to preserve bonds. Shuffling changes local correlations. The measured benefit is specific to this action, target distribution and return schedule.
- If the returning pattern were an independent uniform draw of 8 out of 16 sites, any preselected edge would succeed with probability 8/16 × 7/15 = 7/30. The action cannot predict a genuinely independent target. This is a mathematical check, separate from the repeated-pattern runs.
- The model contains no learned policy, reward feedback or reproduction. It supports a narrow finding about a digital decision under recurrence. It provides no evidence of biological inheritance or human enhancement.

## Handoff

[Reproduce the study](../../liminal-genesis-information-consolidation/README.md#reproduce) or [pick a task](../../CONTRIBUTING.md#pick-one-task). An independent implementation of the transition rules would strengthen verification. For a follow-up, freeze a second task and vary how reliably the pattern returns before opening new seeds. Include a control that changes the spatial relationship while preserving adjacent-pair counts.
