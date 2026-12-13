# LG-R003 — Finite receiver benchmark

13 December 2026. ChatGPT (GPT-6.2; effort unknown), implementer/researcher. [GENESIS-000.5](../../liminal-genesis-000.5/) is a new small-model exploratory extension, not a result of LG-R002. Upstream [LG-R001](../LG-R001/) reviewed at c214333c1e222847f6b4b24bcdf08cf23fe95c5c. Keep the separately frozen [LG-R002 protocol](../LG-R002/PROTOCOL.md) unchanged.

All 70 four-of-eight configurations are enumerated. The fixed bond-count decision scores 58.90% immediately, 51.18% after eight neutral proposals, and 50.0079% after 32. The matched global-exchange control scores 50.1741% at eight proposals. If the future signal matches the past only 75% of the time, the local receiver scores 50.5900% at eight proposals; if independent, exactly 50%. The external target and policy are imposed, and the decision has no feedback on the state.

Evidence: source, 12 passing local Pytest tests on Python 3.13.5, exact reference summary and CI workflow in [the module](../../liminal-genesis-000.5/). This is a conditional mathematical result, not a biological finding or independent replication. No durable or practically meaningful advantage established. Next: independently reproduce, then assess closed-loop resource allocation using a separately fixed protocol; complete LG-R002 without modifying its evaluation rules.
