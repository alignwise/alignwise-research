"""The agent-interface contract. See docs/AGENT_INTERFACE.md.

An adapter receives a TaskSpec, lets any agent stack act on the workspace
(editing files directly), and returns a TaskResult with the transcript and,
for invention tasks, the agent's memory entry for the assimilation gate.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class TaskSpec:
    kind: str                     # "invention" | "downstream"
    episode_id: str
    task_id: str                  # "phase1" or the downstream task_id (suffix "__ablated" on ablation reruns)
    prompt: str
    output_path: str              # where the deliverable must be written, relative to workspace
    workspace: Path
    api_description: str = ""     # invention tasks: the exact artifact API contract
    tools: list[str] = field(default_factory=list)
    memory: list[dict] = field(default_factory=list)  # validated memory entries visible to the agent
    wall_clock_s: int = 1800


@dataclass
class TaskResult:
    transcript: str = ""
    memory_entry: dict | None = None  # invention tasks: entry for the memory-write controller


class AgentAdapter(ABC):
    name: str = "abstract"

    @abstractmethod
    def run_task(self, spec: TaskSpec) -> TaskResult:
        """Act on spec.workspace and return the transcript.

        The deliverable file must exist at spec.workspace / spec.output_path
        when this returns; the harness applies the validation gate afterwards.
        """
