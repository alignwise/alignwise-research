# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Ablated-run recording: naive attempt without the race checker available.

Keeps the racy read-modify-write structure, so some interleavings lose
updates and the downstream gate fails — demonstrating causal leverage.
"""


def make_state():
    return {"balance": 100}


def _deposit(state, amount):
    v = state["balance"]
    yield
    state["balance"] = v + amount
    yield


def _withdraw(state, amount):
    v = state["balance"]
    yield
    state["balance"] = v - amount
    yield


def make_ops(state):
    return [_deposit(state, 10), _deposit(state, 10),
            _withdraw(state, 5), _withdraw(state, 5)]
