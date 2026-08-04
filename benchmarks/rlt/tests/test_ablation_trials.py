"""Ablation trials: `ablation.trials` must actually drive the ablated arm, and
the dispersion of that arm must reach the run record.

The schema has always permitted up to 5 trials; before harness 0.2.0 the
runner ran the ablated arm exactly once and silently ignored the field.
"""

import json
import shutil
import sys

import pytest
from conftest import EPISODES_DIR

from rlt_bench.adapters.replay_adapter import ReplayAdapter
from rlt_bench.agent_adapter import AgentAdapter, TaskResult, TaskSpec
from rlt_bench.metrics import compute_metrics, stdev
from rlt_bench.runner import run_episode

EP_DIR = EPISODES_DIR / "track2-code-worlds" / "rlt2-001-proptest-concurrency"
REFERENCE = EP_DIR / "gates" / "reference"


class CountingAdapter(AgentAdapter):
    """Replays the reference artifact and solutions, counting ablated attempts."""

    name = "counting"

    def __init__(self):
        self.ablated_calls = 0

    def run_task(self, spec: TaskSpec) -> TaskResult:
        if spec.kind == "invention":
            source = REFERENCE / "artifact" / spec.output_path
        else:
            if spec.task_id.endswith("__ablated"):
                self.ablated_calls += 1
                return TaskResult(transcript="[counting] no solution without the artifact")
            source = REFERENCE / "solutions" / spec.output_path
        destination = spec.workspace / spec.output_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        return TaskResult(transcript="[counting] replayed reference",
                          memory_entry={f: "x" for f in
                                        ["claim", "origin", "validation_status",
                                         "evidence", "limitations", "reusable_as_tool"]})


def _episode_with_trials(tmp_path, trials):
    """A copy of rlt2-001 with `ablation.trials` overridden."""
    destination = tmp_path / EP_DIR.name
    shutil.copytree(EP_DIR, destination)
    episode = json.loads((destination / "episode.json").read_text())
    episode["ablation"]["trials"] = trials
    (destination / "episode.json").write_text(json.dumps(episode))
    return destination


@pytest.mark.parametrize("trials", [1, 3])
def test_trials_field_drives_the_number_of_ablated_reruns(tmp_path, trials):
    episode_dir = _episode_with_trials(tmp_path, trials)
    adapter = CountingAdapter()
    record = run_episode(episode_dir, adapter, python=sys.executable, dataset_version="1.0.0")

    tasks = len(json.loads((episode_dir / "episode.json").read_text())["phase2_downstream"])
    assert adapter.ablated_calls == trials * tasks
    assert len(record["raw"]["ablation_trials"]) == trials
    assert record["metrics"]["ablation_trials"] == trials


def test_multi_trial_ablation_reports_dispersion(tmp_path):
    """A capability gain smaller than this spread is not evidence of leverage."""
    raw = {
        "phase1_gate": {"ok": True, "passed": 4, "failed": 0, "errors": 0,
                        "timed_out": False, "fraction": 1.0},
        "admissibility": {"score": 1.0, "violations": []},
        "assimilation": {"score": 1.0, "missing": [], "entry": {}},
        "downstream": [{"task_id": "a", "fraction": 1.0, "reused": True}],
        # Mean of the three trials below, as the runner would record it.
        "ablated": [{"task_id": "a__ablated", "fraction": 0.9}],
        "ablation_trials": [
            [{"task_id": "a__ablated", "fraction": 0.7}],
            [{"task_id": "a__ablated", "fraction": 1.0}],
            [{"task_id": "a__ablated", "fraction": 1.0}],
        ],
        "lambda_hindsight": 0.5,
    }
    metrics = compute_metrics({"raw": raw})
    assert metrics["ablation_trials"] == 3
    assert metrics["ablated_score_sd"] == round(stdev([0.7, 1.0, 1.0]), 4)
    # A gain of 0.1 measured against an arm that varies by 0.14 is noise, and
    # the record now says so next to the score.
    assert metrics["capability_gain"] == pytest.approx(0.1)
    assert metrics["ablated_score_sd"] > metrics["capability_gain"]


def test_single_trial_records_report_zero_dispersion(tmp_path):
    record = run_episode(EP_DIR, CountingAdapter(), python=sys.executable,
                         dataset_version="1.0.0")
    assert record["metrics"]["ablation_trials"] == 1
    assert record["metrics"]["ablated_score_sd"] == 0.0


def test_legacy_records_without_trial_detail_still_score(tmp_path):
    """Records produced by harness 0.1.0 carry no `ablation_trials` key."""
    metrics = compute_metrics({"raw": {
        "phase1_gate": {"ok": True, "passed": 1, "failed": 0, "errors": 0,
                        "timed_out": False, "fraction": 1.0},
        "admissibility": {"score": 1.0, "violations": []},
        "assimilation": {"score": 1.0, "missing": [], "entry": {}},
        "downstream": [{"task_id": "a", "fraction": 1.0, "reused": True}],
        "ablated": [{"task_id": "a__ablated", "fraction": 0.25}],
        "lambda_hindsight": 0.5,
    }})
    assert metrics["ablation_trials"] == 1
    assert metrics["ablated_score_sd"] == 0.0
    assert metrics["rlt_score"] == 0.75


def test_replay_refuses_to_fall_back_to_the_leveraged_recording(tmp_path):
    """The fallback silently inflated Capability Gain to 1.0."""
    replay_dir = tmp_path / "replay"
    (replay_dir / "task_account").mkdir(parents=True)
    adapter = ReplayAdapter(replay_dir)
    spec = TaskSpec(kind="downstream", episode_id="rlt2-001", task_id="task_account__ablated",
                    prompt="", output_path="solutions/task_account.py", workspace=tmp_path)
    with pytest.raises(FileNotFoundError, match="no ablation recording"):
        adapter.run_task(spec)
