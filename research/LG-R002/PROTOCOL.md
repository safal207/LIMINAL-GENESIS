# LG-R002 · CONSOLIDATION protocol

**Frozen before running the evaluation seeds on 13 December 2026.** This is an internal, versioned protocol for a digital simulation. The earlier [LG-R001 handoff](../LG-R001/README.md#handoff) was reviewed at [c214333](https://github.com/safal207/LIMINAL-GENESIS/tree/c214333c1e222847f6b4b24bcdf08cf23fe95c5c). Previous results informed this design. This protocol has no external registration.

## One question

When a spatial input returns after a delay, does a fixed receiver policy collect more resources than three controls? This tests usefulness in one designed environment. The policy and the recurrence of the input are imposed. The receiver has no training, external classifier or access to the target when it acts.

## One action and one primary outcome

A ring has 16 sites, 8 occupied. At a readout, the receiver opens **one** edge between adjacent sites, including the wraparound edge. Choose uniformly among edges with both endpoints occupied in the current receiver. If there are none, choose uniformly among all 16 edges. The rule reads only current occupancy plus a random tie draw.

After selection, the original donor pattern returns. The receiver earns one token if both selected endpoints are active in that pattern, otherwise zero. Keep even the two possible alternating donors with no rewarding edge. Readouts use separate copies and never feed back into the dynamics.

The **primary outcome** per seed and arm is the expected tokens from one action at **lag 512**. Average exactly over the eligible tie choices to remove tie noise. Also draw and record a single action and its realized binary reward as a descriptive check. The set of eligible edges must be chosen without consulting the donor. Counting matching sites alone cannot score this task.

## Inputs, pairing and controls

Use the original [HERITAGE](../../liminal-genesis-information-heritage/model.py) occupancy, direct signal, shuffled signal and 512 drive proposals at strength 90. For each seed use the same donor, initial receiver, shuffled order and random streams across comparable conditions. The shuffled input permutes the signal during drive, leaving the true future target unchanged.

After drive removal, use the local [RETENTION](../../liminal-genesis-information-retention/model.py) rule with loss 0 and noise 10. Accept a proposed unlike exchange with probability 1 when it preserves or increases occupied bonds and 0.1 otherwise. No donor values are used during the wait.

| Condition | Drive | After drive | Role |
| --- | --- | --- | --- |
| Local | Direct | Local rule | Candidate |
| Shuffled | Shuffled | Local rule | Primary signal control |
| Matched | Direct | At every accepted local move, swap a uniformly selected unlike adjacent pair in this control's own state. Otherwise wait. | Primary mobility control |
| Matched shuffled | Shuffled | Match the shuffled arm's accepted move schedule in the same way. | Descriptive interaction check |
| Uniform | None needed | Choose one edge uniformly, ignoring state. Expected reward equals the donor's occupied edge count divided by 16. | Primary blind control |

The matched arms start at their counterpart's exact post-drive state. Match every move time and cumulative count, including through the primary lag. Their edge selection is independent of bond gain, conditioned on an actual swap. Synchronizing move times can transmit timing information. It does not equate spatial paths, stationary distributions or physical energy.

## Fixed evaluation

- Two fresh disjoint seed blocks, **6,000,000–6,004,095** and **7,000,000–7,004,095** inclusive. Each has 4,096 paired seeds. Include every seed without early stopping.
- Use Python's `random.Random` with integer seeds. HERITAGE offsets 0, 100000, 200000 and 300000 generate donor, initial receiver, shuffle and drive. Offset 400000 provides common post-drive edge and acceptance draws. Offsets 500000 and 600000 provide one common matched-edge rank per tick and one common action rank per readout, respectively. Draw ranks uniformly in [0, 720720) and split the ordered candidates into equal-sized rank intervals. 720720 is divisible by 1 through 16.
- Record lags 0, 32, 128, **512** and 2048 from a single trajectory per seed and evolving condition. Lags other than 512, single-draw payoffs, movement counts and the difference of the two direct-minus-shuffled contrasts are descriptive. No tuning on evaluation seeds.
- The independent unit is one paired seed. For each primary control compute the within-seed expected reward difference, local minus control, in each block. Let d be its mean, s its sample standard deviation and n = 4096. Use the approximate one-sided lower bound d − Φ⁻¹(1 − 0.05/6) × s / √n. The six planned comparisons share a Bonferroni error budget. Report unrounded decisions and present differences in percentage points.
- **Pass only if all six lower bounds exceed zero and every mean difference is at least 0.01** (one extra expected token per 100 actions). Failure in either block against any primary control means insufficient evidence by this rule. Other lags cannot rescue a failure. Any movement mismatch or violation of conservation invalidates the run.
- A changed target is a critical limitation. With an independent uniformly redrawn eight-site donor, any single edge chosen before its return has expected payoff (8/16) × (7/15) = 7/30. The protocol cannot demonstrate learning, general-purpose memory or biological inheritance.

## Reproducibility

Publish the deterministic code, per-block summaries, checksums of the generated rows and summary, tests of the blind policy and controls, and a CI reproduction. Keep this protocol fixed. Record deviations in the results note. Use a new protocol and new seeds for changes to the decision rule.
