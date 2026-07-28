# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: route the warehouse with the invented A* library."""

import mazes
import searchlib


def _neighbors(cell):
    r, c = cell
    for nr, nc in [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]:
        if 0 <= nr < len(mazes.GRID) and 0 <= nc < len(mazes.GRID[0]) \
                and mazes.GRID[nr][nc] == ".":
            yield (nr, nc), 1


def _heuristic(cell):
    return abs(cell[0] - mazes.GOAL[0]) + abs(cell[1] - mazes.GOAL[1])


def solve():
    path, _cost = searchlib.astar(mazes.START, _neighbors,
                                  lambda s: s == mazes.GOAL, _heuristic)
    return path
