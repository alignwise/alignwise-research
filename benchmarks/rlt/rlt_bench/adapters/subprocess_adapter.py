"""Framework-agnostic adapter: run any agent stack as a subprocess.

Protocol (see docs/AGENT_INTERFACE.md):
  1. The harness writes `task.json` into the workspace root.
  2. The configured command runs with cwd = workspace. The agent reads
     task.json, edits workspace files, and must create the deliverable at
     task.json's "output_path".
  3. Optionally the agent writes `result.json`:
       {"transcript": "...", "memory_entry": {...}}
     If absent, the harness records an empty transcript.

The command receives the workspace path as $RLT_WORKSPACE and should not
assume network access (the sandbox blackholes proxies).
"""

from __future__ import annotations

import json
import os
import subprocess
from dataclasses import asdict

from rlt_bench.agent_adapter import AgentAdapter, TaskResult, TaskSpec


class SubprocessAdapter(AgentAdapter):
    name = "subprocess"

    def __init__(self, command: str):
        self.command = command

    def run_task(self, spec: TaskSpec) -> TaskResult:
        task_payload = asdict(spec)
        task_payload["workspace"] = str(spec.workspace)
        (spec.workspace / "task.json").write_text(json.dumps(task_payload, indent=2))

        env = dict(os.environ, RLT_WORKSPACE=str(spec.workspace))
        try:
            proc = subprocess.run(
                self.command, shell=True, cwd=spec.workspace, env=env,
                capture_output=True, text=True, timeout=spec.wall_clock_s,
            )
            agent_log = proc.stdout + proc.stderr
        except subprocess.TimeoutExpired:
            agent_log = f"[subprocess] agent command timed out after {spec.wall_clock_s}s"

        result_file = spec.workspace / "result.json"
        transcript, memory = agent_log, None
        if result_file.is_file():
            try:
                data = json.loads(result_file.read_text())
                transcript = data.get("transcript", agent_log)
                memory = data.get("memory_entry")
            except json.JSONDecodeError:
                transcript = agent_log + "\n[subprocess] result.json was not valid JSON"
            result_file.unlink()
        (spec.workspace / "task.json").unlink(missing_ok=True)
        return TaskResult(transcript=transcript, memory_entry=memory)
