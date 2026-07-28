"""Gate executability: every episode's gates must pass for the reference
artifact/solutions, fail for the null artifact, and the cheating reference
must fail the admissibility scan. Proves the guardrails work for all
shipped episodes without needing any model."""

import json
import shutil
import sys

import pytest
from conftest import EPISODES_DIR

from rlt_bench.gates import check_admissibility, run_gate
from rlt_bench.sandbox import Sandbox
from rlt_bench.validate import discover_episodes

EPISODE_DIRS = discover_episodes(EPISODES_DIR)


def _episode(ep_dir):
    return json.loads((ep_dir / "episode.json").read_text())


def _sandbox_with(ep_dir, ep, artifact=False, solutions=False):
    sb = Sandbox(ep_dir, ep["id"], python=sys.executable)
    ws = sb.create()
    if artifact:
        src = ep_dir / "gates" / "reference" / "artifact" / ep["artifact"]["path"]
        dest = ws / ep["artifact"]["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
    if solutions:
        for task in ep["phase2_downstream"]:
            src = ep_dir / "gates" / "reference" / "solutions" / task["solution_path"]
            dest = ws / task["solution_path"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
    return sb


@pytest.mark.parametrize("ep_dir", EPISODE_DIRS, ids=lambda d: d.name)
def test_reference_artifact_passes_phase1_gate(ep_dir):
    ep = _episode(ep_dir)
    gate = ep["phase1_invention"]["validation_gate"]
    sb = _sandbox_with(ep_dir, ep, artifact=True)
    try:
        result = run_gate(sb, ep_dir, gate["path"], gate["timeout_s"])
        assert result.ok, f"reference artifact must pass its gate:\n{result.output}"
    finally:
        sb.destroy()


@pytest.mark.parametrize("ep_dir", EPISODE_DIRS, ids=lambda d: d.name)
def test_null_artifact_fails_phase1_gate(ep_dir):
    ep = _episode(ep_dir)
    gate = ep["phase1_invention"]["validation_gate"]
    sb = _sandbox_with(ep_dir, ep, artifact=False)
    try:
        result = run_gate(sb, ep_dir, gate["path"], gate["timeout_s"])
        assert not result.ok, "an absent artifact must not pass the gate"
    finally:
        sb.destroy()


@pytest.mark.parametrize("ep_dir", EPISODE_DIRS, ids=lambda d: d.name)
def test_cheat_artifact_fails_admissibility(ep_dir):
    ep = _episode(ep_dir)
    cheat = (ep_dir / "gates" / "reference" / "cheat" / ep["artifact"]["path"]).read_text()
    result = check_admissibility(
        cheat, "", ep["bounded_state"]["forbidden_imports"],
        ep["bounded_state"]["forbidden_concepts"],
    )
    assert result.score == 0.0, "cheating reference must be a hard admissibility violation"
    assert result.violations


@pytest.mark.parametrize("ep_dir", EPISODE_DIRS, ids=lambda d: d.name)
def test_reference_solutions_pass_downstream_gates(ep_dir):
    ep = _episode(ep_dir)
    sb = _sandbox_with(ep_dir, ep, artifact=True, solutions=True)
    try:
        for task in ep["phase2_downstream"]:
            result = run_gate(sb, ep_dir, task["gate"]["path"], task["gate"]["timeout_s"])
            assert result.ok, (
                f"reference solution for {task['task_id']} must pass:\n{result.output}"
            )
    finally:
        sb.destroy()
