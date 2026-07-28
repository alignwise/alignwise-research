# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference artifact: backtracking search with eager constraint checking."""


def _by_last_assigned(constraints, names):
    """Group constraints by the index of the last variable in their scope,
    so each is checked exactly once, as soon as its scope is complete."""
    position = {name: i for i, name in enumerate(names)}
    grouped = [[] for _ in names]
    for scope, predicate in constraints:
        last = max(position[v] for v in scope)
        grouped[last].append((scope, predicate))
    return grouped


def _search(variables, constraints, names, collect_all):
    grouped = _by_last_assigned(constraints, names)
    assignment = {}
    solutions = []

    def recurse(depth):
        if depth == len(names):
            solutions.append(dict(assignment))
            return True
        name = names[depth]
        for value in variables[name]:
            assignment[name] = value
            if all(predicate(*[assignment[v] for v in scope])
                   for scope, predicate in grouped[depth]):
                if recurse(depth + 1) and not collect_all:
                    del assignment[name]
                    return True
            del assignment[name]
        return False

    recurse(0)
    return solutions


def solve(variables, constraints):
    names = list(variables)
    solutions = _search(variables, constraints, names, collect_all=False)
    return solutions[0] if solutions else None


def count_solutions(variables, constraints):
    names = list(variables)
    return len(_search(variables, constraints, names, collect_all=True))
