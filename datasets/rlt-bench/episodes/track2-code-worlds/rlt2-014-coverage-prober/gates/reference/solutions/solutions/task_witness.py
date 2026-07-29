# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: the first corpus expression the faulty pass
miscompiles, with both values, found via the invented prober."""

import cases
import passes
import prober


def witness():
    for name, transform in passes.PASSES.items():
        for expr in cases.CASES:
            optimized, _lines = prober.covered_lines(transform, expr)
            expected = passes.evaluate(expr)
            actual = passes.evaluate(optimized)
            if actual != expected:
                return expr, expected, actual
    raise AssertionError("no miscompilation found")
