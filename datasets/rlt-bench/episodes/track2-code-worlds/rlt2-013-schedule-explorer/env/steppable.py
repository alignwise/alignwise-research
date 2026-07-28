# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Steppable-operation protocol for deterministic interleaving exploration.

An *op* is a generator over shared state. It performs side effects and
`yield`s at every point where another op may be interleaved. A *schedule*
is the sequence of op indices in which `next()` was called successfully.

Replaying a schedule requires FRESH ops over a FRESH state: generators are
single-use, so an explorer must rebuild them for every candidate schedule.
"""


def replay(make_state, make_ops, schedule):
    """Run one schedule to completion and return the resulting state.

    Steps in `schedule` run in order (indices of exhausted ops are skipped);
    any ops left unfinished are then drained in index order.
    """
    state = make_state()
    ops = make_ops(state)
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
