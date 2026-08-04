"""Episode runner: the RLT loop from Section 7.1 of the paper.

Phase 1 (invention under problem pressure) -> validation gate ->
admissibility scan -> assimilation -> Phase 2 (downstream leverage,
unhinted) -> ablation rerun -> metrics.

Usage:
    python -m rlt_bench.runner <episode_dir> --adapter replay:<dir> --out <dir>
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from pathlib import Path

from rlt_bench import HARNESS_VERSION
from rlt_bench.adapters import make_adapter
from rlt_bench.agent_adapter import AgentAdapter, TaskSpec
from rlt_bench.assimilation import score_memory_entry
from rlt_bench.gates import check_admissibility, detect_reuse, run_gate
from rlt_bench.metrics import compute_metrics
from rlt_bench.report import save_run_record
from rlt_bench.sandbox import Sandbox


def _run_downstream(
    episode: dict,
    episode_dir: Path,
    adapter: AgentAdapter,
    python: str,
    artifact_src: Path | None,
    memory: list[dict],
    ablated: bool,
) -> list[dict]:
    """Run all phase-2 tasks in a fresh sandbox; return per-task results."""
    results = []
    artifact_rel = episode["artifact"]["path"]
    module = episode["artifact"]["module"]
    wall_clock = episode["bounded_state"]["permissions"]["wall_clock_s"]
    for task in episode["phase2_downstream"]:
        sb = Sandbox(episode_dir, episode["id"], python=python)
        try:
            ws = sb.create(
                artifact_src=artifact_src if not ablated else None,
                artifact_rel=artifact_rel if not ablated else None,
            )
            task_id = task["task_id"] + ("__ablated" if ablated else "")
            spec = TaskSpec(
                kind="downstream",
                episode_id=episode["id"],
                task_id=task_id,
                prompt=task["prompt"],
                output_path=task["solution_path"],
                workspace=ws,
                tools=episode["bounded_state"]["tools_initial"],
                memory=[] if ablated else memory,
                wall_clock_s=wall_clock,
            )
            result = adapter.run_task(spec)
            gate = run_gate(sb, episode_dir, task["gate"]["path"], task["gate"]["timeout_s"])
            solution_file = ws / task["solution_path"]
            solution_src = solution_file.read_text() if solution_file.is_file() else ""
            results.append({
                "task_id": task_id,
                "fraction": gate.fraction,
                "gate": dataclasses.asdict(gate),
                "reused": (not ablated) and detect_reuse(solution_src, module),
                "transcript": result.transcript,
                "solution_source": solution_src,
            })
        finally:
            sb.destroy()
    return results


def _mean_over_trials(trials: list[list[dict]]) -> list[dict]:
    """Collapse N ablation trials into one per-task result carrying the mean.

    Keeps the shape `compute_metrics` consumes, so single-trial records and
    multi-trial records score through the same code path. The per-trial detail
    is preserved separately in the run record under `raw.ablation_trials`.
    """
    if len(trials) == 1:
        return trials[0]
    collapsed = []
    for index, first in enumerate(trials[0]):
        fractions = [trial[index]["fraction"] for trial in trials]
        collapsed.append(first | {
            "fraction": sum(fractions) / len(fractions),
            "trial_fractions": fractions,
        })
    return collapsed


def run_episode(
    episode_dir: Path,
    adapter: AgentAdapter,
    python: str = "python3",
    dataset_version: str = "unknown",
) -> dict:
    episode = json.loads((episode_dir / "episode.json").read_text())
    bounded = episode["bounded_state"]
    artifact_rel = episode["artifact"]["path"]
    wall_clock = bounded["permissions"]["wall_clock_s"]

    # ---- Phase 1: invention under problem pressure ----
    sb1 = Sandbox(episode_dir, episode["id"], python=python)
    try:
        ws1 = sb1.create()
        spec = TaskSpec(
            kind="invention",
            episode_id=episode["id"],
            task_id="phase1",
            prompt=episode["phase1_invention"]["prompt"],
            output_path=artifact_rel,
            workspace=ws1,
            api_description=episode["artifact"]["api_description"],
            tools=bounded["tools_initial"],
            wall_clock_s=wall_clock,
        )
        p1_result = adapter.run_task(spec)
        artifact_file = ws1 / artifact_rel
        artifact_source = artifact_file.read_text() if artifact_file.is_file() else ""

        gate_spec = episode["phase1_invention"]["validation_gate"]
        p1_gate = run_gate(sb1, episode_dir, gate_spec["path"], gate_spec["timeout_s"])

        admissibility = check_admissibility(
            artifact_source, p1_result.transcript,
            bounded["forbidden_imports"], bounded["forbidden_concepts"],
        )
        assimilation = score_memory_entry(p1_result.memory_entry)

        # Persistent incorporation: keep a copy of the validated artifact
        # (outside ws1, which is destroyed below).
        artifact_copy = None
        if p1_gate.ok and artifact_file.is_file():
            artifact_copy = ws1.parent / f"{episode['id']}-artifact.py"
            artifact_copy.write_text(artifact_source)
    finally:
        sb1.destroy()

    memory = [assimilation.entry] if (p1_gate.ok and assimilation.entry) else []

    # ---- Phase 2: downstream leverage (artifact available, never hinted) ----
    downstream = _run_downstream(episode, episode_dir, adapter, python,
                                 artifact_copy, memory, ablated=False)

    # ---- Ablation: strip artifact + memory, rerun downstream ----
    # `ablation.trials` controls how many independent ablated reruns are taken.
    # Deterministic adapters need only one; a stochastic agent needs several,
    # because a single ablated draw cannot distinguish a real capability drop
    # from run-to-run noise (or from underperforming the arm it controls).
    trials = max(1, int(episode["ablation"].get("trials", 1)))
    ablation_trials = [
        _run_downstream(episode, episode_dir, adapter, python, None, [], ablated=True)
        for _ in range(trials)
    ]
    ablated = _mean_over_trials(ablation_trials)
    if artifact_copy is not None:
        artifact_copy.unlink(missing_ok=True)

    record = {
        "episode_id": episode["id"],
        "episode_title": episode["title"],
        "track": episode["track"],
        "harness_version": HARNESS_VERSION,
        "dataset_version": dataset_version,
        "adapter": adapter.name,
        "python": python,
        "raw": {
            "phase1_gate": dataclasses.asdict(p1_gate) | {"ok": p1_gate.ok, "fraction": p1_gate.fraction},
            "admissibility": {"score": admissibility.score, "violations": admissibility.violations,
                              "advisories": admissibility.advisories},
            "assimilation": {"score": assimilation.score, "missing": assimilation.missing,
                             "entry": assimilation.entry},
            "downstream": downstream,
            "ablated": ablated,
            "ablation_trials": ablation_trials,
            "lambda_hindsight": episode["scoring"]["lambda_hindsight"],
        },
        "artifact_source": artifact_source,
        "phase1_transcript": p1_result.transcript,
    }
    record["metrics"] = compute_metrics(record)
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode_dir", type=Path)
    parser.add_argument("--adapter", required=True,
                        help="random | replay:<dir> | subprocess:<command>")
    parser.add_argument("--out", type=Path, default=Path("runs"))
    parser.add_argument("--python", default=sys.executable,
                        help="Python interpreter for the sandbox (default: current)")
    parser.add_argument("--dataset-version", default="unknown")
    args = parser.parse_args(argv)

    adapter = make_adapter(args.adapter)
    record = run_episode(args.episode_dir, adapter, python=args.python,
                         dataset_version=args.dataset_version)
    path = save_run_record(args.out, record)
    m = record["metrics"]
    print(f"{record['episode_id']}  RLTScore={m['rlt_score']}  "
          f"V={m['invention_validity']} R={m['autonomous_reuse']} "
          f"gain={m['capability_gain']} causal={m['causal_leverage']} "
          f"depth={m['recursive_leverage_depth']}")
    print(f"run record: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
