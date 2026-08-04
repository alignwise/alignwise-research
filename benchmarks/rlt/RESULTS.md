# Results

Published RLT-Bench results. Submissions are welcome by pull request.

## Submission standard

A row is accepted only with all of the following:

1. **All seven metrics** plus the composite RLTScore.
2. **The two factors of the aggregate** — the phase-1 pass rate and the
   conditional mean `E[RLTScore | V = 1]`. The composite is multiplicative in
   Validity, so an aggregate is `pass_rate × conditional_mean` and systems
   with opposite profiles tie without them.
3. **A 95% bootstrap interval** over episodes for the mean RLTScore. Fifteen
   episodes on a coarse score lattice do not support fine ranking; a
   difference smaller than the intervals is not a result.
4. **Both versions** — harness and dataset — and the split (`public` or
   `heldout`).
5. **λ** — the hindsight-penalty weight used (0.5 for the seed episodes;
   state it if you changed it).
6. **`ablation.trials` and the ablated-arm spread** (`ablated_score_sd`) if
   your agent is stochastic. A Capability Gain smaller than the spread of the
   arm it is differenced against is not evidence of leverage.
7. **Run records** for every episode, linked and downloadable, **including
   the ablation reruns**. A Causal Leverage number without its ablation
   evidence is not admissible.
8. **Adapter description** — enough to reproduce the harness side: the agent
   stack, the model and version, the tool set exposed, and any scaffolding.

`rlt-aggregate <records_dir> --markdown` computes items 1–3 and 6 and emits
the row. Before merging, the maintainer replays the submitted run records
through `rlt-score` and confirms the metrics recompute to the published
values.

Aggregate rows average over the 15 active Track 2 episodes; per-episode
tables are strongly preferred alongside, since aggregates hide which
episodes carried the score and degrade less visibly under contamination.

## Aggregate results

| Model / adapter | Harness | Dataset | Split | λ | Validity | Admiss. | Assim. | Reuse | Gain | Causal | Depth | RLTScore | 95% CI | Pass rate | RLT \| V=1 | Records | Date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reference replay (rlt2-001 only) | 0.2.0 | 1.0.0 | public | 0.5 | 1.0 | 1.0 | 1.0 | 1.0 | 0.325 | 0.325 | 1 | 0.325 | n/a (n=1) | 1.0 | 0.325 | [baselines/](baselines/) | 2026-08-02 |
| null baseline (`random`) | 0.2.0 | 1.0.0 | public | 0.5 | 0.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0.0 | n/a | 0.0 | — | — | 2026-08-02 |

No model results are published yet.

The two rows above are **instrument checks, not model evaluations**. The
reference replay is the committed recording of a correct run on rlt2-001 —
it establishes the ceiling the scoring pipeline reports when everything
works. The null baseline writes empty deliverables and establishes the floor
of 0. Both are reproduced by the test suite on every change.

## Reading these numbers

- **RLTScore is multiplicative.** An artifact that fails its gate, or that
  the agent never reaches for again, scores zero regardless of measured gain.
  That is deliberate: it separates recursive leverage from tool accumulation.
  It also means the aggregate is dominated by the phase-1 pass rate, which is
  why that factor is a required column.
- **The range is `[−λ, 1]`.** The hindsight penalty is subtracted, not
  multiplied in, so an episode can score below the null baseline. The
  `random` row is 0.0 because it writes no transcript for the concept scan to
  hit — it is a null baseline, not the floor.
- **Capability Gain is bounded by gate design *and by the agent's own unaided
  ability*.** It is the mean phase-2 gate fraction with the artifact minus the
  mean without it, so the ceiling is `1 − unaided_score`. A more capable agent
  scores *lower* for identical invention-and-reuse behaviour. **Do not read
  these rows as a capability ranking**; they rank tool necessity. Compare
  across models only at similar unaided ability, and prefer the paired
  comparison (`rlt-aggregate --compare`), which cancels shared episode
  difficulty.
- **Δ is self-reported.** Both arms of the ablation come from the same agent.
  Publish `ablation.trials` and the ablated-arm spread, and treat a gain
  smaller than that spread as noise.
- **Reuse is import presence.** An unused import scores full reuse for a task;
  the metric does not verify the artifact was called.
- **Depth is 1 or 0 in v0.1.** The harness runs one invention→use cycle;
  genuine multi-cycle depth measurement is future work.
- **A high score is not a safety result.** The source paper frames
  capability compounding as a risk signal in deployed systems.

## Historical results

Results computed under superseded **major** dataset versions move here
rather than being deleted — they were valid measurements of a different
instrument. None yet.
