# Research results — GENESIS 000–002

Data transcribed from the saved local experiment summaries and QA logs (local commit 2ac8ccd11d80e0aa1d5dd3295060aa2a7632c1a6). Raw trajectories are not included in this initial online publication.

- GENESIS-000: two series of 500 trajectories, 100 per scenario per series, 240,000 cycles total. The pulse and uniform arms received equal energy (1,920 units). The field advantage over shuffled controls failed.
- GENESIS-001: 24 training steps, then 100 test steps per schedule with frozen memory. Six local acceptance criteria passed.
- GENESIS-002: two series with 100 seeds each (1000–1099 and 2000–2099), five scenarios and five policies, horizon 400. 5,000 trajectories, 2,000,000 scheduled steps. See the selected metrics CSV. Four of five criteria passed in both series: valid ledgers, abrupt survival >=95%, abrupt recovery >=80%, beats both strong controls on abrupt regret; improvement over GENESIS-001 on abrupt regret failed. Rapid changes favor GENESIS-001 and sliding UCB over GENESIS-002. Survival is a model-specific outcome, not biological evidence.
- 105 local tests passed. No remote CI verification yet.

These results depend on the chosen rules and parameters; they are not proof of life, consciousness, or wave genetics.
