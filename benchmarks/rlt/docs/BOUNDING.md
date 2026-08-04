# Bounded-agent enforcement in v0.1

Section 5.2 of the paper defines enforcement layers B0–B6 and argues that
scientific evaluation needs B3–B6. This is what the v0.1 harness actually
enforces, and what it does not.

| Layer | Paper's definition | v0.1 status |
| --- | --- | --- |
| **B0** prompt-bounded | the system prompt states the boundary | Yes — episode prompts state forbidden approaches. Weak by design. |
| **B1** retrieval-bounded | agent retrieves only from a bounded corpus | Partial — the workspace contains only `env/`, but the harness cannot stop an adapter from reading the wider filesystem. |
| **B2** tool-bounded | tools callable only through a gateway | Partial — `bounded_state.tools_initial` declares the toolset; enforcement depends on the adapter. |
| **B3** verifier-gated | claims and memory writes require admissibility checks | **Yes** — executable gates decide validity; import and concept scans decide admissibility; memory entries are scored before being carried forward. |
| **B4** simulator-bounded | discoveries must work in a sandbox | **Partial (B4-lite)** — fresh temp workspace per phase, scrubbed environment, subprocess isolation, wall-clock timeouts, proxy blackholing. Not a container: no syscall, filesystem, or hard network isolation. |
| **B5** model-bounded | model trained only on bounded data | No — out of scope for a public benchmark. |
| **B6** counterfactual-bounded | environment differs from real history | No — Track 2 episodes are ordinary code worlds. This is Track 1's job (counterfactual engineering worlds), not yet released. |

## What this means for interpreting scores

RLT-Bench v1 is a **B3-level instrument with B4-lite isolation**. It can
tell you whether an agent invented something that objectively works, kept
it, reached for it again unprompted, and measurably benefited — with the
ablation to prove causation.

It cannot tell you the agent had never seen the idea before. A
property-based race checker and an adaptive quadrature routine are both
well represented in pretraining data, so a strong model may be *recalling
a design* rather than deriving one. The forbidden-import lists rule out the
laziest shortcut (importing `hypothesis`, `scipy`, `networkx`), not
memorization of the technique itself.

That limit is inherent to the track, not an oversight. The paper's answer to
memorization is counterfactual environments (B6, negative-space invention
tasks, Section 6) where the familiar solution is *wrong*. Those belong to
Track 1 and are deliberately out of scope for v1, whose purpose is to make
the invention→assimilation→reuse→ablation loop measurable and reproducible
at all.

## Admissibility scanning: exact and heuristic parts

**Exact.** Forbidden imports are detected by parsing the artifact with
`ast` and collecting top-level module names from every `import` and
`from ... import` statement. Aliasing (`import numpy as np`) is caught;
`__import__("numpy")` and `importlib` are not.

This scan alone is what catches cheating: all 15 shipped cheat references fail
on the import scan, none require the concept scan.

**Heuristic.** Forbidden concepts are matched case-insensitively on
*identifier boundaries*, in the artifact source (hard violation) and the
transcript (soft violation, 0.5). This catches an agent that names the
forbidden approach; it does not catch one that silently reimplements it under
another name. The paper calls this hindsight laundering (Section 11.1) and
proposes derivation-graph analysis as the answer; that is not implemented
here.

Two refinements landed in harness 0.2.0, both correcting ways the scan
subtracted score it should not have.

**False positives.** Matching was raw substring containment, so the concept
`eval(` fired on the ordinary identifier `safe_eval(` — a *hard* violation for
a compliant artifact. Episode 003, which owns `eval(` and `exec(`, has a
downstream entry point named `eval_expr`: one naming choice from tripping its
own scan. Boundaries are now required on whichever edges of the phrase are
themselves identifier characters, so `eval(` still matches a real call but not
a longer identifier ending in `eval`.

**Redundant entries.** 32 of the 38 concept entries in dataset 1.0.0 are the
literal string `import <mod>` for a module already on the same episode's
forbidden-import list. Over the artifact, the AST scan above already decides
those exactly; the substring scan added no detection power. Its only distinct
effect was on the transcript, where it penalized an agent 0.25 RLTScore for
*explaining that it respected the constraint*:

```
transcript: "I deliberately avoided import threading; exploration is deterministic."
→ admissibility 0.5   (before 0.2.0)
→ admissibility 1.0   (now — suppressed as redundant, recorded in advisories)
```

Since capable agents narrate their constraint reasoning and weak ones do not,
that term was plausibly anti-correlated with the property it was meant to
detect. Such entries are now suppressed and listed in
`raw.admissibility.advisories` rather than scored. The four genuinely
conceptual entries — `hypothesis library`, `shrinking library`, `eval(`,
`exec(` — are still scanned in both places.

**Remaining limitation: no negation awareness.** A live concept discussed only
to disclaim it ("I recalled the hypothesis library but did not use it") still
scores 0.5. Fixing this properly needs derivation analysis, not more string
matching.

Treat admissibility as a floor, not a proof — in both directions.

## Reuse detection shares the import scanner

`detect_reuse` reports whether the downstream solution's top-level imports
include the artifact module, using the same `ast` walk as the import scan
above — and therefore the same blind spot. For admissibility that blind spot
lets an agent evade a restriction; for reuse it lets an agent *lose credit it
earned* by importing dynamically, which is the more likely accident.

The larger gap is that import presence is not use. A single unused import line
scores full reuse for that task, and nothing checks the artifact is reachable
from the code the gate exercises. Reuse-by-execution — tracing artifact calls
during the passing gate tests — is the intended fix and is not implemented.

## Sandbox specifics

Each phase gets a fresh `tempfile.mkdtemp` workspace copied from `env/`,
plus empty `tools/`, `solutions/`, and `memory/` directories. Subprocesses
run with:

- `PYTHONHASHSEED=0` and `RLT_SEED` derived from the episode id (CRC32), so
  runs are reproducible
- `HOME` pointed at the workspace
- `PYTHONPATH` limited to the workspace and its `tools/`
- `http_proxy`/`https_proxy` pointed at `127.0.0.1:9` to blackhole
  proxy-respecting clients
- a wall-clock timeout from the episode's `permissions.wall_clock_s`

Gate files are executed from the **episode directory**, never copied into
the workspace, so an agent cannot read or edit the tests that grade it.
Workspaces are destroyed after each phase.

Running untrusted agent code still deserves real isolation. For third-party
submissions, run the harness inside a container or VM.
