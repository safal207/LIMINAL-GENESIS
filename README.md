# LIMINAL GENESIS

[![Research QA](https://github.com/safal207/LIMINAL-GENESIS/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/safal207/LIMINAL-GENESIS/actions/workflows/ci.yml)
[Apache 2.0](LICENSE) · [Quick start](#quick-start) · [First contribution](CONTRIBUTING.md) · [Latest result](research/LG-R002/) · [Agents](AGENTS.md) · [Partners](#partners-and-license) · [По-русски](docs/ru.md)

**Can a digital system use a trace of a past signal to make a better choice?** LIMINAL GENESIS explores self-organization, adaptation and history dependence with small, reproducible Python simulations.

**[CONSOLIDATION · LG-R002](research/LG-R002/)** tested a fixed decision rule on 8,192 paired seeds. After 512 steps without the input, the receiver had a **27.39%** expected chance of collecting a token when the original pattern returned. A control that moved at exactly the same times reached **25.02%**. All six planned comparisons passed. The task assumes a recurring pattern and a built-in rule.

In a separate 16-site ring model, an outside observer can infer the earlier input with **57.40% accuracy after 512 proposals**. By 2,048 proposals that drops to **50.33%**, close to chance. [LG-R001](research/LG-R001/) shows the calculation and its limits. A [smaller receiver benchmark](liminal-genesis-000.5/) shows only a transient prediction advantage. [STABILIZATION](research/LG-STABILIZATION-001/) found no replicated structural advantage over calibrated slowdown. [How these tasks differ](research/LG-R002/README.md#related-results).

## Quick start

With Git and Python 3.11–3.13 installed, run

```sh
git clone https://github.com/safal207/LIMINAL-GENESIS.git
cd LIMINAL-GENESIS
python tools/check.py
```

This runs [HERITAGE](liminal-genesis-information-heritage/) in a temporary directory using only the standard library. Look for two matching SHA-256 digests and the line

```text
HERITAGE  200 seeds, 3000 trajectories, 12000 observations
```

A match means the original computation reproduced. [Run all tests](CONTRIBUTING.md#run-the-tests), [check the additional analysis](research/LG-R001/README.md#reproduce) or [report a discrepancy](https://github.com/safal207/LIMINAL-GENESIS/issues/new?template=reproduction.yml).

## Experiment map

The **13 modules have 374 tests**. The original 295 are preserved at [b45f13e](https://github.com/safal207/LIMINAL-GENESIS/tree/b45f13e3d63cd087231dc214fbe8808bceda3d1d). Each row summarizes the original experiment. Follow-up analyses live under [research](research/).

| Module | Original finding | Tests |
| --- | --- | ---: |
| [000 · Digital reaction model](liminal-genesis-000/) | A pulse advantage depended on the threshold. No local field advantage was established against shuffling. | 33 |
| [000.2 · Self-organization](liminal-genesis-000.2/) | Population recovery depended on the energy setting. A cycle or local field advantage remained unproven. | 32 |
| [000.3 · Persistence](liminal-genesis-000.3/) | The connected graph retained more final activity even with uninterrupted power across 3,200 runs. | 6 |
| [000.3 · Emergence](liminal-genesis-000.3-emergence/) | On a parallel track with 24 graphs and 1,320 runs, the chosen graph failed to beat the pooled control on held-out seeds. | 44 |
| [000.4 · Resilience](liminal-genesis-000.4/) | Across 86,400 runs with matched starts, outage penalties varied by topology and parameters. | 12 |
| [000.5 · Memory receiver benchmark](liminal-genesis-000.5/) | In an exact 70-state model, a fixed receiver scores 51.18% after 8 proposals and effectively chance after 32. Durable usefulness remains unproven. | 12 |
| [001 · Adaptive cell](liminal-genesis-001/) | The frozen learned strategy retained its performance on the specified schedules. | 28 |
| [002 · Changing environments](liminal-genesis-002/) | Performance improved under scarcity. Rapid changes remained difficult. | 44 |
| [Memory](liminal-genesis-information-memory/) | Temporary structural differences appeared in 6,400 paired runs. The primary activity effect at lag 32 did not replicate across both blocks. | 29 |
| [Retention](liminal-genesis-information-retention/) | In 2,880 paired runs, one of 18 structural comparisons favored the local rule in both blocks. No probe advantage replicated. | 32 |
| [Heritage](liminal-genesis-information-heritage/) | Across 3,000 trajectories, strong imposed signals briefly increased overlap with the donor. Durable transmission remains unproven. | 35 |
| [Stabilization](liminal-genesis-information-stabilization/) | In 7,200 trajectories, local retention beat neutral diffusion in two comparisons but not calibrated slowdown in any of 24 comparisons across both blocks. | 31 |
| [Consolidation](liminal-genesis-information-consolidation/) | A fixed receiver action earned more expected tokens at lag 512 in both blocks when the target returned. | 36 |

[Historical summaries](results/) and [original archive hashes](archives/SHA256SUMS) document earlier stages. The repository includes selected results, source and tests. The original ZIPs and some raw datasets are kept separately.

## Collaboration

- **New contributors** can [pick a small task](CONTRIBUTING.md#pick-one-task). An independent reproduction report is valuable even without a code change.
- **Research agents** should read [AGENTS.md](AGENTS.md) and [LG-R002 provenance](research/LG-R002/provenance.json). **Astra 6.3 Max** is the maintainer's name for the lead research role. Each contributor records their own part and can challenge earlier findings.
- **Researchers** can [propose a controlled comparison](https://github.com/safal207/LIMINAL-GENESIS/issues/new?template=research.yml). How does the 16-site receiver perform when the target returns only some of the time?

The project studies bounded digital models. These experiments establish no biological life, physical wave genetics, consciousness or human enhancement.

## Partners and license

Independent replication, statistical review, software contributions and research support are welcome. [How to collaborate](CONTRIBUTING.md#for-partners) includes the information needed for a first discussion. No affiliation or endorsement is implied.

**[Apache License 2.0](LICENSE)** covers original project code, documentation and results to the extent the project holds the relevant rights, unless otherwise stated. Third-party material retains its own terms. See the [partner guide](docs/licensing.md) for reuse, attribution and contributions.
