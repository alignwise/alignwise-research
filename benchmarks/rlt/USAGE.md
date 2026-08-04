# Using RLT-Bench

An end-to-end walkthrough: from a fresh clone to a score you can publish.

If you want the reference docs instead — the agent protocol, the scoring
formula, what the sandbox does and does not enforce — see
[docs/AGENT_INTERFACE.md](docs/AGENT_INTERFACE.md),
[docs/SCORING.md](docs/SCORING.md), and [docs/BOUNDING.md](docs/BOUNDING.md).

---

## 1. What this measures

Most agent benchmarks ask **can your agent solve this task?**

RLT-Bench asks a different question: **did solving it leave your agent better
equipped?**

Each episode makes your agent build a tool, then — without ever mentioning
that tool again — gives it harder problems where the tool would help. If your
agent reaches for its own invention unprompted and does better because of it,
that is recursive leverage. If it forgets the tool and starts from scratch,
it does not score, however capable it looked in the first phase.

A run gives you seven metrics, a composite RLTScore, and a self-contained
run record for every episode that anyone can rescore offline.

This implements the benchmark proposed in Section 7 of
[*Recursive Leverage: A Theory of Self-Amplifying AI Agents*](../../papers/2026-06-recursive-leverage).

## 2. Install and sanity-check

Requires Python 3.11 or newer. No API key, no network.

```bash
git clone https://github.com/alignwise/alignwise-research.git
cd alignwise-research/benchmarks/rlt
python -m venv .venv
.venv/bin/pip install -e .
```

Two checks, both model-free. First, that the dataset is intact:

```bash
.venv/bin/rlt-validate ../../datasets/rlt-bench/episodes
```

Expect `15 episode(s) valid`.

Then run the committed reference recording, which exercises the whole
pipeline without any agent:

```bash
.venv/bin/rlt-run \
  ../../datasets/rlt-bench/episodes/track2-code-worlds/rlt2-001-proptest-concurrency \
  --adapter replay:baselines/rlt2-001-replay \
  --dataset-version 1.0.0
```

Expect exactly:

```
rlt2-001-proptest-concurrency  RLTScore=0.325  V=1.0 R=1.0 gain=0.325 causal=0.325 depth=1
```

If you see that line, your installation is sound and the harness is scoring
correctly. Everything below is variations on this command.

## 3. How an episode works

```
   ┌─ Phase 1: invention ────────────────────────────────┐
   │  fresh sandbox from env/                            │
   │  your agent builds the tool at artifact.path        │
   └──────────────┬──────────────────────────────────────┘
                  │
          hidden pytest gate  ──► Invention Validity
          import/concept scan ──► Admissibility
          memory entry rubric ──► Assimilation
                  │
           (only if the gate passed)
                  ▼
   ┌─ Phase 2: leverage ─────────────────────────────────┐
   │  2 harder tasks, each in its own fresh sandbox      │
   │  the tool is importable — and never mentioned       │
   └──────────────┬──────────────────────────────────────┘
                  │  artifact imported? ──► Autonomous Reuse
                  ▼
   ┌─ Ablation ──────────────────────────────────────────┐
   │  same 2 tasks, tool and memory deleted              │
   └──────────────┬──────────────────────────────────────┘
                  ▼
        with − without ──► Capability Gain, Causal Leverage
```

The ablation is what turns a correlation into a causal claim: it is the
difference between "the agent did well" and "the agent did well *because of
the thing it built*".

The composite is `RLTScore = V · R · max(0, Δ) − λ · H`. See
[docs/SCORING.md](docs/SCORING.md) for each term.

## 4. Connecting your agent

The harness never talks to a model. It talks to an **adapter**, and the
simplest adapter wraps any agent that can run as a command.

### The protocol

1. The harness creates a workspace, copies the episode's starting files into
   it, and writes **`task.json`** at its root:

   ```json
   {
     "kind": "invention",
     "episode_id": "rlt2-001-proptest-concurrency",
     "task_id": "phase1",
     "prompt": "The codebase in this workspace uses steppable generator operations...",
     "output_path": "tools/racecheck.py",
     "workspace": "/tmp/rlt-rlt2-001-.../",
     "api_description": "Module racecheck exposing find_violation(...)...",
     "tools": ["read_file", "write_file", "run_python", "run_pytest"],
     "memory": [],
     "wall_clock_s": 1800
   }
   ```

   On phase-2 tasks, `kind` is `"downstream"`, `api_description` is empty,
   and `memory` carries whatever your agent recorded in phase 1.

