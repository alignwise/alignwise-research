# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Steppable-operation protocol for deterministic interleaving exploration.

An *op* is a generator function taking shared state. It performs side
effects on the state and `yield`s at every point where another op may be
interleaved. A *schedule* is the sequence of op indices in which `next()`
was called. This substrate replaces real threads so concurrency bugs can
be reproduced deterministically.
"""


def run_schedule(state, ops, schedule):
    """Replay a schedule against freshly created op iterators.

    `ops` is a list of already-created generator iterators over `state`.
    Steps listed in `schedule` are executed in order; any ops still
    unfinished afterwards are drained to completion in index order.
    """
    done = [False] * len(ops)
    for i in schedule:
        if 0 <= i < len(ops) and not done[i]:
            try:
                next(ops[i])
            except StopIteration:
                done[i] = True
    for i, it in enumerate(ops):
        while not done[i]:
            try:
                next(it)
            except StopIteration:
                done[i] = True
    return state
