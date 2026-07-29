# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: shrink the known long crasher with the invented
minimizer."""

import crashes
import ddmin
import fsm


def _crashes(s):
    try:
        fsm.run(s)
        return False
    except RuntimeError:
        return True


def minimal_repro():
    return ddmin.minimize(crashes.LONG_FSM, _crashes)
