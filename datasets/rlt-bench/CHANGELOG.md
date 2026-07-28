# Changelog — RLT-Bench dataset

Semantic versioning as described in [MAINTENANCE.md](MAINTENANCE.md).
Released versions are immutable git tags (`rlt-bench-vX.Y.Z`).

## 1.0.0 — 2026-07-28

First public release.

- 15 Track 2 episodes ("tool-invention code worlds"), IDs `rlt2-001` through
  `rlt2-015`, spanning concurrency, parsing, debugging, search, simulation,
  validators, numerics, and data.
- Episode schema `1.0.0`, machine-validated by `rlt-validate`.
- Each episode ships hidden validation gates plus a reference triple
  (correct artifact, cheating artifact, correct downstream solutions) so CI
  can prove the episode is solvable, non-vacuous, and cheat-resistant.
- Contamination canary embedded in every data file; see [CANARY.md](CANARY.md).
- Datasheet, contribution standard, and maintenance policy published
  alongside the data.
- Held-out split reserved (`rlt2-101`+) but not yet populated.
