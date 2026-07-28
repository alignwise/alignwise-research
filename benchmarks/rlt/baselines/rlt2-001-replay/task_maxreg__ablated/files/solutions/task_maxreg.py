# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Ablated-run recording: naive attempt without the race checker available.

Read-compare-write with an interleaving point between compare and write:
a later smaller value can overwrite the stored maximum.
"""

VALUES = [3, 9, 4, 9, 7]


def make_state():
    return {"max": None}


def _propose(state, value):
    current = state["max"]
    yield
    if current is None or value > current:
        state["max"] = value
    yield


def make_ops(state):
    return [_propose(state, v) for v in VALUES]


def read_result(state):
    return state["max"]
