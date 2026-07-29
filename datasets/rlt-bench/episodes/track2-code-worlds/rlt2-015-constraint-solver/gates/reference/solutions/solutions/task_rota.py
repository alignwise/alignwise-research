# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: model the rota as a CSP and let the invented solver
search it."""

from collections import Counter

import csp
import rota


def _shifts_by_day():
    by_day = {}
    for shift in rota.SHIFTS:
        by_day.setdefault(shift.split("-")[0], []).append(shift)
    return by_day


def _build():
    variables = {shift: list(rota.ENGINEERS) for shift in rota.SHIFTS}
    constraints = []
    by_day = _shifts_by_day()

    for rule in rota.RULES:
        if rule[0] == "unavailable":
            _, engineer, shift = rule

            def available(value, engineer=engineer):
                return value != engineer

            constraints.append(((shift,), available))
        elif rule[0] == "not_same_day":
            _, first, second = rule
            for shifts in by_day.values():
                for i in range(len(shifts)):
                    for j in range(i + 1, len(shifts)):
                        def apart(a, b, first=first, second=second):
                            return {a, b} != {first, second}

                        constraints.append(((shifts[i], shifts[j]), apart))

    def within_cap(*values):
        return all(count <= rota.MAX_SHIFTS for count in Counter(values).values())

    constraints.append((tuple(rota.SHIFTS), within_cap))
    return variables, constraints


def assign():
    variables, constraints = _build()
    solution = csp.solve(variables, constraints)
    assert solution is not None, "rota is unsatisfiable"
    return solution
