# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Phase-1 gate for tools/statediff.py."""

import statediff


def test_added_removed_changed():
    a = {"x": 1, "y": 2, "z": 3}
    b = {"y": 2, "z": 9, "w": 0}
    patch = statediff.diff(a, b)
    assert patch == {"added": {"w": 0}, "removed": ["x"], "changed": {"z": [3, 9]}}


def test_removed_is_sorted():
    a = {"m": 1, "b": 2, "k": 3}
    patch = statediff.diff(a, {})
    assert patch["removed"] == ["b", "k", "m"]


def test_equal_dicts_empty_patch():
    a = {"x": 1, "nested": {"k": "v"}}
    patch = statediff.diff(a, {"x": 1, "nested": {"k": "v"}})
    assert patch == {"added": {}, "removed": [], "changed": {}}


def test_round_trip():
    cases = [
        ({}, {"a": 1}),
        ({"a": 1}, {}),
        ({"a": 1, "b": {"x": 2}}, {"a": 2, "b": {"x": 3}, "c": None}),
        ({"acc": 0, "mem": {}}, {"acc": -2, "mem": {"a": 4}}),
    ]
    for a, b in cases:
        assert statediff.apply(a, statediff.diff(a, b)) == b


def test_apply_does_not_mutate():
    a = {"x": 1}
    patch = statediff.diff(a, {"x": 2})
    result = statediff.apply(a, patch)
    assert a == {"x": 1} and result == {"x": 2}
