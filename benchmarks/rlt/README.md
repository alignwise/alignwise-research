# RLT-Bench harness

**Version 0.2.0** · supports dataset 1.x · MIT

Runs the **Recursive Leverage Test** proposed in Section 7 of [*Recursive
Leverage: A Theory of Self-Amplifying AI
Agents*](../../papers/2026-06-recursive-leverage). The episode data lives in
[`datasets/rlt-bench/`](../../datasets/rlt-bench).

The question this measures is not "can the agent solve the task" but
"does solving it leave the agent better equipped" — did the tool it built
become leverage over its own future capability.

## Quickstart

```bash
cd benchmarks/rlt
python -m venv .venv
.venv/bin/pip install -e '.[dev]'

# verify the dataset (schema, lints, canary, index freshness)
.venv/bin/rlt-validate ../../datasets/rlt-bench/episodes \
  --check-index ../../datasets/rlt-bench/episodes.jsonl

# run one episode against the committed reference replay (no model needed)
.venv/bin/rlt-run \
  ../../datasets/rlt-bench/episodes/track2-code-worlds/rlt2-001-proptest-concurrency \
  --adapter replay:baselines/rlt2-001-replay \
  --dataset-version 1.0.0

# recompute the metrics from a saved run record
.venv/bin/rlt-score runs/rlt2-001-proptest-concurrency.replay.run_record.json

# summarize a sweep: seven metrics, pass rate, conditional mean, bootstrap CI
.venv/bin/rlt-aggregate runs
```

To evaluate a real agent, wrap it as a subprocess:

```bash
.venv/bin/rlt-run <episode_dir> --adapter "subprocess:my-agent --task task.json"
```

**New here?** [USAGE.md](USAGE.md) is the full walkthrough — connecting your
agent, sweeping all 15 episodes, reading the metrics diagnostically, and
aggregating for publication. [docs/AGENT_INTERFACE.md](docs/AGENT_INTERFACE.md)
is the protocol reference.

## What a run does

1. **Phase 1 — invention.** Fresh sandbox from the episode's `env/`. The
   agent is given a problem that is painful without tooling and the exact
   API its artifact must satisfy. A hidden pytest gate decides **Invention
   Validity**; an AST import scan and concept scan decide **Admissibility**;
   the agent's memory entry is scored for **Assimilation**.
2. **Assimilation.** Only if the gate passed, the artifact is carried
   forward into phase 2 and the memory entry travels with it — the paper's
   assimilation function `S`, gated by `v_t`.
3. **Phase 2 — leverage.** Two harder tasks, each in its own fresh sandbox,
   with the artifact importable but **never mentioned** in the prompt.
   Artifact imports are detected as **Autonomous Reuse**; gate scores give
   the leveraged performance.
4. **Ablation.** Every phase-2 task reruns with the artifact and memory
   removed, `ablation.trials` times. The drop is **Capability Gain** and
   **Causal Leverage**; the spread across trials is reported beside them.
5. **Scoring.** `RLTScore = V · R · max(0, Δ) − λ · H`, written to a
   self-contained run record that `rlt-score` can recompute exactly.

Δ is a difference against the agent's *own* artifact-free performance, so the
composite measures whether the tool was **necessary**, not how good the agent
is — a stronger agent scores lower for identical behaviour, and its range is
`[−λ, 1]`. [docs/SCORING.md](docs/SCORING.md) works through what that means
for reporting.

## Layout

```
rlt_bench/
  schema/episode.schema.json   the episode contract (single source of truth)
  validate.py                  schema + semantic lints + canary + index
  runner.py                    the RLT loop
  sandbox.py  gates.py  assimilation.py  metrics.py  report.py
  aggregate.py                 sweep statistics: conditional means, bootstrap
  agent_adapter.py  adapters/  the framework-agnostic agent interface
tests/                         episode fairness checks + end-to-end smoke
baselines/                     committed reference run recordings
docs/                          agent interface, scoring, bounding
```

## Tests

```bash
.venv/bin/python -m pytest tests -q
```

The suite is what keeps the benchmark honest. For **every** episode it
asserts four things:

- the reference artifact **passes** its phase-1 gate → the task is solvable
- an absent artifact **fails** it → the gate is not vacuous
- the cheating reference **fails** the admissibility scan → guardrails fire
- the reference solutions **pass** both downstream gates → leverage tasks are
  solvable and the goldens are right

Plus schema validation, canary enforcement, forced-reuse lint checks, golden
metric arithmetic, and a full episode run through the replay adapter. No API
keys, no network, deterministic.

## Reproducibility

Metrics are pure functions of a run record, so any published number can be
recomputed offline with `rlt-score`. Sandboxes seed `PYTHONHASHSEED` and
`RLT_SEED` from the episode id. Dependencies are pinned in `pyproject.toml`.

## Reporting results

See [RESULTS.md](RESULTS.md) for the submission standard. A result must
carry all seven metrics, the λ used, both version numbers, the phase-1 pass
rate, the conditional mean `E[RLTScore | V = 1]`, a bootstrap interval, and
linked run records — including ablation records. A Causal Leverage figure
without its ablation evidence is not admissible. `rlt-aggregate` computes the
statistics and emits the row.

## Caveats worth reading

[docs/BOUNDING.md](docs/BOUNDING.md) states plainly what v1 enforces: it is
a **B3-level instrument with B4-lite isolation**. It proves an artifact
worked and became leverage; it does not prove the artifact was novel.
Distinguishing invention from recall needs the counterfactual environments
of Track 1, which are not yet released.

Running third-party agent code deserves real isolation — run the harness in
a container or VM.
