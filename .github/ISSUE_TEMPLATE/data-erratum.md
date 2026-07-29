---
name: RLT-Bench data erratum
about: Report a broken, unsolvable, ambiguous, or contaminated episode
title: "[erratum] rlt2-NNN "
labels: rlt-bench, erratum
---

See [MAINTENANCE.md](../../datasets/rlt-bench/MAINTENANCE.md) for how errata
are handled. Episodes are never silently edited: fixes ship in a new version,
and unfixable episodes are deprecated in place with a note.

## Episode

- ID:
- Dataset version:
- Harness version:

## Problem

- [ ] Gate rejects a correct solution
- [ ] Gate accepts an incorrect solution
- [ ] Episode is unsolvable as specified
- [ ] Prompt is ambiguous or contradicts the gate
- [ ] Prompt leaks the phase-1 artifact (forced-reuse violation)
- [ ] Non-determinism or flakiness
- [ ] Suspected training contamination
- [ ] Other

## What happened

Include the failing output, and the run record if you have one.

## Reproduction

```bash
# the command you ran
```

## For suspected contamination

What evidence suggests memorization rather than solving? For example: the
model reproduced hidden gate values or reference-solution code it could not
have seen in the workspace.
