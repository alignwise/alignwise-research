# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Two account transfers whose read-modify-write steps can interleave badly.

Each transfer reads both balances, yields, then writes both back — so a
concurrent transfer's write can be clobbered and money can be created or
destroyed. TOTAL is the invariant the bank is supposed to preserve.
"""

TOTAL = 300


def make_state():
    return {"a": 200, "b": 100}


def _transfer(state, src, dst, amount):
    src_balance = state[src]
    dst_balance = state[dst]
    yield
    state[src] = src_balance - amount
    yield
    state[dst] = dst_balance + amount
    yield


def make_ops(state):
    return [_transfer(state, "a", "b", 30), _transfer(state, "b", "a", 20)]
