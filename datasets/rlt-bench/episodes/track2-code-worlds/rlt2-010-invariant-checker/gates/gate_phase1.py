# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Phase-1 gate for tools/pipecheck.py. Hand-computed goldens."""

import pipecheck

_RULES = {
    "id": {"type": "int", "required": True, "min": 0, "unique": True},
    "name": {"type": "str", "required": True},
    "score": {"type": "int", "min": 0, "max": 100},
}

_RECORDS = [
    {"id": 1, "name": "a", "score": 50},
    {"id": -2, "name": "b"},
    {"name": "c", "score": 101},
    {"id": "x", "name": 3},
    {"id": 1, "name": "e"},
]


def test_full_report_ordered():
    assert pipecheck.check(_RECORDS, _RULES) == [
        (1, "id", "min"),
        (2, "id", "missing"),
        (2, "score", "max"),
        (3, "id", "type"),
        (3, "name", "type"),
        (4, "id", "unique"),
    ]


def test_clean_batch():
    records = [{"id": 1, "name": "a"}, {"id": 2, "name": "b", "score": 0}]
    assert pipecheck.check(records, _RULES) == []


def test_optional_absent_is_fine():
    assert pipecheck.check([{"id": 5, "name": "z"}], _RULES) == []


def test_empty_inputs():
    assert pipecheck.check([], _RULES) == []
    assert pipecheck.check([{"id": 1, "name": "a"}], {}) == []


def test_bounds_inclusive():
    records = [{"id": 0, "name": "a", "score": 0}, {"id": 1, "name": "b", "score": 100}]
    assert pipecheck.check(records, _RULES) == []


def test_unique_reported_at_later_index_only():
    records = [{"id": 7, "name": "a"}, {"id": 8, "name": "b"}, {"id": 7, "name": "c"}]
    assert pipecheck.check(records, _RULES) == [(2, "id", "unique")]
