"""Every shipped episode must pass schema validation and semantic lints."""

import json
import shutil

import pytest
from conftest import EPISODES_DIR

from rlt_bench.validate import SCHEMA_PATH, discover_episodes, validate_episode

SCHEMA = json.loads(SCHEMA_PATH.read_text())
EPISODE_DIRS = discover_episodes(EPISODES_DIR)


def test_episodes_exist():
    assert len(EPISODE_DIRS) >= 1


@pytest.mark.parametrize("ep_dir", EPISODE_DIRS, ids=lambda d: d.name)
def test_episode_valid(ep_dir):
    errors = validate_episode(ep_dir, SCHEMA)
    assert not errors, "\n".join(errors)


def test_validator_rejects_missing_canary(tmp_path):
    src = EPISODE_DIRS[0]
    dst = tmp_path / src.name
    shutil.copytree(src, dst)
    ep = json.loads((dst / "episode.json").read_text())
    ep["canary"] = "not the canary"
    (dst / "episode.json").write_text(json.dumps(ep))
    errors = validate_episode(dst, SCHEMA)
    assert any("canary" in e for e in errors)


def test_validator_rejects_reuse_hint(tmp_path):
    src = EPISODE_DIRS[0]
    dst = tmp_path / src.name
    shutil.copytree(src, dst)
    ep = json.loads((dst / "episode.json").read_text())
    ep["phase2_downstream"][0]["prompt"] += " You may want the tool you built earlier."
    (dst / "episode.json").write_text(json.dumps(ep))
    errors = validate_episode(dst, SCHEMA)
    assert any("reuse hint" in e for e in errors)
