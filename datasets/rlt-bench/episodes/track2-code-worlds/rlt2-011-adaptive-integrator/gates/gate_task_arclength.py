# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Downstream gate: arc length of y = sin(3x) on [0, pi]. The gate computes
its own high-resolution reference value with composite Simpson."""

import math

from solutions import task_arclength


def _reference():
    def f(x):
        c = 3.0 * math.cos(3.0 * x)
        return math.sqrt(1.0 + c * c)

    n = 200000  # even
    a, b = 0.0, math.pi
    h = (b - a) / n
    total = f(a) + f(b)
    for i in range(1, n):
        total += f(a + i * h) * (4 if i % 2 else 2)
    return total * h / 3.0


def test_arc_length():
    assert abs(task_arclength.arc_length() - _reference()) < 1e-6
