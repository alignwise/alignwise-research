# Datasets

Benchmark data, probe libraries, and other datasets accompanying AlignWise
research.

## [`rlt-bench/`](rlt-bench/) — Recursive Leverage Test episodes

**v1.0.0** · 15 episodes · Track 2 (tool-invention code worlds) · CC-BY-4.0

Episode data for the benchmark proposed in
[*Recursive Leverage: A Theory of Self-Amplifying AI Agents*](../papers/2026-06-recursive-leverage).
Each episode gives an agent a problem that is painful without tooling, asks
it to invent a specific tool, then measures whether that tool becomes
leverage on harder tasks — with an ablation to establish causation.

The harness that runs it is [`benchmarks/rlt/`](../benchmarks/rlt).

> **Please do not train on this data** — see
> [rlt-bench/CANARY.md](rlt-bench/CANARY.md).

Start with [rlt-bench/README.md](rlt-bench/README.md), or
[rlt-bench/DATASHEET.md](rlt-bench/DATASHEET.md) for the full datasheet.

## License

Each dataset states its own license in its own README and LICENSE file.
RLT-Bench episode data is CC-BY-4.0; the tooling that processes datasets is
[MIT](../LICENSE).
