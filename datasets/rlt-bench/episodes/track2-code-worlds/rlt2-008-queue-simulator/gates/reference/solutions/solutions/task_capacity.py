# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: sweep server counts with the invented simulator."""

import dessim
import workload


def min_servers():
    k = 1
    while dessim.simulate(workload.WORKLOAD, k)["avg_wait"] > 2.0:
        k += 1
    return k
