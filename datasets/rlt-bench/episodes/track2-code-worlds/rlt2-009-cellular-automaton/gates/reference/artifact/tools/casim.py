# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference artifact: bounded-grid Life (B3/S23)."""


def step(grid):
    rows, cols = len(grid), len(grid[0])
    out = []
    for r in range(rows):
        line = []
        for c in range(cols):
            live = sum(
                grid[rr][cc] == "#"
                for rr in range(r - 1, r + 2)
                for cc in range(c - 1, c + 2)
                if (rr, cc) != (r, c) and 0 <= rr < rows and 0 <= cc < cols
            )
            alive = grid[r][c] == "#"
            line.append("#" if (live == 3 or (alive and live == 2)) else ".")
        out.append("".join(line))
    return tuple(out)


def run(grid, n):
    for _ in range(n):
        grid = step(grid)
    return grid


def population(grid):
    return sum(row.count("#") for row in grid)
