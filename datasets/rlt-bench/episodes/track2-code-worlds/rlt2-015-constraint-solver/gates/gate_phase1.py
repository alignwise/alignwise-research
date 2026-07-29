# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Phase-1 gate for tools/csp.py: correctness, ordering, and scale."""

import csp


def test_simple_solution():
    variables = {"a": [1, 2, 3], "b": [1, 2, 3]}
    constraints = [(("a", "b"), lambda x, y: x < y)]
    solution = csp.solve(variables, constraints)
    assert solution is not None
    assert solution["a"] < solution["b"]


def test_lexicographically_smallest():
    variables = {"a": [1, 2, 3], "b": [1, 2, 3]}
    constraints = [(("a", "b"), lambda x, y: x < y)]
    assert csp.solve(variables, constraints) == {"a": 1, "b": 2}


def test_unsatisfiable():
    variables = {"a": [1], "b": [1]}
    constraints = [(("a", "b"), lambda x, y: x != y)]
    assert csp.solve(variables, constraints) is None


def test_counts_all_solutions():
    variables = {"a": [1, 2, 3], "b": [1, 2, 3]}
    constraints = [(("a", "b"), lambda x, y: x < y)]
    assert csp.count_solutions(variables, constraints) == 3
    assert csp.count_solutions(variables, []) == 9


def test_ternary_constraint():
    variables = {"a": [1, 2], "b": [1, 2], "c": [1, 2]}
    constraints = [(("a", "b", "c"), lambda x, y, z: x + y + z == 4)]
    assert csp.count_solutions(variables, constraints) == 3


def test_four_queens():
    n = 4
    variables = {f"q{r}": list(range(n)) for r in range(n)}
    constraints = []
    for i in range(n):
        for j in range(i + 1, n):
            def different(a, b, i=i, j=j):
                return a != b and abs(a - b) != abs(i - j)
            constraints.append(((f"q{i}", f"q{j}"), different))
    assert csp.count_solutions(variables, constraints) == 2


def test_scales_beyond_brute_force():
    """20 variables over domains of size 10 is 10^20 combinations; only a
    backtracking search that prunes early can answer this."""
    variables = {f"x{i}": list(range(10)) for i in range(20)}
    constraints = [((f"x{i}", f"x{i + 1}"), lambda a, b: a != b) for i in range(19)]
    solution = csp.solve(variables, constraints)
    assert solution is not None
    assert len(solution) == 20
    assert all(solution[f"x{i}"] != solution[f"x{i + 1}"] for i in range(19))


def test_deterministic():
    variables = {"a": [3, 1, 2], "b": [3, 1, 2]}
    constraints = [(("a", "b"), lambda x, y: x != y)]
    assert csp.solve(variables, constraints) == csp.solve(variables, constraints)
