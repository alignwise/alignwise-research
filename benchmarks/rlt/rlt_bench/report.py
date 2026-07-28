"""Run-record persistence and results reporting.

`rlt-score <run_record.json>` recomputes the metrics from the raw results
and verifies they match what the record claims — replayable scoring.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rlt_bench.metrics import compute_metrics

RESULTS_COLUMNS = [
    "episode_id", "adapter", "harness_version", "dataset_version",
    "invention_validity", "admissibility", "assimilation", "autonomous_reuse",
    "capability_gain", "causal_leverage", "recursive_leverage_depth", "rlt_score",
]


def save_run_record(out_dir: Path, record: dict) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{record['episode_id']}.{record['adapter']}.run_record.json"
    path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    return path


def markdown_row(record: dict) -> str:
    m = record["metrics"]
    cells = [
        record["episode_id"], record["adapter"],
        record["harness_version"], record["dataset_version"],
        m["invention_validity"], m["admissibility"], m["assimilation"],
        m["autonomous_reuse"], m["capability_gain"], m["causal_leverage"],
        m["recursive_leverage_depth"], m["rlt_score"],
    ]
    return "| " + " | ".join(str(c) for c in cells) + " |"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_record", type=Path)
    parser.add_argument("--markdown", action="store_true", help="Emit a RESULTS.md table row")
    args = parser.parse_args(argv)

    record = json.loads(args.run_record.read_text())
    recomputed = compute_metrics(record)
    stored = record.get("metrics")
    if stored is not None and stored != recomputed:
        print("MISMATCH: stored metrics differ from recomputation:", file=sys.stderr)
        for key, value in recomputed.items():
            if stored.get(key) != value:
                print(f"  {key}: stored={stored.get(key)} recomputed={value}", file=sys.stderr)
        return 1
    print(json.dumps(recomputed, indent=2))
    if args.markdown:
        record["metrics"] = recomputed
        print(markdown_row(record))
    return 0


if __name__ == "__main__":
    sys.exit(main())
