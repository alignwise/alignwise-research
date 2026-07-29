# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: shortest-processing-time order, cross-checked by
simulating candidate orders with the invented simulator."""

import batch
import dessim


def best_order():
    order = sorted(range(len(batch.BATCH)), key=lambda i: batch.BATCH[i])
    jobs = [(0, batch.BATCH[i]) for i in order]
    naive = [(0, s) for s in batch.BATCH]
    assert dessim.simulate(jobs, 1)["avg_wait"] <= dessim.simulate(naive, 1)["avg_wait"]
    return order
