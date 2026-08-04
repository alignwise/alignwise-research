"""Aggregate run records into a publishable result, with uncertainty.

`rlt-aggregate <dir>` reads every run record in a directory, recomputes each
metric from its raw results, and reports the numbers `RESULTS.md` requires:
the seven metrics, the phase-1 pass rate, the conditional mean RLTScore over
episodes whose invention was valid, and a bootstrap confidence interval over
episodes.

Two statistics deserve explanation.

**Phase-1 pass rate and the conditional mean.** RLTScore is multiplicative in
Invention Validity, so every episode whose phase-1 gate fails contributes
exactly zero. An aggregate is therefore `pass_rate * conditional_mean`, and
two systems with opposite profiles — one that builds valid tools but gains
little from them, one that rarely builds a valid tool but leverages it hard
when it does — can tie. Publishing the factors separately keeps them apart.

**Bootstrap intervals.** Fifteen episodes on a coarse score lattice do not
support fine ranking. The percentile bootstrap over episodes gives the
sampling interval for one system; `--compare` gives the *paired* interval for
a difference, resampling episodes (not systems) so that the episode-difficulty
variance the two systems share cancels.

Usage:
    rlt-aggregate runs/                     # one system
    rlt-aggregate runs/ --compare other/    # paired difference
    rlt-aggregate runs/ --markdown          # a RESULTS.md row
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

from rlt_bench.metrics import compute_metrics, mean

BOOTSTRAP_RESAMPLES = 10000
BOOTSTRAP_SEED = 0

METRIC_KEYS = [
    "invention_validity", "admissibility", "assimilation", "autonomous_reuse",
    "capability_gain", "causal_leverage", "recursive_leverage_depth", "rlt_score",
]


def load_records(path: Path) -> dict[str, dict]:
    """Load run records from a directory (or a single file), keyed by episode."""
    files = sorted(path.glob("*.run_record.json")) if path.is_dir() else [path]
    if not files:
        raise SystemExit(f"no *.run_record.json files under {path}")
    records: dict[str, dict] = {}
    for file in files:
        record = json.loads(file.read_text())
        episode_id = record["episode_id"]
        if episode_id in records:
            raise SystemExit(
                f"duplicate run record for {episode_id}: {file}. One record per "
                f"episode per system; put repeated runs in separate directories."
            )
        record["metrics"] = compute_metrics(record)
        records[episode_id] = record
    return records


def percentile(values: list[float], q: float) -> float:
    """Linearly interpolated percentile of an already-sorted-able sample."""
    if not values:
        return 0.0
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    pos = q * (len(ordered) - 1)
    low = int(pos)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (pos - low)


def bootstrap_ci(values: list[float], alpha: float = 0.05,
                 resamples: int = BOOTSTRAP_RESAMPLES) -> tuple[float, float]:
    """Percentile bootstrap CI for the mean, resampling episodes with replacement."""
    if len(values) < 2:
        return (mean(values), mean(values))
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(values)
    means = [mean([values[rng.randrange(n)] for _ in range(n)]) for _ in range(resamples)]
    return (percentile(means, alpha / 2), percentile(means, 1 - alpha / 2))


def summarize(records: dict[str, dict]) -> dict:
    """The full publishable summary for one system."""
    metrics = [r["metrics"] for r in records.values()]
    scores = [m["rlt_score"] for m in metrics]
    valid = [m["rlt_score"] for m in metrics if m["invention_validity"] > 0]
    low, high = bootstrap_ci(scores)

    summary = {
        "episodes": len(records),
        "phase1_pass_rate": round(mean([m["invention_validity"] for m in metrics]), 4),
        "rlt_score_mean": round(mean(scores), 4),
        "rlt_score_ci95": [round(low, 4), round(high, 4)],
        "rlt_score_mean_given_valid": round(mean(valid), 4) if valid else None,
        "episodes_with_valid_invention": len(valid),
        "rlt_score_min": round(min(scores), 4) if scores else 0.0,
        "rlt_score_max": round(max(scores), 4) if scores else 0.0,
        "negative_score_episodes": sorted(
            eid for eid, r in records.items() if r["metrics"]["rlt_score"] < 0
        ),
        "single_trial_ablation_episodes": sorted(
            eid for eid, r in records.items() if r["metrics"].get("ablation_trials", 1) < 2
        ),
    }
    for key in METRIC_KEYS:
        summary[f"mean_{key}"] = round(mean([m[key] for m in metrics]), 4)
    return summary


def compare(a: dict[str, dict], b: dict[str, dict]) -> dict:
    """Paired bootstrap over the episodes two systems have in common."""
    shared = sorted(set(a) & set(b))
    if not shared:
        raise SystemExit("the two record sets share no episodes; nothing to pair")
    diffs = [a[e]["metrics"]["rlt_score"] - b[e]["metrics"]["rlt_score"] for e in shared]
    low, high = bootstrap_ci(diffs)
    return {
        "paired_episodes": len(shared),
        "unpaired_episodes": sorted(set(a) ^ set(b)),
        "mean_difference": round(mean(diffs), 4),
        "difference_ci95": [round(low, 4), round(high, 4)],
        "separated": bool(low > 0 or high < 0),
        "per_episode_difference": {e: round(d, 4) for e, d in zip(shared, diffs, strict=True)},
    }


def markdown_row(records: dict[str, dict], summary: dict, label: str) -> str:
    any_record = next(iter(records.values()))
    ci = summary["rlt_score_ci95"]
    conditional = summary["rlt_score_mean_given_valid"]
    cells = [
        label,
        any_record.get("harness_version", "?"),
        any_record.get("dataset_version", "?"),
        summary["episodes"],
        summary["mean_invention_validity"],
        summary["mean_admissibility"],
        summary["mean_assimilation"],
        summary["mean_autonomous_reuse"],
        summary["mean_capability_gain"],
        summary["mean_causal_leverage"],
        summary["mean_recursive_leverage_depth"],
        summary["rlt_score_mean"],
        f"[{ci[0]}, {ci[1]}]",
        summary["phase1_pass_rate"],
        "—" if conditional is None else conditional,
    ]
    return "| " + " | ".join(str(c) for c in cells) + " |"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("records", type=Path, help="directory of *.run_record.json files")
    parser.add_argument("--compare", type=Path, help="second record set for a paired bootstrap")
    parser.add_argument("--markdown", action="store_true", help="emit a RESULTS.md row")
    parser.add_argument("--label", default="unnamed system", help="row label for --markdown")
    args = parser.parse_args(argv)

    records = load_records(args.records)
    summary = summarize(records)
    output = {"summary": summary}
    if args.compare:
        output["comparison"] = compare(records, load_records(args.compare))

    print(json.dumps(output, indent=2))
    if args.markdown:
        print()
        print(markdown_row(records, summary, args.label))

    if summary["single_trial_ablation_episodes"]:
        print(
            f"\nnote: {len(summary['single_trial_ablation_episodes'])} episode(s) used a "
            f"single ablation trial, so the ablated arm carries no variance estimate. "
            f"Raise `ablation.trials` for a stochastic agent.",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
