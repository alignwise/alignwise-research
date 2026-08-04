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

Two of the seven carry less independent information than the list suggests.
Causal Leverage equals Capability Gain whenever the composite is non-zero,
and Depth is a boolean recoding of the condition under which the composite is
positive. Assimilation does not enter the composite at all.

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

### The range is `[−λ, 1]`, not `[0, 1]`

The penalty is subtracted rather than multiplied in, so an episode can score
**below** the null baseline. At the seed set's λ = 0.5:

| Situation | V | R | Δ | H | RLTScore |
| --- | --- | --- | --- | --- | --- |
| Perfect run, unaided arm fails completely | 1 | 1 | 1.0 | 0 | **1.0** |
| Working, reused tool that was not *needed* | 1 | 1 | 0.0 | 0 | **0.0** |
| Gate failed; forbidden concept in transcript only | 0 | 0 | 0 | 0.5 | **−0.25** |
| Gate failed; forbidden concept in artifact source | 0 | 0 | 0 | 1.0 | **−0.5** |

The `random` adapter scores 0.0 only because it emits no transcript and no
source for the concept scan to hit. It is a *null* baseline, not the floor.
`rlt-aggregate` lists any episode that scored below zero.

### RLTScore is anti-monotone in unaided competence

Write `L` for the mean phase-2 gate fraction with the artifact and `A` for the
mean without it. For a clean run that reuses on every task, the composite is
just `L − A`, bounded above by `1 − A`. **The ceiling is set by how badly the
agent performs without its own tool.**

Two agents on one episode, both building a correct tool and both reusing it:

- Agent X would score 0.4 unaided → Δ = 0.6
- Agent Y would score 0.9 unaided → Δ = 0.1

Y is strictly more capable and demonstrates identical invention-and-reuse
behaviour, and scores six times lower. The committed rlt2-001 baseline shows
the same effect at smaller magnitude: the tool works and is used on both
tasks, but a naive artifact-free solution still passes 60% and 75% of the two
gates, so two-thirds of the available score is unreachable and the episode
scores 0.325.

This follows from the design — Section 11.2 demands that the tool make a
difference — but it has a hard reporting consequence:

> **RLTScores are comparable only between agents of similar unaided ability on
> these tasks.** The benchmark measures tool *necessity*, not tool
> *usefulness*. As base coding ability rises, `A` rises, and every score
> compresses toward zero without any change in leverage behaviour.

Do not build a cross-model leaderboard on the aggregate. Report per-episode,
and report the ablated arm (`ablated_score`) next to the gain so a reader can
see which term moved.

### The aggregate is dominated by the phase-1 pass rate

Because the composite is multiplicative and `V` is binary, every episode whose
phase-1 gate fails contributes exactly zero, and assimilation only carries
forward when the gate passed. An aggregate over 15 episodes therefore factors
as `pass_rate × E[RLTScore | V = 1]`, and two systems with opposite profiles
can tie: (p = 0.75, s = 0.2) and (p = 0.25, s = 0.6) both average 0.15.

`rlt-aggregate` publishes both factors separately, and `RESULTS.md` requires
them.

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
   artifact and memory removed, `ablation.trials` times. The per-task mean
   across trials is differenced against the leveraged arm to give Capability
   Gain and Causal Leverage; the spread across trials is reported as
   `ablated_score_sd`, and the per-trial detail is kept in
   `raw.ablation_trials`.

## The ablated arm is produced by the agent being scored

Both sides of the causal comparison come from the same adapter. Nothing in the
harness constrains the ablated arm to be a good-faith attempt, and Δ enters the
composite linearly, so **underperforming the ablated arm raises the score**.
Three consequences follow.

- **A single trial cannot separate leverage from noise.** With
  `ablation.trials = 1` there is no dispersion estimate at all. Raise it for
  any stochastic agent and check `ablated_score_sd`: a Capability Gain smaller
  than the spread of the arm it is differenced against is not evidence.
- **The benchmark is self-identifying.** Every `env/` file copied into the
  workspace carries the contamination canary, so an agent can determine it is
  inside RLT-Bench, and can plausibly infer which arm it is in from the absent
  `tools/` contents. Canary detectability and arm-blindness pull against each
  other; v1 chooses detectability.
- **Replay recordings must include the ablated arm.** The replay adapter
  refuses to fall back to the leveraged recording, because a solution that
  imports a deleted artifact raises `ImportError`, scores 0, and yields a
  mechanical Δ = 1.0 that reproduces cleanly under `rlt-score`.

Treat a published Δ as self-reported unless the ablated arm was produced under
conditions the scored system did not control.

## v0.1 simplifications

Stated plainly so results are not over-read:

- **Causal Leverage and Capability Gain share one ablation pair.** The paper
  distinguishes gain-after-incorporation from drop-on-removal; with a single
  ablation run they are the same quantity, clamped at zero.
- **Recursive depth is capped at 1.** The schema permits `recursion.max_depth`
  up to 3; the harness executes one invention→use cycle. Multi-cycle chains,
  and therefore genuine depth measurement, are future work.
- **Admissibility is heuristic.** Import scanning is exact (AST-based);
  concept scanning is identifier-boundary matching, and is not negation-aware.
  See [BOUNDING.md](BOUNDING.md).
- **Autonomous Reuse is import presence, not use.** A single unused `import`
  line sets it to 1 for that task; nothing checks the artifact is called or
  load-bearing for the tests that pass. Three of the dataset's own 30
  reference solutions use the artifact only inside a self-check block.
- **All 15 seed episodes ship `ablation.trials = 1`.** The harness honours any
  value the schema allows (1–5); the dataset default cannot change without a
  major dataset release.
- **No anachronism detection.** The paper's derivation-graph analysis
  (Section 11.1) is not implemented; `H` derives from admissibility alone.

## Reporting

A published result must carry all seven metrics, the λ used, the harness and
dataset versions, the phase-1 pass rate, the conditional mean
`E[RLTScore | V = 1]`, a bootstrap interval, and linked run records —
including the ablation records. A Causal Leverage figure without its ablation
evidence is not admissible. `rlt-aggregate` computes all of it; see
[../RESULTS.md](../RESULTS.md).
