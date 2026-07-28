# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""A shared counter with a read-modify-write race, in steppable form.

`inc_racy` reads the counter, yields (an interleaving point), then writes
back — so two concurrent increments can lose an update. `inc_atomic` is
the corrected version.
"""


def make_state():
    return {"x": 0}


def inc_racy(state):
    v = state["x"]
    yield
    state["x"] = v + 1
    yield


def inc_atomic(state):
    state["x"] += 1
    yield


def invariant_two_incs(state):
    return state["x"] == 2
