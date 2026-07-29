# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Phase-1 gate for tools/searchlib.py. Self-contained test worlds."""

import searchlib

# 5x5 grid; col 2 is walled except row 2, forcing a detour.
_WALLS = {(0, 2), (1, 2), (3, 2), (4, 2)}


def _neighbors(cell):
    r, c = cell
    for nr, nc in [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]:
        if 0 <= nr < 5 and 0 <= nc < 5 and (nr, nc) not in _WALLS:
            yield (nr, nc), 1


def _manhattan_to(goal):
    return lambda cell: abs(cell[0] - goal[0]) + abs(cell[1] - goal[1])


def test_optimal_path_with_detour():
    goal = (0, 4)
    result = searchlib.astar((0, 0), _neighbors, lambda s: s == goal, _manhattan_to(goal))
    assert result is not None
    path, cost = result
    assert cost == 8, f"optimal detour costs 8, got {cost}"
    assert path[0] == (0, 0) and path[-1] == goal
    for a, b in zip(path, path[1:]):
        assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1, "path must move one cell at a time"
        assert b not in _WALLS


def test_unreachable_returns_none():
    walls_all = {(r, 2) for r in range(5)}

    def neighbors(cell):
        r, c = cell
        for nr, nc in [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]:
            if 0 <= nr < 5 and 0 <= nc < 5 and (nr, nc) not in walls_all:
                yield (nr, nc), 1

    assert searchlib.astar((0, 0), neighbors, lambda s: s == (0, 4), _manhattan_to((0, 4))) is None


def test_max_nodes_cap():
    def neighbors(n):
        yield n + 1, 1
        yield n + 2, 1

    result = searchlib.astar(0, neighbors, lambda n: n >= 10**9, lambda n: 0, max_nodes=50)
    assert result is None


def test_zero_heuristic_is_dijkstra():
    goal = (0, 4)
    result = searchlib.astar((0, 0), _neighbors, lambda s: s == goal, lambda s: 0)
    assert result is not None and result[1] == 8


def test_deterministic():
    goal = (4, 4)
    a = searchlib.astar((0, 0), _neighbors, lambda s: s == goal, _manhattan_to(goal))
    b = searchlib.astar((0, 0), _neighbors, lambda s: s == goal, _manhattan_to(goal))
    assert a == b


def test_start_is_goal():
    result = searchlib.astar((2, 2), _neighbors, lambda s: s == (2, 2), lambda s: 0)
    assert result is not None
    path, cost = result
    assert path == [(2, 2)] and cost == 0
