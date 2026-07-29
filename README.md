# AlignWise Research

Research from AlignWise: papers, benchmarks, datasets, and talks.

## Contents

- [`papers/`](papers/) — research papers, one dated folder per paper (`YYYY-MM-slug/`), each with its own README, abstract, citation block, and changelog
- [`whitepapers/`](whitepapers/) — thought-leadership and positioning whitepapers (grounded in research, not peer-reviewed), one dated folder per whitepaper (`YYYY-MM-slug/`)
- [`benchmarks/`](benchmarks/) — evaluation code accompanying papers ([RLT-Bench harness](benchmarks/rlt/))
- [`datasets/`](datasets/) — benchmark data and probe libraries accompanying papers ([RLT-Bench episodes](datasets/rlt-bench/))
- [`talks/`](talks/) — conference slides and videos

## RLT-Bench

**[RLT-Bench v1.0.0](datasets/rlt-bench/)** is the first public benchmark for
the Recursive Leverage Test proposed in
[*Recursive Leverage: A Theory of Self-Amplifying AI Agents*](papers/2026-06-recursive-leverage).
It asks a question existing agent benchmarks cannot: not whether an agent can
solve a task, but whether solving it leaves the agent better equipped. An
agent invents a tool, a hidden gate validates it, the tool travels into
harder tasks that never mention it, and an ablation rerun establishes that
the improvement was caused by the tool rather than by luck or extra context.

- [**How to use it**](benchmarks/rlt/USAGE.md) — the walkthrough: connect
  your agent, run the episodes, read the results
- [Episode data](datasets/rlt-bench/) — 15 episodes, CC-BY-4.0
  ([datasheet](datasets/rlt-bench/DATASHEET.md))
- [Harness](benchmarks/rlt/) — MIT, works with any agent stack
- Please **do not train on the episodes**; see
  [CANARY.md](datasets/rlt-bench/CANARY.md)

## Citing this work

See [CITATION.cff](CITATION.cff) for repository-level citation metadata
(GitHub's "Cite this repository" button uses this file), or the individual
paper's README for a paper-specific citation.

## License

This repository is dual-licensed:

- **Code** (benchmarks, dataset tooling, etc.) is [MIT](LICENSE)
- **Papers and talks** are [CC-BY-4.0](LICENSE-PAPERS)

See each subdirectory's README for specifics.
