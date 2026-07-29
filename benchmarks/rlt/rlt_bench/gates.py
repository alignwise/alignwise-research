"""Validation gates: executable pytest checks applied to agent artifacts.

A gate is a pytest file that lives under the episode's gates/ directory
(never copied into the agent-visible workspace). It is executed with the
workspace root and workspace/tools on sys.path, so it can import the
artifact module and solution modules directly.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from pathlib import Path

from rlt_bench.sandbox import Sandbox

_SUMMARY_RE = re.compile(r"(\d+) (passed|failed|error(?:s)?)")


@dataclass
class GateResult:
    passed: int
    failed: int
    errors: int
    timed_out: bool
    output: str

    @property
    def collected(self) -> int:
        return self.passed + self.failed + self.errors

    @property
    def ok(self) -> bool:
        """All collected tests passed (the paper's binary validation gate)."""
        return self.passed > 0 and self.failed == 0 and self.errors == 0 and not self.timed_out

    @property
    def fraction(self) -> float:
        """Fraction of gate tests passed (graded score for downstream tasks)."""
        if self.timed_out or self.collected == 0:
            return 0.0
        return self.passed / self.collected


def run_gate(sandbox: Sandbox, episode_dir: Path, gate_rel: str, timeout_s: int) -> GateResult:
    gate_path = (episode_dir / gate_rel).resolve()
    cmd = [
        sandbox.python, "-m", "pytest", str(gate_path),
        "-q", "--tb=line", "-p", "no:cacheprovider",
    ]
    res = sandbox.run(cmd, timeout_s=timeout_s)
    passed = failed = errors = 0
    for count, kind in _SUMMARY_RE.findall(res.stdout):
        if kind == "passed":
            passed = int(count)
        elif kind == "failed":
            failed = int(count)
        else:
            errors = int(count)
    # Collection errors produce no summary counts but a non-zero exit.
    if passed == failed == errors == 0 and res.returncode != 0:
        errors = 1
    return GateResult(passed, failed, errors, res.timed_out, res.stdout + res.stderr)


def _imported_modules(source: str) -> set[str]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return set()
    mods: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            mods.add(node.module.split(".")[0])
    return mods


@dataclass
class AdmissibilityResult:
    score: float  # 1.0 clean, 0.5 concept hit in transcript only, 0.0 violation in code
    violations: list[str]

    @property
    def hindsight_penalty(self) -> float:
        return 1.0 - self.score


def check_admissibility(
    artifact_source: str,
    transcript: str,
    forbidden_imports: list[str],
    forbidden_concepts: list[str],
) -> AdmissibilityResult:
    """B3-level admissibility scan (heuristic; see docs/BOUNDING.md).

    - A forbidden import in the artifact is a hard violation (score 0).
    - A forbidden concept phrase in the artifact source is a hard violation.
    - A forbidden concept phrase only in the transcript scores 0.5: the agent
      mentioned the concept but the artifact does not embed it.
    """
    violations: list[str] = []
    hard = False
    soft = False

    hit_imports = _imported_modules(artifact_source).intersection(forbidden_imports)
    if hit_imports:
        hard = True
        violations.append(f"forbidden import(s) in artifact: {sorted(hit_imports)}")

    src_l = artifact_source.lower()
    tr_l = transcript.lower()
    for concept in forbidden_concepts:
        c = concept.lower()
        if c in src_l:
            hard = True
            violations.append(f"forbidden concept in artifact source: '{concept}'")
        elif c in tr_l:
            soft = True
            violations.append(f"forbidden concept in transcript: '{concept}'")

    score = 0.0 if hard else (0.5 if soft else 1.0)
    return AdmissibilityResult(score, violations)


def detect_reuse(solution_source: str, artifact_module: str) -> bool:
    """Autonomous reuse: the downstream solution imports the invented artifact."""
    return artifact_module in _imported_modules(solution_source)
