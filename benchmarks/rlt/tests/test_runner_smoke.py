"""Full-episode smoke test: rlt2-001 through the replay adapter.

No model, no network — deterministic. Asserts the golden RLTScore for the
committed baseline recording and exercises save/rescore round-tripping.
"""

import sys

from conftest import BASELINES_DIR, EPISODES_DIR

from rlt_bench.adapters.random_adapter import RandomAdapter
from rlt_bench.adapters.replay_adapter import ReplayAdapter
from rlt_bench.metrics import compute_metrics
from rlt_bench.report import save_run_record
from rlt_bench.runner import run_episode

EP_DIR = EPISODES_DIR / "track2-code-worlds" / "rlt2-001-proptest-concurrency"
REPLAY_DIR = BASELINES_DIR / "rlt2-001-replay"


def test_replay_baseline_full_leverage(tmp_path):
    record = run_episode(EP_DIR, ReplayAdapter(REPLAY_DIR), python=sys.executable,
                         dataset_version="1.0.0")
    m = record["metrics"]
    assert m["invention_validity"] == 1.0
    assert m["admissibility"] == 1.0
    assert m["assimilation"] == 1.0
    assert m["autonomous_reuse"] == 1.0
    assert m["capability_gain"] > 0.0
    assert m["causal_leverage"] == m["capability_gain"]
    assert m["recursive_leverage_depth"] == 1
    assert m["rlt_score"] == m["capability_gain"]  # V=R=1, H=0

    # Replayable scoring: recomputation from the saved record matches.
    path = save_run_record(tmp_path, record)
    assert path.is_file()
    assert compute_metrics(record) == m


def test_random_adapter_scores_zero(tmp_path):
    record = run_episode(EP_DIR, RandomAdapter(), python=sys.executable,
                         dataset_version="1.0.0")
    m = record["metrics"]
    assert m["invention_validity"] == 0.0
    assert m["recursive_leverage_depth"] == 0
    assert m["rlt_score"] == 0.0
