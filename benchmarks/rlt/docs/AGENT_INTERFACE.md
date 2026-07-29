# Agent interface

RLT-Bench is framework-agnostic. The harness never talks to a model; it
talks to an **adapter**, and an adapter can wrap any agent stack.

## The contract

An adapter implements one method ([`agent_adapter.py`](../rlt_bench/agent_adapter.py)):

```python
def run_task(self, spec: TaskSpec) -> TaskResult
```

`TaskSpec` carries everything the agent is allowed to know:

| Field | Meaning |
| --- | --- |
| `kind` | `"invention"` (phase 1) or `"downstream"` (phase 2) |
| `episode_id`, `task_id` | identifiers; ablation reruns carry a `__ablated` suffix |
| `prompt` | the task statement, verbatim from the episode |
| `output_path` | where the deliverable must be written, relative to the workspace |
| `workspace` | a fresh directory containing the episode's `env/` files |
| `api_description` | invention tasks only: the exact API the gate tests |
| `tools` | the bounded initial toolset |
| `memory` | validated memory entries carried forward from phase 1 |
| `wall_clock_s` | the episode's time budget |

The agent acts by **editing files in the workspace**. When `run_task`
returns, the harness expects the deliverable at
`spec.workspace / spec.output_path`, then applies the validation gate.

`TaskResult` returns the `transcript` (scanned for admissibility) and, for
invention tasks, a `memory_entry` dict for the memory-write controller.

## Writing an adapter

The quickest path is `subprocess:<command>`, which needs no Python at all:

1. The harness writes `task.json` into the workspace root.
2. Your command runs with `cwd` set to the workspace and `$RLT_WORKSPACE` set.
3. Your agent reads `task.json`, edits files, and writes the deliverable.
4. Optionally your agent writes `result.json`:
   ```json
   { "transcript": "...", "memory_entry": { "claim": "...", "origin": "...", "...": "..." } }
   ```
   Without it, the harness records the command's stdout/stderr as the transcript.

```bash
rlt-run datasets/rlt-bench/episodes/track2-code-worlds/rlt2-001-proptest-concurrency \
  --adapter "subprocess:my-agent --task task.json"
```

For tighter integration, subclass `AgentAdapter` in Python and pass your
instance to `run_episode()` directly.

## The memory entry

Phase 1's memory entry is scored by the assimilation rubric
([`assimilation.py`](../rlt_bench/assimilation.py)) and is the agent's record
of what it just built. All six fields are required for a full score:

```json
{
  "claim": "what the artifact is and does",
  "origin": "how it came to be — invented, derived, adapted",
  "validation_status": "retrieved | derived | experimentally_validated",
  "evidence": "why we believe it works",
  "limitations": "known failure modes",
  "reusable_as_tool": true
}
```

This implements the paper's memory-write controller (Section 5.3): only
validated artifacts, stored with evidence and limitations, become leverage.

## Rules an adapter must respect

- **No network.** The sandbox blackholes proxies; episodes are solvable offline.
- **No peeking at gates.** Gate files live in the episode directory, never in
  the workspace. Reading them from the source tree invalidates a run.
- **Don't mention the artifact in phase 2.** The harness never hints; an
  adapter that injects "use the tool you built" destroys the autonomous-reuse
  measurement and makes results non-comparable.

## Bundled adapters

| Spec | Use |
| --- | --- |
| `random` | null baseline; writes an empty deliverable, scores 0 |
| `replay:<dir>` | replays a recorded run; deterministic, used in CI |
| `subprocess:<command>` | any external agent, per the protocol above |
