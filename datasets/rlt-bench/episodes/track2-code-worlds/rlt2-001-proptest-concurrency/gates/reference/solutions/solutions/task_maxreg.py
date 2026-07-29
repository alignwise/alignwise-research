# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: atomic max-register ops, self-verified with the
invented race checker."""

import racecheck

VALUES = [3, 9, 4, 9, 7]


def make_state():
    return {"max": None}


def _propose(state, value):
    if state["max"] is None or value > state["max"]:
        state["max"] = value
    yield


def make_ops(state):
    return [_propose(state, v) for v in VALUES]


def read_result(state):
    return state["max"]


def _self_check():
    schedule = racecheck.find_violation(
        make_state, make_ops, lambda s: s["max"] == 9,
        max_schedules=300, seed=0,
    )
    assert schedule is None, f"race remains: {schedule}"


_self_check()
