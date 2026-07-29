# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: integrate the normal density with the invented
adaptive integrator (no closed-form shortcut)."""

import integrands
import quadtool


def prob():
    return quadtool.integrate(integrands.normal_density, -0.4, 1.3, tol=1e-10)
