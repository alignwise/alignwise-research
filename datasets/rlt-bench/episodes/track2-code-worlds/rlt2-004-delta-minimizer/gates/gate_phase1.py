# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Phase-1 gate for tools/ddmin.py."""

import ddmin


def _counting(predicate):
    calls = {"n": 0}

    def wrapped(t):
        calls["n"] += 1
        return predicate(t)

    return wrapped, calls


def _is_one_minimal(result, predicate):
    if not predicate(result):
        return False
    for i in range(len(result)):
        if predicate(result[:i] + result[i + 1:]):
            return False
    return True


def test_substring_predicate():
    result = ddmin.minimize("aaXbbYccXYzz", lambda t: "XY" in t)
    assert result == "XY"


def test_result_one_minimal():
    def pred(t):
        return sum(c.isdigit() for c in t) >= 3

    result = ddmin.minimize("a1b22c333x", pred)
    assert len(result) == 3 and all(c.isdigit() for c in result)
    assert _is_one_minimal(result, pred)


def test_deterministic():
    pred = lambda t: "Q" in t and "R" in t  # noqa: E731
    s = "mmQnnRoopQqRr"
    assert ddmin.minimize(s, pred) == ddmin.minimize(s, pred)


def test_call_budget():
    pred, calls = _counting(lambda t: "NEEDLE" in t)
    s = ("x" * 27) + "NEEDLE" + ("y" * 27)  # 60 chars
    result = ddmin.minimize(s, pred)
    assert result == "NEEDLE"
    assert calls["n"] <= 4000, f"used {calls['n']} predicate calls"


def test_already_minimal_input():
    assert ddmin.minimize("Z", lambda t: "Z" in t) == "Z"
