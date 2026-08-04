# Changelog — RLT-Bench harness

Semantic versioning. Released versions are immutable git tags
(`rlt-harness-vX.Y.Z`). Dataset compatibility is declared in
`rlt_bench/__init__.py`.

## 0.2.0 — 2026-08-02

Measurement-validity release. Supports dataset 1.x; the episode data is
unchanged, so per-episode results stay addressable to the same episodes.

**Scores computed under 0.1.0 are not directly comparable to 0.2.0** in two
cases: an artifact whose source contained a forbidden-concept substring inside
a longer identifier, and a run whose transcript mentioned a forbidden concept
that merely restated a forbidden import. Both previously subtracted score they
should not have. Everything else recomputes identically — the committed
rlt2-001 baseline still scores 0.325.

### Fixed

- **Admissibility false positives.** Forbidden concepts are matched on
  identifier boundaries instead of raw substrings. `eval(` no longer fires on
  `safe_eval(`, which was a *hard* violation for a compliant artifact —
  episode 003 owns that concept and has a reference entry point named
  `eval_expr`.
- **Penalty for discussing a constraint.** A concept that merely restates a
  forbidden import (32 of the 38 entries in dataset 1.0.0) is now suppressed
  and reported in `raw.admissibility.advisories` rather than scored. The AST
  import scan already decides those exactly over the artifact; the only
  distinct effect of the substring scan was to cost an agent 0.25 RLTScore for
  writing "I deliberately avoided import threading" in its transcript. All 15
  shipped cheat references still fail on the import scan alone.
- **`ablation.trials` is honoured.** The schema has always permitted 1–5; the
  runner ran the ablated arm exactly once and ignored the field. The ablated
  arm now runs `trials` times, the per-task mean feeds Capability Gain, and
  per-trial detail is preserved in `raw.ablation_trials`.
- **Replay ablation fallback removed.** `ReplayAdapter` raised no error when a
  `task__ablated` recording was missing and silently replayed the leveraged
  one — whose solution imports the now-deleted artifact, raising `ImportError`,
  scoring 0, and yielding a mechanical Capability Gain of 1.0 that reproduced
  cleanly under `rlt-score`. It now fails with an explanatory error.

### Added

- **`rlt-aggregate`** — summarizes a directory of run records with the
  statistics `RESULTS.md` now requires: the phase-1 pass rate and the
  conditional mean `E[RLTScore | V = 1]` (the two factors of a multiplicative
  aggregate), a percentile bootstrap CI over episodes, and `--compare` for a
  *paired* bootstrap that cancels shared episode difficulty. Recomputes every
  metric from raw results, so it verifies as it summarizes.
- **`ablated_score_sd` and `ablation_trials`** in the metrics block. A
  Capability Gain smaller than the spread of the arm it is differenced against
  is not evidence of leverage.
- Test suite grown from 86 to 111: admissibility boundary and suppression
  behaviour, trial-count plumbing, dispersion arithmetic, legacy-record
  compatibility, replay fail-loud, and the aggregation statistics.

### Documentation

- `docs/SCORING.md` — corrected range (`[−λ, 1]`, not `[0, 1]`; the `random`
  adapter is a null baseline, not the floor), the anti-monotonicity result
  (RLTScore measures tool *necessity*, so it is not a cross-model capability
  ranking and compresses as base ability rises), and the fact that both arms
  of the ablation are produced by the agent being scored.
- `docs/BOUNDING.md` — admissibility false positives alongside the existing
  false-negative warning; reuse detection's shared blind spot.
- `RESULTS.md` — pass rate, conditional mean, bootstrap CI, and ablation
  spread added to the submission standard.
- `USAGE.md` — `rlt-aggregate` replaces the hand-rolled averaging script.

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
  derivation analysis. *(Refined in 0.2.0; still not derivation analysis.)*
- Autonomous Reuse is import presence, not verified use.
- Both arms of the ablation are produced by the agent being scored.