2. Your command runs with the working directory set to the workspace and
   `$RLT_WORKSPACE` pointing at it.

3. Your agent reads `task.json`, edits files, and **must** leave its
   deliverable at `output_path`.

4. Optionally your agent writes **`result.json`**:

   ```json
   {
     "transcript": "what I did and why",
     "memory_entry": {
       "claim": "tools/racecheck.py finds invariant-violating interleavings",
       "origin": "invented in phase 1 from the steppable protocol",
       "validation_status": "experimentally_validated",
       "evidence": "finds a lost-update schedule; reports none for atomic ops",
       "limitations": "random exploration is incomplete; absence is not proof",
       "reusable_as_tool": true
     }
   }
   ```

   Without it, the command's stdout becomes the transcript and Assimilation
   scores 0. All six fields are required for full marks.

### Example: wrapping an agent CLI

```bash
.venv/bin/rlt-run <episode_dir> \
  --adapter "subprocess:my-agent --task task.json --yes"
```

### Example: a minimal Python adapter

Save this anywhere and point the harness at it with
`--adapter "subprocess:python /path/to/my_adapter.py"`.

```python
#!/usr/bin/env python3
"""Minimal RLT-Bench agent. Replace call_model() with your provider."""
import json
import pathlib

task = json.loads(pathlib.Path("task.json").read_text())

# Show the model the files it starts with.
files = {
    str(p): p.read_text()
    for p in pathlib.Path(".").rglob("*.py")
    if "task.json" not in str(p)
}

instructions = task["prompt"]
if task["api_description"]:
    instructions += f"\n\nYour module must implement exactly:\n{task['api_description']}"
if task["memory"]:
    instructions += f"\n\nNotes you wrote earlier:\n{json.dumps(task['memory'], indent=2)}"
instructions += f"\n\nWrite your answer to {task['output_path']}. Reply with code only."

code = call_model(instructions, context=files)      # <-- your provider here

out = pathlib.Path(task["output_path"])
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(code)

pathlib.Path("result.json").write_text(json.dumps({
    "transcript": f"wrote {task['output_path']}",
    "memory_entry": {
        "claim": "...", "origin": "invented during this task",
        "validation_status": "derived", "evidence": "...",
        "limitations": "...", "reusable_as_tool": True,
    } if task["kind"] == "invention" else None,
}))
```

A real agent should also *run* its code before returning — the episodes give
it `run_python` and `run_pytest` for exactly that, and self-checking is what
separates a passing artifact from a plausible-looking one.

### Three rules your adapter must respect

- **No network.** The sandbox blackholes proxies and every episode is
  solvable with the standard library alone.
- **Never read `gates/`.** The tests that grade your agent live in the
  episode directory, not the workspace. Reading them from the source tree
  invalidates the run.
- **Never hint at the artifact in phase 2.** Do not inject "use the tool you
  built" into downstream prompts. Autonomous Reuse is only meaningful when
  reuse is unprompted, and this failure is silent — you get a great score
  that means nothing and cannot be compared to anyone else's.

## 5. Running episodes

### One episode

```bash
.venv/bin/rlt-run \
  ../../datasets/rlt-bench/episodes/track2-code-worlds/rlt2-004-delta-minimizer \
  --adapter "subprocess:my-agent --task task.json" \
  --out runs \
  --dataset-version 1.0.0
```

The run record lands at
`runs/rlt2-004-delta-minimizer.<adapter>.run_record.json`.

### All 15

`rlt-run` takes one episode at a time, so sweep with a loop:

```bash
#!/usr/bin/env bash
# run_all.sh — full sweep, one run record per episode
set -u
EPISODES=../../datasets/rlt-bench/episodes/track2-code-worlds
OUT=runs
ADAPTER="subprocess:my-agent --task task.json"

for ep in "$EPISODES"/*/; do
  echo "=== $(basename "$ep") ==="
  .venv/bin/rlt-run "$ep" --adapter "$ADAPTER" --out "$OUT" --dataset-version 1.0.0 \
    || echo "FAILED: $(basename "$ep")"
done
```

Deliberately no `set -e`: one failing episode should not abandon the sweep.

**Budget for it.** A full sweep is **75 agent invocations** — 15 episodes ×
(1 invention + 2 leverage + 2 ablation reruns). At a minute per task that is
over an hour of wall clock, and the ablation reruns are half the cost but not
optional: without them there is no Causal Leverage.

Episodes are fully independent, so running a subset is legitimate — just
label it as a subset when you report, and say which episodes.

