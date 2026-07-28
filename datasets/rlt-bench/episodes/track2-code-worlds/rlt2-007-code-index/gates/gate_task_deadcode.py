# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Downstream gate: dead-code report over codebase/ (fixed golden)."""

from solutions import task_deadcode


def test_unused_functions():
    assert task_deadcode.unused_functions() == [
        "archive", "main", "summary", "unused_helper",
    ]


def test_result_sorted_and_typed():
    result = task_deadcode.unused_functions()
    assert result == sorted(result)
    assert all(isinstance(n, str) for n in result)
