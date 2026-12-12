# GENESIS-000.4 — RESILIENCE

A bounded binary digital graph experiment. No physical energy model, biological chemistry, organism, learning or life. The four fixed directed graphs all have six nodes, six edges, in/out degree one. Each paired trial begins at exactly the same bitmask and uses the same exogenous random masks. During outage, repair is disabled, so all four graphs reach exactly the same state when power returns. The powered control runs for the same total duration.

Factorial sensitivity grid: decay 0.04/0.08/0.16, repair 0.25/0.45/0.65, outage 5/20/40, initial active nodes 3/6, 40 recovery ticks. Two disjoint seed blocks 1000–1099 and 2000–2099. Initial three-node masks sampled uniformly using a separate seed. No warmup. Graph labels fixed; seed blocks reused across settings, so comparisons across settings are not independent.

## Reproduce
```sh
python -m pip install pytest
python -m pytest -q test_resilience.py
python resilience.py
```
Generates results.csv (432 aggregated rows) and summary.json. CI publishes both artifacts for each Python version. 12 local tests passed; 86,400 runs, 5,328,000 ticks.

## Findings
| Graph | Outage final | Powered final | Absolute loss |
|---|---:|---:|---:|
| 6 | 2.7432 | 4.4613 | 1.7181 |
| 4+2 | 2.0433 | 3.6946 | 1.6513 |
| 3+3 | 1.9847 | 3.7680 | 1.7832 |
| 2+2+2 | 1.4063 | 2.6908 | 1.2845 |

Mean end-of-outage count is identical (1.395) for all graphs. Ring has higher pooled final activity, but its absolute outage penalty is larger than two fragmented graphs and smaller than one. The primary exploratory contrast is (ring outage final - ring powered final) - (alternative outage final - alternative powered final). Positive means smaller absolute loss for the ring. Of 162 matched parameter/alternative comparisons, nominal paired normal-approximation 95% intervals excluded zero positively in both seed blocks in 57 cases, negatively in 45, and neither replicated direction in 60. No multiple-comparison adjustment; these are exploratory diagnostics, not confirmatory evidence. Reuse of seeds creates cross-setting dependence. Low baseline activity can limit possible absolute loss. Conditional recovery means are reported only for trials with nonzero state at restoration, matched across graphs; extinction is absorbing by design. Graphs and parameter ranges are imposed, not emergent or independently calibrated. Conclusions limited to the specified digital rules.

Next: investigate state information and history in a separately specified digital memory model; test whether current state alone predicts the next state under fixed inputs.
