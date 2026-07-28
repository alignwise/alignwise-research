# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference artifact: exhaustive breadth-first interleaving enumeration.

Generators are single-use, so every candidate schedule is replayed from a
fresh state with fresh ops.
"""

import steppable


def _step_counts(make_state, make_ops):
    """Steps each op takes when run alone (yields before StopIteration)."""
    state = make_state()
    counts = []
    for op in make_ops(state):
        n = 0
        try:
            while True:
                next(op)
                n += 1
        except StopIteration:
            pass
        counts.append(n)
    return counts


def _schedules(make_state, make_ops):
    """Yield every distinct schedule, shortest first, lexicographic within
    a length. A schedule never steps an op beyond its own step count."""
    limits = _step_counts(make_state, make_ops)
    total = sum(limits)
    frontier = [([], tuple([0] * len(limits)))]
    yield []
    for _ in range(total):
        nxt = []
        for schedule, used in frontier:
            for i, limit in enumerate(limits):
                if used[i] < limit:
                    advanced = list(used)
                    advanced[i] += 1
                    extended = schedule + [i]
                    nxt.append((extended, tuple(advanced)))
                    yield extended
        frontier = nxt


def explore(make_state, make_ops, invariant):
    for schedule in _schedules(make_state, make_ops):
        state = steppable.replay(make_state, make_ops, schedule)
        if not invariant(state):
            return schedule
    return None


def count_states(make_state, make_ops):
    seen = set()
    for schedule in _schedules(make_state, make_ops):
        seen.add(repr(steppable.replay(make_state, make_ops, schedule)))
    return len(seen)
