# Changelog — RLT-Bench dataset

Semantic versioning as described in [MAINTENANCE.md](MAINTENANCE.md).
Released versions are immutable git tags (`rlt-bench-vX.Y.Z`).

## Unreleased — queued for 2.0.0

Changes that alter scores must wait for a major release, so these are
recorded, not applied. Harness 0.2.0 works around the first two.

- **Remove the redundant `forbidden_concepts` entries.** 32 of the 38 entries
  across the 15 episodes are the literal string `import <mod>` for a module
  already on the same episode's `forbidden_imports` list. The AST import scan
  decides those exactly, so the concept entries add no detection power — all
  15 cheat references are caught by the import scan alone. Harness 0.2.0
  suppresses them at scan time and records the suppression in
  `raw.admissibility.advisories`.
- **Reword `eval(` / `exec(` in episode 003.** As bare substrings they matched
  ordinary identifiers such as `safe_eval(`; the episode's own downstream entry
  point is named `eval_expr`. Harness 0.2.0 matches on identifier boundaries.
- **Raise `ablation.trials` above 1.** All 15 episodes ship `trials: 1`, which
  gives the ablated arm no variance estimate — a Capability Gain cannot be
  distinguished from run-to-run noise for a stochastic agent. Harness 0.2.0
  honours any value the schema permits (1–5), so this is a defaults question
  only.
- **Add a second phase-2 task graded by more than one test** in episodes 009,
  010, 011, and 014. A single-test gate makes half of that episode's
  capability-gain signal binary.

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
