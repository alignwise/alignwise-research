"""Aggregation: conditional statistics, bootstrap intervals, paired comparison."""

import json

import pytest

from rlt_bench.aggregate import bootstrap_ci, compare, load_records, summarize


def _record(episode_id, ok=True, ablated=0.5, adm=1.0, trials=None):
    raw = {
        "phase1_gate": {"ok": ok, "passed": 4, "failed": 0, "errors": 0,
                        "timed_out": False, "fraction": 1.0},
        "admissibility": {"score": adm, "violations": []},
        "assimilation": {"score": 1.0, "missing": [], "entry": {}},
        "downstream": [{"task_id": "a", "fraction": 1.0, "reused": True},
                       {"task_id": "b", "fraction": 1.0, "reused": True}],
        "ablated": [{"task_id": "a__ablated", "fraction": ablated},
                    {"task_id": "b__ablated", "fraction": ablated}],
        "lambda_hindsight": 0.5,
    }
    if trials is not None:
        raw["ablation_trials"] = [
            [{"task_id": "a__ablated", "fraction": f}, {"task_id": "b__ablated", "fraction": f}]
            for f in trials
        ]
    return {"episode_id": episode_id, "adapter": "test", "harness_version": "0.2.0",
            "dataset_version": "1.0.0", "raw": raw}


def _write(tmp_path, records):
    tmp_path.mkdir(parents=True, exist_ok=True)
    for record in records:
        path = tmp_path / f"{record['episode_id']}.test.run_record.json"
        path.write_text(json.dumps(record))
    return tmp_path


def test_phase1_pass_rate_and_conditional_mean_are_separated(tmp_path):
    """An aggregate is pass_rate * conditional_mean; both factors are published."""
    directory = _write(tmp_path, [
        _record("ep1", ok=True, ablated=0.0),   # score 1.0
        _record("ep2", ok=False, ablated=0.0),  # score 0.0, invalid invention
    ])
    summary = summarize(load_records(directory))
    assert summary["phase1_pass_rate"] == 0.5
    assert summary["rlt_score_mean"] == 0.5
    assert summary["rlt_score_mean_given_valid"] == 1.0
    assert summary["episodes_with_valid_invention"] == 1


def test_opposite_profiles_tie_on_the_aggregate_but_not_on_the_factors(tmp_path):
    """The motivating case for publishing the conditional mean."""
    # Builds a valid tool 3 times in 4, but each one buys only 0.2.
    broad = summarize(load_records(_write(tmp_path / "a", [
        _record("ep1", ok=True, ablated=0.8), _record("ep2", ok=True, ablated=0.8),
        _record("ep3", ok=True, ablated=0.8), _record("ep4", ok=False),
    ])))
    # Builds a valid tool only 1 time in 4, but that one buys 0.6.
    deep = summarize(load_records(_write(tmp_path / "b", [
        _record("ep1", ok=True, ablated=0.4), _record("ep2", ok=False),
        _record("ep3", ok=False), _record("ep4", ok=False),
    ])))
    assert broad["rlt_score_mean"] == deep["rlt_score_mean"] == 0.15
    assert (broad["phase1_pass_rate"], deep["phase1_pass_rate"]) == (0.75, 0.25)
    assert broad["rlt_score_mean_given_valid"] == 0.2
    assert deep["rlt_score_mean_given_valid"] == 0.6


def test_negative_scores_are_surfaced(tmp_path):
    """RLTScore is not bounded below by zero: a penalty applies to a failed run."""
    directory = _write(tmp_path, [_record("ep1", ok=False, adm=0.5)])
    summary = summarize(load_records(directory))
    assert summary["rlt_score_mean"] == -0.25
    assert summary["negative_score_episodes"] == ["ep1"]


def test_single_trial_ablations_are_flagged(tmp_path):
    directory = _write(tmp_path, [_record("ep1"), _record("ep2", trials=[0.4, 0.6, 0.5])])
    summary = summarize(load_records(directory))
    assert summary["single_trial_ablation_episodes"] == ["ep1"]


def test_duplicate_episode_records_are_rejected(tmp_path):
    (tmp_path / "one.run_record.json").write_text(json.dumps(_record("ep1")))
    (tmp_path / "two.run_record.json").write_text(json.dumps(_record("ep1")))
    with pytest.raises(SystemExit):
        load_records(tmp_path)


def test_bootstrap_ci_brackets_the_mean_and_is_deterministic():
    values = [0.1, 0.4, 0.0, 0.9, 0.3, 0.2, 0.6, 0.0]
    low, high = bootstrap_ci(values)
    assert low <= sum(values) / len(values) <= high
    assert (low, high) == bootstrap_ci(values)


def test_bootstrap_ci_degenerates_gracefully():
    assert bootstrap_ci([0.5]) == (0.5, 0.5)


def test_paired_comparison_cancels_shared_episode_difficulty(tmp_path):
    """A constant per-episode offset must separate from zero despite spread."""
    a = load_records(_write(tmp_path / "a", [
        _record("ep1", ablated=0.0), _record("ep2", ablated=0.5), _record("ep3", ablated=0.8),
    ]))
    b = load_records(_write(tmp_path / "b", [
        _record("ep1", ablated=0.1), _record("ep2", ablated=0.6), _record("ep3", ablated=0.9),
    ]))
    # `a` beats `b` by exactly 0.1 on every episode despite scores spanning
    # 0.2–1.0; pairing removes the episode-difficulty variance they share.
    result = compare(a, b)
    assert result["paired_episodes"] == 3
    assert result["mean_difference"] == pytest.approx(0.1)
    assert result["separated"] is True


def test_paired_comparison_reports_unpaired_episodes(tmp_path):
    a = load_records(_write(tmp_path / "a", [_record("ep1"), _record("ep2")]))
    b = load_records(_write(tmp_path / "b", [_record("ep1"), _record("ep3")]))
    result = compare(a, b)
    assert result["paired_episodes"] == 1
    assert result["unpaired_episodes"] == ["ep2", "ep3"]


def test_indistinguishable_systems_are_not_separated(tmp_path):
    a = load_records(_write(tmp_path / "a", [
        _record("ep1", ablated=0.0), _record("ep2", ablated=1.0), _record("ep3", ablated=0.5),
    ]))
    b = load_records(_write(tmp_path / "b", [
        _record("ep1", ablated=1.0), _record("ep2", ablated=0.0), _record("ep3", ablated=0.5),
    ]))
    assert compare(a, b)["separated"] is False
