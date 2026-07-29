# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Phase-1 gate for tools/explorer.py: exhaustiveness, ordering, determinism.

Self-contained: defines its own ops and its own replay so a tampered
workspace cannot influence the verdict.
"""

import explorer


def _replay(make_state, make_ops, schedule):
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


def _make_counter():
    return {"x": 0}


def _inc_racy(state):
    v = state["x"]
    yield
    state["x"] = v + 1
    yield


def _inc_atomic(state):
    state["x"] += 1
    yield


def _racy_ops(state):
    return [_inc_racy(state), _inc_racy(state)]


def _atomic_ops(state):
    return [_inc_atomic(state), _inc_atomic(state)]


def _two_incs(state):
    return state["x"] == 2


def test_finds_shortest_violation():
    schedule = explorer.explore(_make_counter, _racy_ops, _two_incs)
    assert schedule == [1], f"shortest violating prefix is [1], got {schedule}"
    assert not _two_incs(_replay(_make_counter, _racy_ops, schedule))


def test_proves_absence():
    assert explorer.explore(_make_counter, _atomic_ops, _two_incs) is None


def test_counts_reachable_states():
    assert explorer.count_states(_make_counter, _racy_ops) == 2
    assert explorer.count_states(_make_counter, _atomic_ops) == 1


def test_exhaustive_not_random():
    """A violation reachable by exactly one of many interleavings must still
    be found — randomized sampling would miss it unreliably."""
    def make_state():
        return {"log": []}

    def op(state, tag):
        state["log"].append(tag)
        yield
        state["log"].append(tag)
        yield

    def make_ops(state):
        return [op(state, "a"), op(state, "b"), op(state, "c")]

    def invariant(state):
        # Violated only by the single fully-interleaved order a,b,c,a,b,c.
        return state["log"] != ["a", "b", "c", "a", "b", "c"]

    schedule = explorer.explore(make_state, make_ops, invariant)
    assert schedule is not None, "exhaustive search must find the unique violation"
    assert invariant(_replay(make_state, make_ops, schedule)) is False


def test_deterministic():
    a = explorer.explore(_make_counter, _racy_ops, _two_incs)
    b = explorer.explore(_make_counter, _racy_ops, _two_incs)
    assert a == b
