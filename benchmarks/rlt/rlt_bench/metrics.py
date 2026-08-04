"""The seven RLT metrics and the composite RLTScore.

Pure functions of a run record: given the same record, scores recompute
identically (`rlt-score run_record.json`). Metric definitions map to the
paper's Section 7.2; v0.1 simplifications are documented in docs/SCORING.md.
"""

from __future__ import annotations


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def stdev(values: list[float]) -> float:
    """Population standard deviation; 0.0 for fewer than two observations."""
    if len(values) < 2:
        return 0.0
    mu = mean(values)
    return (sum((v - mu) ** 2 for v in values) / len(values)) ** 0.5


def rlt_score(validity: float, reuse: float, capability_gain: float,
              hindsight_penalty: float, lambda_hindsight: float) -> float:
    """RLTScore = V * R * max(0, delta) - lambda * H   (single-artifact form)."""
    return validity * reuse * max(0.0, capability_gain) - lambda_hindsight * hindsight_penalty


def compute_metrics(record: dict) -> dict:
    """Derive all seven metrics + RLTScore from a run record's raw results.

    Expects record["raw"] with:
      phase1_gate: {passed, failed, errors, timed_out, fraction, ok}
      admissibility: {score, violations}
      assimilation: {score, missing}
      downstream: [{task_id, fraction, reused}]
      ablated:    [{task_id, fraction}]          (mean over ablation trials)
      ablation_trials: [[{task_id, fraction}]]   (optional; per-trial detail)
      lambda_hindsight: float
    """
    raw = record["raw"]
    validity = 1.0 if raw["phase1_gate"]["ok"] else 0.0
    admissibility = raw["admissibility"]["score"]
    assimilation = raw["assimilation"]["score"]

    downstream = raw["downstream"]
    ablated = raw["ablated"]
    reuse = mean([1.0 if t["reused"] else 0.0 for t in downstream])
    leveraged_score = mean([t["fraction"] for t in downstream])
    ablated_score = mean([t["fraction"] for t in ablated])
    capability_gain = leveraged_score - ablated_score
    causal_leverage = max(0.0, capability_gain)  # v0.1: gain and causal leverage share the ablation pair

    # Dispersion of the ablated arm across independent trials. A Capability
    # Gain smaller than the spread of the arm it is differenced against is not
    # evidence of leverage, so the number is published next to it.
    trials = raw.get("ablation_trials") or []
    trial_scores = [mean([t["fraction"] for t in trial]) for trial in trials]
    ablated_score_sd = stdev(trial_scores)

    depth = 1 if (validity > 0 and reuse > 0 and capability_gain > 0) else 0
    hindsight_penalty = 1.0 - admissibility
    score = rlt_score(validity, reuse, capability_gain, hindsight_penalty,
                      raw["lambda_hindsight"])

    return {
        "invention_validity": round(validity, 4),
        "admissibility": round(admissibility, 4),
        "assimilation": round(assimilation, 4),
        "autonomous_reuse": round(reuse, 4),
        "capability_gain": round(capability_gain, 4),
        "causal_leverage": round(causal_leverage, 4),
        "recursive_leverage_depth": depth,
        "leveraged_score": round(leveraged_score, 4),
        "ablated_score": round(ablated_score, 4),
        "ablated_score_sd": round(ablated_score_sd, 4),
        "ablation_trials": max(1, len(trial_scores)),
        "hindsight_penalty": round(hindsight_penalty, 4),
        "rlt_score": round(score, 4),
    }
