# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: forecast populations with the invented simulator."""

import casim
import patterns


def population_at(n):
    return casim.population(casim.run(patterns.PATTERN, n))
