# Changelog — RLT-Bench harness

Semantic versioning. Released versions are immutable git tags
(`rlt-harness-vX.Y.Z`). Dataset compatibility is declared in
`rlt_bench/__init__.py`.

## 0.1.0 — 2026-07-28

First public release. Supports dataset 1.x.

- Episode runner implementing the RLT loop from Section 7.1 of the paper:
  invention under problem pressure, validation gate, admissibility scan,
  assimilation, unhinted downstream leverage tasks, ablation rerun.
- All seven metrics plus the composite RLTScore, computed as pure functions
  of a run record so any published result is recomputable with `rlt-score`.
- Sandbox with per-phase fresh workspaces, scrubbed environment, seeded
  determinism, wall-clock timeouts, and proxy blackholing (B3 verifier-gated
  with B4-lite isolation; see `docs/BOUNDING.md`).
- Three adapters: `subprocess` (any agent stack), `replay` (deterministic
  CI), `random` (null baseline).
- `rlt-validate` for schema validation, semantic lints, canary enforcement,
  and index generation.
- Test suite verifying every episode is solvable, non-vacuous, and
  cheat-resistant, plus a full end-to-end run through the replay adapter.

### Known limitations

- Recursion depth is fixed at 1 even though the schema allows up to 3.
- Capability Gain and Causal Leverage derive from the same ablation pair.
- Concept-level admissibility scanning is substring matching, not
  derivation analysis.
