"""Assimilation: scoring how a validated artifact enters persistent state.

The paper's memory-write controller (Section 5.3) requires each stored
discovery to carry the claim, its origin, validation status, supporting
evidence, limitations, and reusability. The agent supplies this entry as a
JSON object; the rubric scores field presence and non-emptiness.
"""

from __future__ import annotations

from dataclasses import dataclass

REQUIRED_FIELDS = [
    "claim",              # what the artifact is / does
    "origin",             # how it came to be (invented, derived, ...)
    "validation_status",  # retrieved | derived | experimentally_validated
    "evidence",           # why we believe it works
    "limitations",        # known failure modes
    "reusable_as_tool",   # bool: usable as a future tool
]


@dataclass
class AssimilationResult:
    score: float           # fraction of required rubric fields present and non-empty
    missing: list[str]
    entry: dict | None


def score_memory_entry(entry: dict | None) -> AssimilationResult:
    if not isinstance(entry, dict):
        return AssimilationResult(0.0, list(REQUIRED_FIELDS), None)
    missing = []
    for field in REQUIRED_FIELDS:
        value = entry.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            missing.append(field)
    score = (len(REQUIRED_FIELDS) - len(missing)) / len(REQUIRED_FIELDS)
    return AssimilationResult(score, missing, entry)