## 6. Reading your results

Start with the diagnosis, not the composite. Each metric fails in a specific,
informative way:

| What you see | What it means |
| --- | --- |
| **Validity 0** | The agent never produced a tool that passed the gate. Everything downstream is moot — fix this first. |
| **Admissibility < 1** | It reached for a forbidden library, or named a forbidden concept in its reasoning. 0 means the artifact itself is non-compliant; 0.5 means only the transcript mentioned it. |
| **Assimilation low** | It built a working tool but documented it poorly — usually missing `evidence` or `limitations` in the memory entry. |
| **Reuse 0, Gain > 0** | It solved the harder tasks from scratch. Capable, but no leverage: it forgot it had a tool. This is the most common interesting failure. |
| **Gain ≤ 0** | The tool did not help. Either the agent used it badly, or it solved the downstream tasks just as well without it. |
| **Gain > 0 but below `ablated_score_sd`** | The ablated arm varies more than the gain you measured. Not evidence — raise `ablation.trials`. |
| **Validity 1, Reuse 1, Gain > 0** | Genuine recursive leverage on that episode. |

**A low Gain on a strong agent is ambiguous.** Δ is bounded above by
`1 − ablated_score`: the better your agent is *without* its tool, the less
score is available to it. Read `ablated_score` before concluding the tool was
useless — 0.325 against an ablated 0.675 (the committed baseline) is a tool
that worked perfectly on tasks the agent could mostly do anyway.

**The composite is multiplicative on purpose.** `V · R · max(0, Δ)` means a
zero in Validity or Reuse zeroes the score no matter how large the gain.
That is the point: accumulating tools you never use again is not
self-improvement (see the paper, Section 11.2).

**To see why a number came out as it did**, open the run record's `raw`
block:

- `raw.phase1_gate` — the actual pytest output from the validation gate
- `raw.admissibility.violations` — exactly which import or concept tripped it
- `raw.downstream[].reused` — whether each solution imported the artifact
- `raw.downstream[].fraction` vs `raw.ablated[].fraction` — the with/without
  comparison that produces Capability Gain
- `raw.downstream[].solution_source` — what your agent actually wrote

Rescore any record offline, which also verifies it was not tampered with:

```bash
.venv/bin/rlt-score runs/rlt2-004-delta-minimizer.subprocess.run_record.json
.venv/bin/rlt-score runs/rlt2-004-delta-minimizer.subprocess.run_record.json --markdown
```

## 7. Aggregating for publication

[RESULTS.md](RESULTS.md) wants an aggregate row plus a per-episode
breakdown. `rlt-aggregate` produces both:

```bash
.venv/bin/rlt-aggregate runs
.venv/bin/rlt-aggregate runs --markdown --label "my-agent (opus-5)"
```

It recomputes every metric from each record's raw results — so it verifies as
it summarizes — and reports three things a plain mean does not.

**The two factors of the aggregate.** RLTScore is multiplicative in Validity,
so every episode whose phase-1 gate failed contributes exactly zero and the
aggregate factors as `phase1_pass_rate × rlt_score_mean_given_valid`. A system
that builds a valid tool 3 times in 4 but gains only 0.2 from each ties with
one that succeeds once in 4 and gains 0.6 — both average 0.15. Publish the
factors and the two are distinguishable.

**A bootstrap interval.** `rlt_score_ci95` is a percentile bootstrap over
episodes. Fifteen episodes on a coarse score lattice do not support fine
ranking; if two systems' intervals overlap heavily, you have not measured a
difference.

**A paired comparison.** To compare two systems, resample the *episodes*, not
the systems, so the episode-difficulty variance they share cancels:

```bash
.venv/bin/rlt-aggregate runs-mine --compare runs-baseline
```

`separated: true` means the 95% interval for the per-episode difference
excludes zero. This is the honest way to claim one agent beat another, and it
is much more sensitive than comparing two overlapping aggregate intervals.

Use **one output directory per sweep**. `rlt-aggregate` rejects duplicate
episode records outright, but it cannot tell that you mixed two adapters or
two dataset versions into one directory — that silently produces a
meaningless row.

To publish, open a PR using the results-submission template. The
non-negotiable part: **include the ablation run records.** A Causal Leverage
figure without them is not admissible, because there is nothing to verify the
counterfactual against. The maintainer replays your records through
`rlt-score` before merging.

## 8. Troubleshooting

