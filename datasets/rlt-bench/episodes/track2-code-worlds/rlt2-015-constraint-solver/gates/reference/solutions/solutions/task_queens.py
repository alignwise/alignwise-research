# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: n-queens as a CSP, counted with the invented solver."""

import csp
import rota


def count():
    n = rota.BOARD_N
    variables = {f"q{row}": list(range(n)) for row in range(n)}
    constraints = []
    for i in range(n):
        for j in range(i + 1, n):
            def compatible(a, b, i=i, j=j):
                return a != b and abs(a - b) != abs(i - j)

            constraints.append(((f"q{i}", f"q{j}"), compatible))
    return csp.count_solutions(variables, constraints)
