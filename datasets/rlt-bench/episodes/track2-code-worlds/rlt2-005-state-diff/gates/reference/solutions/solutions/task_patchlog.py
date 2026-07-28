# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: compute the deploy change set with the invented
state-diff tool and sanity-check it round-trips."""

import configs
import statediff


def patch():
    result = statediff.diff(configs.OLD, configs.NEW)
    assert statediff.apply(configs.OLD, result) == configs.NEW
    return result