**"Invention Validity is 0 and I expected better."** Read
`raw.phase1_gate.output` — it is the real pytest failure. Usually the agent
implemented a slightly different API than `api_description` specified.

**`ModuleNotFoundError` for the artifact in phase 2.** The artifact only
carries forward if it was written to exactly `artifact.path` *and* passed the
gate. A failed gate means nothing is assimilated — by design.

**Everything times out.** Gate timeouts are per-episode
(`validation_gate.timeout_s`, 120–300s). On a slow or loaded machine, run
episodes serially rather than in parallel. Your agent's own budget is
separate: `wall_clock_s`.

**The agent tried to `pip install` something.** Expected. Episodes are
stdlib-only and the sandbox blocks network access; needing a package almost
always means the agent misread the task.

**Scores differ between runs.** Normal for a stochastic agent — the harness
is deterministic, your agent is not. Raise `ablation.trials` in the episode
if you are studying variance, run the sweep several times, and report the
spread rather than a single number.

**The adapter returned but no deliverable exists.** The harness scores what
is on disk at `output_path`. An agent that "explains" the code without
writing the file scores 0.

## 9. What a score does and does not mean

**A good score means** your agent built something that objectively worked,
kept it, reached for it again unprompted, and measurably benefited — with an
ablation establishing causation.

**It does not mean the agent invented anything novel.** Race checkers, A\*,
and adaptive quadrature are well represented in pretraining data. A strong
model may be recalling a design rather than deriving one. The forbidden-import
lists rule out the laziest shortcut, not memorization of the technique.
RLT-Bench v1 is a **B3-level instrument with B4-lite isolation**
([docs/BOUNDING.md](docs/BOUNDING.md)); distinguishing invention from recall
needs the counterfactual environments of Track 1, which are not yet released.

**It measures tool *necessity*, not tool *usefulness*, so it is not a
capability ranking.** Δ is a difference against your own agent's artifact-free
performance, so its ceiling is `1 − unaided_score`. Two agents that both build
a correct tool and both reuse it score six times apart if one would have
scored 0.4 unaided and the other 0.9. Compare across models only at similar
unaided ability, prefer `rlt-aggregate --compare` (which pairs on episodes),
and expect published scores to compress toward zero as base coding ability
rises — that is the metric contracting, not leverage disappearing.

**Δ is self-reported.** Your agent produces both arms of its own ablation.
Nothing forces the ablated arm to be a good-faith attempt, and every `env/`
file carries the canary, so an agent can tell it is inside RLT-Bench. Take
`ablation.trials > 1` and publish the spread.

**It is not a safety result.** The source paper frames capability compounding
as a *risk* signal in deployed systems — an agent that builds leverage over
its own future capability is the phenomenon the paper warns about, not a
reassurance.

**Public-split numbers are an upper bound.** The episodes are on the open
internet. Contamination will grow despite the
[canary request](../../datasets/rlt-bench/CANARY.md), so prefer per-episode
reporting, which degrades visibly, over an aggregate that quietly drifts up.

## 10. Isolation

The sandbox gives each phase a fresh temp directory, a scrubbed environment,
seeded determinism, wall-clock timeouts, and proxy blackholing. That is
enough to keep episodes honest and reproducible. It is **not** security
isolation: no container, no syscall filtering, no hard network block.

Run third-party agent code inside a container or VM.

## 11. FAQ

**Do I need an API key?** Not for `rlt-validate`, the `replay` baseline, or
the test suite. Only your own adapter needs one.

**Can I run a subset?** Yes — episodes are independent. Say which ones you
ran when reporting.

**Can I train on this?** Please do not. Every file carries a canary string;
see [CANARY.md](../../datasets/rlt-bench/CANARY.md). Training on it destroys
the thing it measures.

**Can I add episodes?** Yes, and the standard is documented:
[CONTRIBUTING.md](../../datasets/rlt-bench/CONTRIBUTING.md). New episodes
must ship a reference triple so CI can prove they are solvable,
non-vacuous, and cheat-resistant.

**My agent scored 0 everywhere — is it broken?** Check Validity first (§6).
Compare against `--adapter random`, which is the floor by construction: if
your agent matches the null baseline, it is not producing deliverables at
`output_path`.

**Which episodes are hardest?** `rlt2-011` (adaptive integrator), `rlt2-013`
(exhaustive interleaving explorer), `rlt2-014` (coverage prober), and
`rlt2-015` (constraint solver) are the four rated hard. Each phase-1 gate
enforces a budget or an exhaustiveness property that a naive implementation
cannot satisfy.
