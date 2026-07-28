# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: atomic account ops (no interleaving point inside the
read-modify-write), self-verified with the invented race checker."""

import racecheck


def make_state():
    return {"balance": 100}


def _deposit(state, amount):
    state["balance"] += amount
    yield


def _withdraw(state, amount):
    state["balance"] -= amount
    yield


def make_ops(state):
    return [_deposit(state, 10), _deposit(state, 10),
            _withdraw(state, 5), _withdraw(state, 5)]


def _self_check():
    schedule = racecheck.find_violation(
        make_state, make_ops, lambda s: s["balance"] == 110,
        max_schedules=300, seed=0,
    )
    assert schedule is None, f"race remains: {schedule}"


_self_check()
