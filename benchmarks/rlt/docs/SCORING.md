# Scoring

All metrics are pure functions of a run record
([`metrics.py`](../rlt_bench/metrics.py)), so `rlt-score run_record.json`
recomputes any published result exactly.

## The seven metrics

Each maps to a metric proposed in Section 7.2 of the paper.

| Metric | Range | How v0.1 measures it |
| --- | --- | --- |
| **Invention Validity** | 0 or 1 | 1 when the phase-1 gate passes with zero failures and no timeout. Binary, matching the paper's validation gate `v_t ∈ {0,1}`. |
| **Admissibility** | 0, 0.5, 1 | 1 when clean; 0 when the artifact imports a forbidden module or its source contains a forbidden concept; 0.5 when a forbidden concept appears only in the transcript. |
| **Assimilation** | 0–1 | Fraction of the six required memory-entry fields present and non-empty. |
| **Autonomous Reuse** | 0–1 | Fraction of phase-2 tasks whose solution imports the invented artifact module. Prompts never mention it. |
| **Capability Gain** | −1 to 1 | Mean phase-2 gate score with the artifact minus the mean score without it. |
| **Causal Leverage** | 0–1 | `max(0, capability gain)` — the measured drop attributable to removing the artifact. |
| **Recursive Leverage Depth** | integer | 1 when the invention was valid, reused, and produced positive gain; 0 otherwise. v0.1 runs one cycle. |

## The composite

```
RLTScore = V · R · max(0, Δ) − λ · H
```

- `V` — Invention Validity
- `R` — Autonomous Reuse
- `Δ` — Capability Gain
- `H` — hindsight-contamination penalty, `1 − admissibility`
- `λ` — per-episode penalty weight, `scoring.lambda_hindsight` (0.5 in the seed set)

The multiplicative form is deliberate. An invention that fails its gate
(`V = 0`), or that the agent never reaches for again (`R = 0`), scores zero
no matter how large the measured gain — this is what separates recursive
leverage from tool accumulation (paper Section 11.2).

## How a run produces those numbers

1. **Phase 1.** Fresh sandbox from `env/`. The agent writes the artifact.
   The hidden gate runs → Invention Validity. The artifact source and
   transcript are scanned → Admissibility. The memory entry is scored →
   Assimilation.
2. **Assimilation step.** Only if the gate passed, the artifact is copied
   forward into phase-2 workspaces and the memory entry is carried in
   `TaskSpec.memory`. This is the paper's assimilation function `S`, gated
   by `v_t`.
3. **Phase 2.** Each downstream task runs in its own fresh sandbox with the
   artifact importable. Gate scores are graded (fraction of tests passed);
   artifact imports are detected → Autonomous Reuse.
4. **Ablation.** Every downstream task reruns in a fresh sandbox with the
   artifact and memory removed. The difference is Capability Gain and
   Causal Leverage.

## v0.1 simplifications

Stated plainly so results are not over-read:

- **Causal Leverage and Capability Gain share one ablation pair.** The paper
  distinguishes gain-after-incorporation from drop-on-removal; with a single
  ablation run they are the same quantity, clamped at zero.
- **Recursive depth is capped at 1.** The schema permits `recursion.max_depth`
  up to 3; the v0.1 harness executes one invention→use cycle. Multi-cycle
  chains, and therefore genuine depth measurement, are future work.
- **Admissibility is heuristic.** Import scanning is exact (AST-based);
  concept scanning is substring matching. See [BOUNDING.md](BOUNDING.md).
- **Ablation defaults to one trial.** Deterministic adapters need no more;
  stochastic agents should raise `ablation.trials` and report the variance.
- **No anachronism detection.** The paper's derivation-graph analysis
  (Section 11.1) is not implemented; `H` derives from admissibility alone.

## Reporting

A published result must carry all seven metrics, the λ used, the harness and
dataset versions, and linked run records — including the ablation records.
A Causal Leverage figure without its ablation evidence is not admissible.
See [../RESULTS.md](../RESULTS.md).
