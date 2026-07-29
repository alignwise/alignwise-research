---
name: RLT-Bench episode proposal
about: Propose a new episode for the RLT-Bench dataset
title: "[episode] "
labels: rlt-bench, episode
---

Read [CONTRIBUTING.md](../../datasets/rlt-bench/CONTRIBUTING.md) first — it
lists the structural standard an episode must meet.

## The invention

What tool does phase 1 ask the agent to build, and what is the exact API the
gate will test?

## Why it is necessary

What makes the downstream tasks painful without it? An episode where the
leverage tasks are comfortably solvable without the artifact measures
nothing.

## The downstream tasks

Two or more harder tasks where the artifact helps. Confirm the prompts never
name it, hint at it, or reference "the tool you built".

## The ablation

What should break when the artifact is removed? Roughly how large is the
expected drop?

## Bounded state

Which libraries or approaches are forbidden, and why would they short-circuit
the invention?

- `forbidden_imports`:
- `forbidden_concepts`:

## Checklist

- [ ] Domain and difficulty (helps balance the set)
- [ ] Gates are objective, executable, and self-contained
- [ ] Deterministic — no network, no wall-clock dependence, seeded randomness
- [ ] I can supply the reference triple (correct artifact, cheating artifact,
      correct downstream solutions)
