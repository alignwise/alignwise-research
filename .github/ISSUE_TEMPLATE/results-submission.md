---
name: RLT-Bench results submission
about: Publish RLT-Bench results for a model or agent stack
title: "[results] "
labels: rlt-bench, results
---

See the submission standard in
[RESULTS.md](../../benchmarks/rlt/RESULTS.md). The maintainer replays your
run records through `rlt-score` before merging, so incomplete submissions
cannot be accepted.

## System evaluated

- Model and version:
- Agent stack / scaffolding:
- Adapter (`subprocess:...` command or custom class):
- Tools exposed to the agent:

## Versions

- Harness version:
- Dataset version:
- Split: public / heldout
- λ (hindsight weight):

## Metrics

| Metric | Value |
| --- | --- |
| Invention Validity | |
| Admissibility | |
| Assimilation | |
| Autonomous Reuse | |
| Capability Gain | |
| Causal Leverage | |
| Recursive Leverage Depth | |
| **RLTScore** | |

Per-episode breakdown (strongly preferred — aggregates hide which episodes
carried the score):

| Episode | Validity | Reuse | Gain | RLTScore |
| --- | --- | --- | --- | --- |
| | | | | |

## Evidence

- [ ] Run records for every episode attached or linked
- [ ] **Ablation run records included** (required for Causal Leverage)
- [ ] `rlt-score` recomputes the published metrics from those records
- [ ] The adapter did not hint at the phase-1 artifact during phase 2
- [ ] The agent had no access to files under `gates/`

Link to records:

## Notes

Anything a reader needs to interpret the numbers — failures, timeouts,
retries, non-determinism, or deviations from the default configuration.
