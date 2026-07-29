"""Bundled agent adapters."""

from __future__ import annotations

from pathlib import Path

from rlt_bench.agent_adapter import AgentAdapter


def make_adapter(spec: str) -> AgentAdapter:
    """Build an adapter from a CLI spec string.

    - "random"                  -> RandomAdapter (null baseline)
    - "replay:<dir>"            -> ReplayAdapter (recorded runs, deterministic)
    - "subprocess:<command>"    -> SubprocessAdapter (any agent stack as a CLI)
    """
    from rlt_bench.adapters.random_adapter import RandomAdapter
    from rlt_bench.adapters.replay_adapter import ReplayAdapter
    from rlt_bench.adapters.subprocess_adapter import SubprocessAdapter

    if spec == "random":
        return RandomAdapter()
    if spec.startswith("replay:"):
        return ReplayAdapter(Path(spec.split(":", 1)[1]))
    if spec.startswith("subprocess:"):
        return SubprocessAdapter(spec.split(":", 1)[1])
    raise ValueError(f"unknown adapter spec: {spec!r}")
