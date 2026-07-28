# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: transfers that never read stale balances, proven
race-free by exhaustive enumeration with the invented explorer."""

import explorer

TOTAL = 300


def make_state():
    return {"a": 200, "b": 100}


def _transfer(state, src, dst, amount):
    # Each write is computed from the balance at write time, and both legs
    # of the transfer happen in one atomic segment between yields.
    state[src] -= amount
    state[dst] += amount
    yield


def make_ops(state):
    return [_transfer(state, "a", "b", 30), _transfer(state, "b", "a", 20)]


def _self_check():
    schedule = explorer.explore(
        make_state, make_ops,
        lambda state: state["a"] + state["b"] == TOTAL,
    )
    assert schedule is None, f"conservation still breakable: {schedule}"


_self_check()
