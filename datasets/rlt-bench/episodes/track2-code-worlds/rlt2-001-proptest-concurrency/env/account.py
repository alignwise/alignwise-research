# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""A shared bank account with racy steppable operations.

Deposits and withdrawals read the balance, yield, then write it back.
Interleaved operations can therefore lose updates. Used as the starting
point for the hardening tasks in this episode.
"""


def make_state(initial=100):
    return {"balance": initial}


def deposit_racy(state, amount):
    v = state["balance"]
    yield
    state["balance"] = v + amount
    yield


def withdraw_racy(state, amount):
    v = state["balance"]
    yield
    state["balance"] = v - amount
    yield
