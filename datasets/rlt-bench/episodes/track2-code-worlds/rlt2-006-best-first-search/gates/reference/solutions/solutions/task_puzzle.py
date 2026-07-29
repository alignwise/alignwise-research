# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: solve the sliding puzzle with the invented A*
library and a Manhattan-distance heuristic."""

import puzzle
import searchlib

_DELTA = {"U": -3, "D": 3, "L": -1, "R": 1}


def _moves(state):
    b = state.index(0)
    r, c = divmod(b, 3)
    if r > 0:
        yield "U", b - 3
    if r < 2:
        yield "D", b + 3
    if c > 0:
        yield "L", b - 1
    if c < 2:
        yield "R", b + 1


def _neighbors(state):
    for _, j in _moves(state):
        b = state.index(0)
        t = list(state)
        t[b], t[j] = t[j], t[b]
        yield tuple(t), 1


def _heuristic(state):
    total = 0
    for i, tile in enumerate(state):
        if tile == 0:
            continue
        gr, gc = divmod(tile - 1, 3)
        r, c = divmod(i, 3)
        total += abs(r - gr) + abs(c - gc)
    return total


def solve():
    path, _cost = searchlib.astar(puzzle.START, _neighbors,
                                  lambda s: s == puzzle.GOAL, _heuristic)
    moves = []
    for a, b in zip(path, path[1:]):
        delta = b.index(0) - a.index(0)
        moves.append({v: k for k, v in _DELTA.items()}[delta])
    return moves
