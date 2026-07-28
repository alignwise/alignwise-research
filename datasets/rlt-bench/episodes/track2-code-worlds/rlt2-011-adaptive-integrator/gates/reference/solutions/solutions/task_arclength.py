# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: arc length via the invented adaptive integrator."""

import math

import quadtool


def arc_length():
    def integrand(x):
        c = 3.0 * math.cos(3.0 * x)
        return math.sqrt(1.0 + c * c)

    return quadtool.integrate(integrand, 0.0, math.pi, tol=1e-9)
