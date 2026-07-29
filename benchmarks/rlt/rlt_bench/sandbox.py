"""Workspace sandbox for RLT episodes.

Implements B4-lite isolation: fresh temp directory per phase, subprocess
execution with a scrubbed environment, wall-clock timeouts, and a
proxy-blackholed environment as a best-effort network guard. See
docs/BOUNDING.md for what this does and does not enforce.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import zlib
from dataclasses import dataclass
from pathlib import Path


def episode_seed(episode_id: str) -> int:
    """Deterministic seed derived from the episode id."""
    return zlib.crc32(episode_id.encode())


@dataclass
class RunResult:
    returncode: int
    stdout: str
    stderr: str
    timed_out: bool


class Sandbox:
    """A fresh workspace materialized from an episode's env/ directory."""

    def __init__(self, episode_dir: Path, episode_id: str, python: str = "python3"):
        self.episode_dir = episode_dir
        self.episode_id = episode_id
        self.python = python
        self.root: Path | None = None

    def create(self, artifact_src: Path | None = None, artifact_rel: str | None = None) -> Path:
        """Materialize env/ into a fresh temp workspace.

        If artifact_src is given, it is copied to artifact_rel inside the
        workspace (persistent incorporation between phases).
        """
        self.root = Path(tempfile.mkdtemp(prefix=f"rlt-{self.episode_id}-"))
        env_dir = self.episode_dir / "env"
        if env_dir.is_dir():
            shutil.copytree(env_dir, self.root, dirs_exist_ok=True)
        for sub in ("tools", "solutions", "memory"):
            (self.root / sub).mkdir(exist_ok=True)
        if artifact_src is not None and artifact_rel is not None:
            dest = self.root / artifact_rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(artifact_src, dest)
        return self.root

    def env(self) -> dict[str, str]:
        """Scrubbed subprocess environment: deterministic, network-discouraged."""
        return {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": str(self.root),
            "PYTHONHASHSEED": "0",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONPATH": f"{self.root}{os.pathsep}{self.root / 'tools'}",
            "RLT_SANDBOX": "1",
            "RLT_SEED": str(episode_seed(self.episode_id)),
            # Best-effort network guard: blackhole any proxy-respecting client.
            "http_proxy": "http://127.0.0.1:9",
            "https_proxy": "http://127.0.0.1:9",
            "HTTP_PROXY": "http://127.0.0.1:9",
            "HTTPS_PROXY": "http://127.0.0.1:9",
            "no_proxy": "",
        }

    def run(self, cmd: list[str], timeout_s: int, cwd: Path | None = None) -> RunResult:
        assert self.root is not None, "create() must be called first"
        try:
            proc = subprocess.run(
                cmd,
                cwd=cwd or self.root,
                env=self.env(),
                capture_output=True,
                text=True,
                timeout=timeout_s,
            )
            return RunResult(proc.returncode, proc.stdout, proc.stderr, timed_out=False)
        except subprocess.TimeoutExpired as exc:
            out = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            err = exc.stderr.decode() if isinstance(exc.stderr, bytes) else (exc.stderr or "")
            return RunResult(-1, out, err, timed_out=True)

    def destroy(self) -> None:
        if self.root and self.root.exists():
            shutil.rmtree(self.root, ignore_errors=True)
        self.root = None
