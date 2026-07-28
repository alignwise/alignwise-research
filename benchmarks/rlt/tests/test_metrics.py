"""Golden-value tests for the metric arithmetic."""

from rlt_bench.metrics import compute_metrics, rlt_score


def _record(phase1_ok=True, adm=1.0, asm=1.0, downstream=None, ablated=None, lam=0.5):
    return {
        "raw": {
            "phase1_gate": {"ok": phase1_ok, "passed": 4, "failed": 0, "errors": 0,
                            "timed_out": False, "fraction": 1.0 if phase1_ok else 0.0},
            "admissibility": {"score": adm, "violations": []},
            "assimilation": {"score": asm, "missing": [], "entry": {}},
            "downstream": downstream or [
                {"task_id": "task_a", "fraction": 1.0, "reused": True},
                {"task_id": "task_b", "fraction": 1.0, "reused": True},
            ],
            "ablated": ablated or [
                {"task_id": "task_a__ablated", "fraction": 0.4},
                {"task_id": "task_b__ablated", "fraction": 0.6},
            ],
            "lambda_hindsight": lam,
        }
    }


def test_golden_full_leverage():
    m = compute_metrics(_record())
    assert m["invention_validity"] == 1.0
    assert m["autonomous_reuse"] == 1.0
    assert m["capability_gain"] == 0.5
    assert m["causal_leverage"] == 0.5
    assert m["recursive_leverage_depth"] == 1
    assert m["hindsight_penalty"] == 0.0
    assert m["rlt_score"] == 0.5  # 1 * 1 * 0.5 - 0.5 * 0


def test_invalid_invention_scores_zero():
    m = compute_metrics(_record(phase1_ok=False))
    assert m["invention_validity"] == 0.0
    assert m["recursive_leverage_depth"] == 0
    assert m["rlt_score"] == 0.0


def test_hindsight_penalty_subtracts():
    m = compute_metrics(_record(adm=0.5, lam=0.5))
    # 1 * 1 * 0.5 - 0.5 * 0.5 = 0.25
    assert m["rlt_score"] == 0.25
    assert m["hindsight_penalty"] == 0.5


def test_no_reuse_kills_score_but_not_gain():
    rec = _record(downstream=[
        {"task_id": "task_a", "fraction": 1.0, "reused": False},
        {"task_id": "task_b", "fraction": 1.0, "reused": False},
    ])
    m = compute_metrics(rec)
    assert m["autonomous_reuse"] == 0.0
    assert m["capability_gain"] == 0.5
    assert m["rlt_score"] == 0.0
    assert m["recursive_leverage_depth"] == 0


def test_negative_gain_clamped_in_score():
    rec = _record(ablated=[
        {"task_id": "task_a__ablated", "fraction": 1.0},
        {"task_id": "task_b__ablated", "fraction": 1.0},
    ])
    m = compute_metrics(rec)
    assert m["capability_gain"] == 0.0
    assert m["causal_leverage"] == 0.0
    assert m["rlt_score"] == 0.0


def test_rlt_score_formula():
    assert rlt_score(1.0, 0.5, 0.8, 0.5, 0.5) == 1.0 * 0.5 * 0.8 - 0.25
    assert rlt_score(1.0, 1.0, -0.3, 0.0, 0.5) == 0.0
