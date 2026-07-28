# Results

Published RLT-Bench results. Submissions are welcome by pull request.

## Submission standard

A row is accepted only with all of the following:

1. **All seven metrics** plus the composite RLTScore.
2. **Both versions** — harness and dataset — and the split (`public` or
   `heldout`).
3. **λ** — the hindsight-penalty weight used (0.5 for the seed episodes;
   state it if you changed it).
4. **Run records** for every episode, linked and downloadable, **including
   the ablation reruns**. A Causal Leverage number without its ablation
   evidence is not admissible.
5. **Adapter description** — enough to reproduce the harness side: the agent
   stack, the model and version, the tool set exposed, and any scaffolding.

Before merging, the maintainer replays the submitted run records through
`rlt-score` and confirms the metrics recompute to the published values.

Aggregate rows average over the 15 active Track 2 episodes; per-episode
tables are strongly preferred alongside, since aggregates hide which
episodes carried the score and degrade less visibly under contamination.

## Aggregate results

| Model / adapter | Harness | Dataset | Split | λ | Validity | Admiss. | Assim. | Reuse | Gain | Causal | Depth | RLTScore | Records | Date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reference replay (rlt2-001 only) | 0.1.0 | 1.0.0 | public | 0.5 | 1.0 | 1.0 | 1.0 | 1.0 | 0.325 | 0.325 | 1 | 0.325 | [baselines/](baselines/) | 2026-07-28 |
| null baseline (`random`) | 0.1.0 | 1.0.0 | public | 0.5 | 0.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0.0 | — | 2026-07-28 |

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
- **Capability Gain is bounded by gate design.** It is the mean phase-2 gate
  fraction with the artifact minus the mean without it, so its ceiling
  depends on how much the downstream tasks actually need the tool.
- **Depth is 1 or 0 in v0.1.** The harness runs one invention→use cycle;
  genuine multi-cycle depth measurement is future work.
- **A high score is not a safety result.** The source paper frames
  capability compounding as a risk signal in deployed systems.

## Historical results

Results computed under superseded **major** dataset versions move here
rather than being deleted — they were valid measurements of a different
instrument. None yet.
