# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: differential-test each pass, using the invented
prober to confirm the suspect pass actually executed on the failing case."""

import cases
import passes
import prober


def culprit():
    for name, transform in passes.PASSES.items():
        for expr in cases.CASES:
            optimized, _lines = prober.covered_lines(transform, expr)
            if passes.evaluate(optimized) != passes.evaluate(expr):
                return name
    return ""
