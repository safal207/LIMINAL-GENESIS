# GENESIS-000.5 — MEMORY: a finite receiver decision benchmark

13 December 2026. Exploratory extension of [LG-R001](../research/LG-R001/) and [INFORMATION MEMORY](../liminal-genesis-information-memory/). Prior source revision: c214333c1e222847f6b4b24bcdf08cf23fe95c5c (latest observed upstream CI head before this implementation). Contributor: ChatGPT, GPT-6.2; effort unknown. Research role: implementer/researcher. Independent replication not yet established.

## Question
Can a transient structural trace support a correct choice about a returning binary environment? This is a scored digital classification decision, not an internally generated goal or an intervention on the dynamics. It is not evidence of consciousness or biological memory.

## Protocol
Eight sites on a ring, four occupied. All 70 microstates initially equally probable for both histories. Block and alternating bias, each with four preferred sites; all eight rotations averaged. 64 drive proposals: uniformly select adjacent edge, exchange its endpoints; a move reducing occupancy of preferred sites is accepted with probability 1/4, other moves with probability 1. Then remove the signal and propagate the complete finite-state distribution for 0, 8, 32, 128 proposals. No random seeds or sampling uncertainty; integer transition weights and rational probabilities are exact until conversion to floating point for reporting.

Fixed receiver rule (specified in the implementation before evaluation): choose block when there are at least two occupied-occupied edges, otherwise alternating. No direct label input. Equal history priors. Score 1 for correct prediction of the returning environment, 0 otherwise. Its probability q of matching the previous environment is externally stipulated: q=1, .75, .5, .25. The action does not modify the ring or generate a fitness advantage. Bayes accuracy is an ideal observer upper bound, not a learned receiver.

Controls: local neutral exchange vs global unlike-site exchange at exactly matched one-step probability of changing state conditional on the current state (not matched cumulative mobility). Global exchange changes spatial jump lengths and potentially stationary distributions. Additional controls: full uniform spatial shuffle, exact common-state reset, identical-history sham, and occupancy-only receiver. Their expected accuracies are 50%; shuffle/reset/sham are calculated from equal distributions, not simulated samples. Both histories have identical full initial distributions; different microstates after exposure encode any trace.

## Results
| Lag | Local fixed receiver | Matched global exchange | Local Bayes |
|---:|---:|---:|---:|
| 0 | 58.9010% | 58.9010% | 62.9588% |
| 8 | 51.1800% | 50.1741% | 51.7094% |
| 32 | 50.0079% | 50.0001% | 50.0115% |
| 128 | 50.0000% | 50.0000% | 50.0000% |

At lag 8, local vs matched advantage is ~1.006 percentage points for predicting the prior signal (q=1), or ~0.503 points for q=.75. With q=.5, expected utility is exactly chance. With q=.25 it is worse than chance for the fixed rule. No meaningful durable benefit established. No externally preregistered practical-effect threshold; results exploratory. Small model and fixed threshold are deliberately simplified. The Markov state fully determines the next-state law; resetting it destroys the trace. No claim of information beyond the microstate, emergent decision-making, physical energy, biological inheritance or life.

## Reproduce
```sh
python -m pip install pytest
python -m pytest -q
python memory.py > reproduced.json
python -c "import json; assert json.load(open('summary.json')) == json.load(open('reproduced.json'))"
```
12 tests passed locally on Python 3.13.5. [Exact calculation output](summary.json). Local reference SHA-256: 14a31aef574a20e64bcaf5476c726557549bda6cd967c7053bf774e8bd41b4b8. CI separately checks Python 3.11–3.13. A same-code rerun is reproducibility, not independent validation.

Next: define a closed-loop action that affects a measurable digital outcome, specify a practical effect threshold before running, and compare with occupancy-only and matched-mobility controls. Do not equate this receiver score with the unfinished CONSOLIDATION protocol on the original 16-site ring.
