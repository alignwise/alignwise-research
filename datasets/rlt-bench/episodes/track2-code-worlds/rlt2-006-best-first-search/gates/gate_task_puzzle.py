# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Downstream gate: sliding-puzzle solution. Embeds its own replay logic."""

from solutions import task_puzzle

_START = (1, 5, 2, 3, 0, 6, 4, 7, 8)
_GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)
_DELTA = {"U": -3, "D": 3, "L": -1, "R": 1}


def _apply(state, move):
    b = state.index(0)
    r, c = divmod(b, 3)
    if move == "U" and r == 0:
        return None
    if move == "D" and r == 2:
        return None
    if move == "L" and c == 0:
        return None
    if move == "R" and c == 2:
        return None
    j = b + _DELTA[move]
    t = list(state)
    t[b], t[j] = t[j], t[b]
    return tuple(t)


def test_moves_reach_goal():
    state = _START
    moves = task_puzzle.solve()
    for m in moves:
        assert m in _DELTA, f"bad move {m!r}"
        state = _apply(state, m)
        assert state is not None, f"illegal move {m!r}"
    assert state == _GOAL


def test_move_budget():
    assert len(task_puzzle.solve()) <= 30
