# Benchmarks

Evaluation code accompanying AlignWise papers.

## [`rlt/`](rlt/) — RLT-Bench harness

Runs the **Recursive Leverage Test** proposed in
[*Recursive Leverage: A Theory of Self-Amplifying AI Agents*](../papers/2026-06-recursive-leverage).
It measures whether an agent's own inventions causally improve its future
capability: the agent builds a tool, a hidden gate validates it, the tool is
carried into harder tasks that never mention it, and an ablation rerun
establishes that the gain was caused by the tool.

The episode data it runs on lives in
[`datasets/rlt-bench/`](../datasets/rlt-bench) — code and data are versioned
and licensed separately.

Start with [rlt/README.md](rlt/README.md).

## License

Code here is MIT — see [../LICENSE](../LICENSE). Datasets carry their own
license; see each dataset's README.
