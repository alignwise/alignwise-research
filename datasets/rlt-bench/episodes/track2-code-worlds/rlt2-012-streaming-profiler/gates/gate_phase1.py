# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Phase-1 gate for tools/streamstat.py: correctness + single-pass streaming."""

import streamstat


def _rows(values):
    """One-shot generator of rows; omits the field where value is None."""
    for v in values:
        yield {} if v is None else {"x": v}


def test_basic_stats():
    result = streamstat.profile(_rows([1, 2, 3, 4]), "x")
    assert result["count"] == 4 and result["valid"] == 4 and result["missing"] == 0
    assert result["min"] == 1 and result["max"] == 4
    assert abs(result["mean"] - 2.5) < 1e-9
    assert abs(result["var"] - 1.25) < 1e-9


def test_missing_and_non_numeric():
    result = streamstat.profile(_rows([1, None, "abc", 3, True]), "x")
    assert result["count"] == 5
    assert result["valid"] == 2, "strings and bools are not numeric"
    assert result["missing"] == 3
    assert abs(result["mean"] - 2.0) < 1e-9


def test_no_valid_values():
    result = streamstat.profile(_rows([None, "z"]), "x")
    assert result["count"] == 2 and result["valid"] == 0 and result["missing"] == 2
    assert result["min"] is None and result["max"] is None
    assert result["mean"] is None and result["var"] is None


def test_empty_feed():
    result = streamstat.profile(iter([]), "x")
    assert result["count"] == 0 and result["valid"] == 0
    assert result["mean"] is None


def test_single_pass_only():
    """The iterable must be consumed exactly once and never re-iterated."""
    state = {"iterations": 0}

    class OneShot:
        def __iter__(self):
            state["iterations"] += 1
            if state["iterations"] > 1:
                raise AssertionError("feed was iterated more than once")
            return iter([{"x": 2.0}, {"x": 4.0}, {"x": 6.0}])

    result = streamstat.profile(OneShot(), "x")
    assert state["iterations"] == 1
    assert abs(result["mean"] - 4.0) < 1e-9
    assert abs(result["var"] - 8.0 / 3.0) < 1e-9


def test_large_stream_precision():
    result = streamstat.profile(_rows(range(100000)), "x")
    assert result["valid"] == 100000
    assert abs(result["mean"] - 49999.5) < 1e-6
