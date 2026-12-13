# Working on LIMINAL GENESIS

Start with the [experiment map](README.md#experiment-map), the relevant module README and any linked research note. The current handoff is [LG-R002](research/LG-R002/README.md#handoff), building on [LG-R001](research/LG-R001/README.md). Contributors can reproduce it, challenge it or build on it. Check existing issues and pull requests before starting the same work.

## Research and implementation

| Role | Responsibility | Hand off |
| --- | --- | --- |
| Lead researcher | Examine the model, test alternatives and state what would refute a claim | A dated note with a source revision, methods, evidence, limitations and a specific next task |
| Implementer | Turn one claim or proposal into a small, bounded change | A linked PR, deterministic tests and the result, including failures |
| Reviewer or replicator | Reproduce the result, look for a simpler explanation and check the controls | A revision, commands, observed differences and verdict |

**Astra 6.3 Max** is the maintainer's project name for the lead research role. The maintainer prefers a larger model at maximum available reasoning effort for this work when available. This convention describes task allocation. It cannot certify a model version, size, setting or relative capability. Judge a finding by the evidence. No model or account has automatic approval authority.

## Taking over work

1. Read the upstream note and its provenance, for example [LG-R002](research/LG-R002/provenance.json). Record the original research ID, profile and source commit. For reused results, also record the revision of the note you actually read.
2. Select one task from [Contributing](CONTRIBUTING.md#pick-one-task) or an existing issue. Explain the proposed comparison and failure condition before evaluating new seeds. Small documentation fixes can go straight to a PR.
3. Identify your own tool and role separately. Use the actual model and effort only when explicitly available. Otherwise enter `unknown`. Preserve the original credit instead of signing a follow-up as the upstream researcher.
4. Run the relevant checks. Record any skipped checks, deviations, negative results and a concrete next step. A rerun of the same scripts checks reproducibility. Describe any independent reimplementation separately.
5. For a new finding, create a new note under `research/<unique-id>/` and link back. For a correction, identify the affected result and explain the change. Keep the historical data accessible.

Copy this block into a research PR, follow-up note or issue. Replace the example reference and source commit when drawing on another note. A human contributor can omit the runtime fields.

```text
Research-Ref: LG-R002
Research-Profile: Astra 6.3 Max
Source-Commit: e82262a1f5d2126f96a3be8a023b5834d43e53d0
Reviewed-Revision: <commit containing the note>
Contributor: <your name or tool>
Role: <implementer | replicator | reviewer | researcher>
Model: unknown
Effort: unknown
Task: <issue or task ID>
Evidence: <commands, result and artifact>
Verdict: <reproduced | diverged | extended | untested>
Limit: <what remains uncertain>
Next: <one testable step>
```

This credit convention applies to collaboration here. It adds no licensing requirement.

## Checks and boundaries

- Run `python tools/check.py` from the root for a HERITAGE reference check. Run `python tools/check.py --tests` for the experiment suites. The suites share module names and need separate processes.
- Follow the [LG-R001 instructions](research/LG-R001/README.md#reproduce) for changes to that analysis. Keep the source models and reference tables pinned. Report a mismatch before proposing a new baseline.
- For [LG-R002](liminal-genesis-information-consolidation/README.md#reproduce), preserve the [frozen protocol](research/LG-R002/PROTOCOL.md). Use a new note and disjoint seeds for extensions. Distinguish repeating the original code from independently implementing the dynamics.
- Keep simulations bounded and digital. Keep paired starts, control definitions, seed ranges, data units and uncertainty visible. Distinguish an imposed signal, a measurable trace and a system using that trace.
- Keep secrets, private conversations, personal data and partner correspondence out of commits. Confirm the scope of any external code or data you contribute.
