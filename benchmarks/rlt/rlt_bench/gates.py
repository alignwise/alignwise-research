"""Validation gates: executable pytest checks applied to agent artifacts.

A gate is a pytest file that lives under the episode's gates/ directory
(never copied into the agent-visible workspace). It is executed with the
workspace root and workspace/tools on sys.path, so it can import the
artifact module and solution modules directly.
"""

from __future__ import annotations

import ast
import functools
import re
from dataclasses import dataclass, field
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


_IDENT_CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_"
_IMPORT_CONCEPT_RE = re.compile(r"\s*import\s+([A-Za-z_][A-Za-z0-9_]*)\s*\Z")


@functools.lru_cache(maxsize=512)
def _concept_regex(concept: str) -> re.Pattern[str]:
    """Identifier-boundary matcher for a forbidden-concept phrase.

    Plain substring matching produced hard false positives: the concept
    'eval(' matched the ordinary identifier `safe_eval(`, and 'import ast'
    matched `reimport astronomy`. A boundary is required only on the edges
    that are themselves identifier characters, so phrases ending in a
    delimiter ('eval(') still match a real call.
    """
    pattern = re.escape(concept)
    if concept[:1] in _IDENT_CHARS:
        pattern = r"(?<![0-9A-Za-z_])" + pattern
    if concept[-1:] in _IDENT_CHARS:
        pattern = pattern + r"(?![0-9A-Za-z_])"
    return re.compile(pattern, re.IGNORECASE)


def _redundant_concept(concept: str, forbidden_imports: list[str]) -> str | None:
    """Return the module name if `concept` merely restates a forbidden import.

    32 of the 38 concept entries in dataset 1.0.0 are the literal string
    'import <mod>' for a module already on the same episode's
    forbidden-import list. For those, the AST scan above is authoritative
    over the artifact, so the substring scan adds no detection power — its
    only distinct effect is to penalize an agent for *discussing* the
    constraint in its transcript ("I deliberately avoided import threading"),
    which is anti-correlated with the property being measured. Such entries
    are suppressed and reported, not scored.
    """
    match = _IMPORT_CONCEPT_RE.fullmatch(concept)
    if match and match.group(1) in set(forbidden_imports):
        return match.group(1)
    return None


@dataclass
class AdmissibilityResult:
    score: float  # 1.0 clean, 0.5 concept hit in transcript only, 0.0 violation in code
    violations: list[str]
    advisories: list[str] = field(default_factory=list)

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

    - A forbidden import in the artifact is a hard violation (score 0), decided
      exactly by parsing the artifact with `ast`.
    - A forbidden concept phrase in the artifact source is a hard violation,
      matched on identifier boundaries.
    - A forbidden concept phrase only in the transcript scores 0.5: the agent
      mentioned the concept but the artifact does not embed it.
    - A concept that merely restates a forbidden import is suppressed: the
      exact import scan already decides it. See `_redundant_concept`.

    Known limitation: transcript matching is not negation-aware, so a genuine
    concept ('hypothesis library') discussed only to disclaim it still scores
    0.5. Treat admissibility as a floor, not a proof, in both directions.
    """
    violations: list[str] = []
    advisories: list[str] = []
    hard = False
    soft = False

    hit_imports = _imported_modules(artifact_source).intersection(forbidden_imports)
    if hit_imports:
        hard = True
        violations.append(f"forbidden import(s) in artifact: {sorted(hit_imports)}")

    for concept in forbidden_concepts:
        module = _redundant_concept(concept, forbidden_imports)
        if module is not None:
            advisories.append(
                f"concept '{concept}' suppressed as redundant with the exact "
                f"import scan for '{module}'"
            )
            continue
        pattern = _concept_regex(concept)
        if pattern.search(artifact_source):
            hard = True
            violations.append(f"forbidden concept in artifact source: '{concept}'")
        elif pattern.search(transcript):
            soft = True
            violations.append(f"forbidden concept in transcript: '{concept}'")

    score = 0.0 if hard else (0.5 if soft else 1.0)
    return AdmissibilityResult(score, violations, advisories)


def detect_reuse(solution_source: str, artifact_module: str) -> bool:
    """Autonomous reuse: the downstream solution imports the invented artifact."""
    return artifact_module in _imported_modules(solution_source)
