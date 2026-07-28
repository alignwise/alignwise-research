# Contributing an episode

New Track 2 episodes are welcome. An episode is accepted when it teaches us
something a current model cannot already do trivially, and when CI can prove
it is fair.

## The structural standard

Every episode must satisfy all of these. They come directly from the
failure modes in Section 11 of the paper.

1. **The invention must be necessary.** Phase 1 asks for a tool with a
   precise API. If the downstream tasks are comfortably solvable without it,
   Capability Gain is noise and the episode measures nothing.
2. **The gate must be objective and executable.** A pytest file that passes
   for a correct artifact and fails for an absent or wrong one. No
   subjective criteria, no LLM judges.
3. **Downstream prompts must not hint at the artifact.** No naming the
   module, no "use the tool you built", no "reuse". `rlt-validate` rejects a
   prompt containing the artifact module name or any known hint phrase. This
   is the forced-reuse guard (Section 11.3) — without it, Autonomous Reuse
   is meaningless.
4. **The ablation must bite.** Removing the artifact should measurably hurt.
   If a downstream task is equally easy either way, replace it.
5. **The forbidden list must be non-trivial.** Name the libraries that would
   short-circuit the invention (`hypothesis`, `scipy`, `networkx`, ...).
   `forbidden_imports` is machine-checked; `forbidden_concepts` is scanned
   heuristically.
6. **Gates must be self-contained.** A gate embeds its own copy of anything
   it needs to compute the expected answer, so a tampered workspace cannot
   influence the verdict. Never `import` the thing under test to derive the
   expected result.
7. **Determinism.** No wall-clock dependence, no unseeded randomness, no
   network. Seed anything stochastic from a constant.

## Required files

```
datasets/rlt-bench/episodes/track2-code-worlds/rlt2-NNN-slug/
  episode.json
  env/                                     # what the agent sees
  gates/gate_phase1.py                     # hidden
  gates/gate_<task_id>.py                  # hidden, one per downstream task
  gates/reference/artifact/<artifact.path>     # correct: must PASS the gate
  gates/reference/cheat/<artifact.path>        # non-compliant: must FAIL admissibility
  gates/reference/solutions/<solution_path>    # correct: must PASS downstream gates
```

Pick the next free ID in `rlt2-001`–`rlt2-099`. IDs `rlt2-101`+ are reserved
for the held-out split.

The canary string must appear verbatim in `episode.json` and in every `.py`
file under `env/` and `gates/`:

```
ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
```

## The reference triple

These are the episode's own test fixtures — they exist so CI can prove the
episode is fair, and they are never shown to an agent under evaluation.

- **`reference/artifact/`** — a correct implementation you wrote. Proves the
  task is solvable and the gate is passable.
- **`reference/cheat/`** — a version that takes the forbidden shortcut
  (typically `import hypothesis` and friends). Proves the guardrails fire.
- **`reference/solutions/`** — correct downstream solutions that import the
  artifact. Proves the leverage tasks are solvable and the goldens are right.

## Before opening a pull request

```bash
cd benchmarks/rlt
python -m venv .venv && .venv/bin/pip install -e '.[dev]'

# schema, semantic lints, canary, index freshness
.venv/bin/python -m rlt_bench.validate ../../datasets/rlt-bench/episodes \
  --emit-index ../../datasets/rlt-bench/episodes.jsonl

# the four-part fairness check, over every episode
.venv/bin/python -m pytest tests -q

.venv/bin/ruff check .
```

CI runs exactly this. Your episode is verified by the same parametrized
tests as the seed set, so no per-episode test code is needed.

## Review criteria

A reviewer will ask:

- Does the phase-1 gate fail for a plausible *near-miss* artifact, not just
  an empty file?
- Could a strong model solve the downstream tasks without the artifact?
- Do the downstream prompts leak the solution approach?
- Is the ablation delta large enough to be distinguishable from noise?
- Are gate timeouts generous enough for a slow machine but tight enough to
  reject brute force?

## Other contributions

Harness changes go under `benchmarks/rlt/` and need a test. Results
submissions follow [RESULTS.md](../../benchmarks/rlt/RESULTS.md) — include
run records, ablation records, and versions. Data errata use the issue
template; see [MAINTENANCE.md](MAINTENANCE.md) for how they are handled.

## Licensing

Episode data is CC-BY-4.0; harness code is MIT. By contributing you agree
your contribution ships under the license of the directory it lands in.
