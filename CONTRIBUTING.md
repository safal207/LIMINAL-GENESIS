# Contribute to LIMINAL GENESIS

Start with `python tools/check.py` from the repository root. No package installation is needed for this first check. On systems with only `python3`, use that command throughout. The [quick start](README.md#quick-start) shows the expected output.

## Pick one task

Search [issues](https://github.com/safal207/LIMINAL-GENESIS/issues) and [pull requests](https://github.com/safal207/LIMINAL-GENESIS/pulls) for the task ID. Join the existing discussion or open one using the link in the table. Small corrections can go directly to a PR.

| Task | What to do | What to submit |
| --- | --- | --- |
| [FIRST-RUN](https://github.com/safal207/LIMINAL-GENESIS/issues/new?template=reproduction.yml&title=%5BFIRST-RUN%5D%20HERITAGE) · beginner | Run the quick start on a fresh checkout. | Commit SHA, OS, Python version, both hash results and any confusing step. |
| [R001-CHECK](https://github.com/safal207/LIMINAL-GENESIS/issues/new?template=reproduction.yml&title=%5BR001-CHECK%5D%20Tables) · replication | Follow [LG-R001](research/LG-R001/README.md#reproduce) on Python 3.12. | Report all six comparisons, including the first differing cell if a check fails. |
| [R001-DECAY](https://github.com/safal207/LIMINAL-GENESIS/issues/new?template=research.yml&title=%5BR001-DECAY%5D%20One-step%20check) · Python | Enumerate all 16 possible edge choices independently for a fixed state. Check the [recurrence](research/LG-R001/README.md) at every site. | A deterministic test covering a wraparound edge and adjacent equal bits. Show that an incorrect coefficient fails. |
| [R002-REPLAY](https://github.com/safal207/LIMINAL-GENESIS/issues/new?template=reproduction.yml&title=%5BR002-REPLAY%5D%20Consolidation) · replication | Follow [the CONSOLIDATION instructions](liminal-genesis-information-consolidation/README.md#reproduce) or independently implement the dynamics. | State which path you took. Include both hashes for a rerun or describe the first differing transition in a separate implementation. |
| [R002-TRANSFER](https://github.com/safal207/LIMINAL-GENESIS/issues/new?template=research.yml&title=%5BR002-TRANSFER%5D%20Changing%20targets) · study design | Challenge the recurring-target assumption in [LG-R002](research/LG-R002/). | Before new evaluation, propose a second action, a schedule of target changes, controls preserving adjacent-pair counts, disjoint seeds and a rejection rule. |

## Run the tests

Use a virtual environment to keep dependencies local. From the repository root on Linux or macOS, run

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install "pytest>=8,<10"
python tools/check.py --tests
```

On Windows use `py -3.12 -m venv .venv` and `.venv\Scripts\Activate.ps1` in PowerShell, then run the same pip and check commands. If activation is unavailable, run `.venv\Scripts\python.exe` in place of `python`.

The runner starts a fresh process for each experiment because projects reuse names such as `model` and `genesis`. For one experiment, enter its folder and run `python -m pytest -q`. Check the verification scripts with `python -m unittest discover -b -s tools`. When changing research code, also reproduce the relevant study using the [LG-R001](research/LG-R001/README.md#reproduce) or [LG-R002](liminal-genesis-information-consolidation/README.md#reproduce) instructions.

## Submit a change

1. Fork the repository, create a branch from current `main` and record `git rev-parse HEAD`. Link the task or issue.
2. Keep the change focused. Preserve earlier experiments, seeds and baselines. For a changed measurement, give the old and new results and explain why they differ. Add deterministic tests for new behavior.
3. For experimental work, report the sample unit, control, shared seeds, metric, uncertainty, limitations and negative results. Distinguish planned tests from exploratory follow-ups. Keep raw generated files outside the commit unless their inclusion is justified.
4. Push your branch and open a PR. Include commands, results and any skipped checks. For AI-assisted work, record the upstream note and your own contribution using [AGENTS.md](AGENTS.md). Reviewers can reproduce or challenge any result.
5. Check [GitHub Actions](https://github.com/safal207/LIMINAL-GENESIS/actions). An unexpected mismatch is useful evidence. Share the smallest failing case and keep the original reference available for comparison.

Keep contributions computational and bounded. Avoid biological experimentation, interventions on people and uncontrolled real-world autonomy. Share only material you are entitled to contribute. Intentional contributions for inclusion are covered by section 5 of the [Apache License 2.0](LICENSE), subject to its exceptions. Flag any separate terms before submission. Remove personal data, credentials and confidential material from logs.

## For partners

[Open a public proposal](https://github.com/safal207/LIMINAL-GENESIS/issues/new?template=research.yml) with the relevant stage, question, proposed contribution and how both sides could verify the outcome. Examples include an independently written replication, statistical review of paired controls, comparison with a published digital benchmark, or compute support. Keep confidential terms out of public issues.

When referring to a finding, use [the citation metadata](CITATION.cff) and include the module or research ID, the full commit SHA and a link to that revision. See the [Apache 2.0 partner guide](docs/licensing.md) before integration. No affiliation, funding or endorsement is assumed.
