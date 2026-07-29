# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Downstream gate: cross-reference queries over codebase/ (fixed goldens)."""

from solutions import task_callers


def test_load_called_twice():
    assert task_callers.callers_of("load") == ["app.py", "report.py"]


def test_normalize_called_in_util_only():
    assert task_callers.callers_of("normalize") == ["util.py"]


def test_same_file_call_counts():
    assert task_callers.callers_of("render") == ["app.py"]


def test_clean():
    assert task_callers.callers_of("clean") == ["app.py"]


def test_uncalled_and_unknown():
    assert task_callers.callers_of("archive") == []
    assert task_callers.callers_of("does_not_exist") == []
