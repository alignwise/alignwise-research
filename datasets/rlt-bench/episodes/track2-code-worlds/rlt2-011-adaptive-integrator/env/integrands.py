# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Integrands that keep coming up in this project's models.

- Antenna traces: curves like y = sin(k*x); their lengths need the
  arc-length integral of sqrt(1 + (dy/dx)^2).
- Sensor calibration: probabilities of a standard normal variable,
  i.e. integrals of exp(-x*x/2) / sqrt(2*pi).
- Resonance responses: sharply peaked rationals like 1 / (1 + c*x*x)
  with large c.
"""

import math


def resonance(c):
    return lambda x: 1.0 / (1.0 + c * x * x)


def normal_density(x):
    return math.exp(-x * x / 2.0) / math.sqrt(2.0 * math.pi)
