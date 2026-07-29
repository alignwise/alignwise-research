# Baselines

Committed reference recordings, used by CI and by anyone checking that their
installation reproduces published numbers.

## `rlt2-001-replay/`

A recorded correct run of episode `rlt2-001-proptest-concurrency`, in the
format the `replay` adapter consumes (see
[../docs/AGENT_INTERFACE.md](../docs/AGENT_INTERFACE.md)):

```
phase1/files/tools/racecheck.py          the invented artifact
phase1/memory.json                       the memory entry for assimilation
phase1/transcript.txt
task_account/files/solutions/...         downstream solutions that reuse it
task_maxreg/files/solutions/...
task_account__ablated/files/solutions/…  what the agent produces without it
task_maxreg__ablated/files/solutions/…
```

The `__ablated` recordings are what makes this a *leverage* baseline rather
than a smoke test: they are naive attempts that keep the racy
read-modify-write structure, so removing the artifact measurably hurts and
Causal Leverage is non-zero.

Reproduce it:

```bash
rlt-run ../../datasets/rlt-bench/episodes/track2-code-worlds/rlt2-001-proptest-concurrency \
  --adapter replay:baselines/rlt2-001-replay \
  --dataset-version 1.0.0
```

Expected: `RLTScore=0.325  V=1.0 R=1.0 gain=0.325 causal=0.325 depth=1`.

## `run-records/`

The run record produced by the command above, committed so `rlt-score` can
be checked against a known-good input:

```bash
rlt-score baselines/run-records/rlt2-001-proptest-concurrency.replay.run_record.json
```

This is an **instrument check, not a model evaluation** — the artifact and
solutions are hand-written references, not agent output. It establishes the
ceiling the scoring pipeline reports when every stage works.
