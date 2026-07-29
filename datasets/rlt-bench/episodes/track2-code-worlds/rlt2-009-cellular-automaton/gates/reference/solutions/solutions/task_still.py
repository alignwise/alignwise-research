# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: a beehive, verified stable with the invented
simulator."""

import casim

_BEEHIVE = (".##.", "#..#", ".##.", "....")


def still_life():
    assert casim.step(_BEEHIVE) == _BEEHIVE
    assert casim.population(_BEEHIVE) >= 5
    return _BEEHIVE
