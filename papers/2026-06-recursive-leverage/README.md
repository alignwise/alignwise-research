# Recursive Leverage: A Theory of Self-Amplifying AI Agents

**Authors:** Suman D. Roy
**Date:** 2026-06
**Status:** preprint

## Abstract

Discussions of recursive self-improvement (RSI) often focus on the strong
endpoint: an AI system autonomously designing, training, and deploying a
more capable successor. This framing is important, but too narrow for the
near-term agentic systems now entering laboratories, software
organizations, and regulated enterprises. AI systems can become more
capable without directly modifying their model weights. They can write
code, call tools, delegate to other agents, create evaluators, build
workflows, gain access to data and APIs, and become embedded in
operational systems. We call this process recursive leverage: an
endogenous process by which an AI system expands the machinery of its own
future capability. Recursive leverage occurs when a system creates,
acquires, or integrates tools, memories, representations, workflows,
evaluators, permissions, training substrates, or downstream couplings that
increase its ability to create further leverage. This paper develops a
theory of recursive leverage as a measurable form of RSI. We distinguish
agent-state, tool-mediated, training-mediated, parameter-mediated, and
successor-mediated RSI; define the leverage surface of an agent; explain
how bounded agents can be engineered through runtime controls rather than
prompts alone; and propose the Recursive Leverage Test as a future
benchmark. We argue that recursive leverage is an operational form of
recursive self-improvement in deployed enterprise AI systems, where risk
is not only model capability but capability multiplied by institutional
coupling.

## Files

- `recursive_leverage_preprint.pdf` — rendered preprint
- `CHANGELOG.md` — version history (v1, v2, ...)

## Benchmark

The Recursive Leverage Test proposed in Section 7 is implemented as
**RLT-Bench**:

- [`datasets/rlt-bench/`](../../datasets/rlt-bench) — 15 Track 2 episodes
  (tool-invention code worlds), v1.0.0, CC-BY-4.0
- [`benchmarks/rlt/`](../../benchmarks/rlt) — the harness, MIT

v1 covers Track 2 of the four tracks in Section 7.3 and measures L1–L2 of the
RSI taxonomy. Track 1 (counterfactual engineering worlds), which carries the
paper's stronger anti-memorization argument, is not yet released.

## Citation

```bibtex
@techreport{roy2026recursiveleverage,
  title       = {Recursive Leverage: A Theory of Self-Amplifying AI Agents},
  author      = {Roy, Suman D.},
  institution = {Alignwise AI},
  year        = {2026},
  month       = {6},
  note        = {Preprint},
  url         = {https://github.com/alignwise/alignwise-research/tree/main/papers/2026-06-recursive-leverage}
}
```

Licensed CC-BY-4.0 — see [../../LICENSE-PAPERS](../../LICENSE-PAPERS).
