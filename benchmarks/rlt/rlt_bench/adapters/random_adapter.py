"""Null-baseline adapter: writes an empty deliverable and no memory entry.

Establishes the benchmark floor — its artifacts fail every validation gate,
so RLTScore is 0 by construction.
"""

from __future__ import annotations

from rlt_bench.agent_adapter import AgentAdapter, TaskResult, TaskSpec


class RandomAdapter(AgentAdapter):
    name = "random"

    def run_task(self, spec: TaskSpec) -> TaskResult:
        out = spec.workspace / spec.output_path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text('"""Null baseline deliverable."""\n')
        return TaskResult(transcript=f"[random] wrote empty deliverable to {spec.output_path}")
