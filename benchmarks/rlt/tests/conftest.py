import sys
from pathlib import Path

RLT_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = RLT_ROOT.parents[1]
EPISODES_DIR = REPO_ROOT / "datasets" / "rlt-bench" / "episodes"
BASELINES_DIR = RLT_ROOT / "baselines"

sys.path.insert(0, str(RLT_ROOT))
