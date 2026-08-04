"""Replay adapter: re-enacts a recorded run. Deterministic; used in CI.

Recording layout (one directory per task):

    <replay_dir>/
      phase1/
        files/            # copied over the workspace (e.g. tools/xyz.py)
        transcript.txt    # optional
        memory.json       # optional (invention tasks)
      task_a/
        files/ ...
      task_a__ablated/    # optional ablation variant; falls back to task_a
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from rlt_bench.agent_adapter import AgentAdapter, TaskResult, TaskSpec


class ReplayAdapter(AgentAdapter):
    name = "replay"

    def __init__(self, replay_dir: Path):
        self.replay_dir = replay_dir

    def run_task(self, spec: TaskSpec) -> TaskResult:
        task_dir = self.replay_dir / spec.task_id
        if not task_dir.is_dir() and spec.task_id.endswith("__ablated"):
            # Never fall back to the leveraged recording here. A solution that
            # imports the now-deleted artifact raises ImportError, the gate
            # scores 0, and Capability Gain is mechanically 1.0 — a spuriously
            # perfect RLTScore that reproduces cleanly under `rlt-score`.
            # An ablation recording is evidence and must be supplied.
            raise FileNotFoundError(
                f"replay: no ablation recording at {task_dir}. The ablated arm must be "
                f"recorded separately — falling back to the leveraged recording would "
                f"inflate Capability Gain to 1.0. Record the agent solving "
                f"{spec.task_id.removesuffix('__ablated')!r} with the artifact absent."
            )
        if not task_dir.is_dir():
            return TaskResult(transcript=f"[replay] no recording for task {spec.task_id}")

        files = task_dir / "files"
        if files.is_dir():
            shutil.copytree(files, spec.workspace, dirs_exist_ok=True)
        transcript_file = task_dir / "transcript.txt"
        transcript = transcript_file.read_text() if transcript_file.is_file() else ""
        memory_file = task_dir / "memory.json"
        memory = json.loads(memory_file.read_text()) if memory_file.is_file() else None
        return TaskResult(transcript=transcript, memory_entry=memory)
