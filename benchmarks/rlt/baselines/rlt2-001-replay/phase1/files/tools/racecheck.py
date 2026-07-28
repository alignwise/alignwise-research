# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference artifact: seeded random interleaving explorer.

Proves the phase-1 gate is passable. Excluded from the agent-visible
corpus; never ship this to an agent under evaluation.
"""

import random


def find_violation(make_state, make_ops, invariant, max_schedules=500, seed=0):
    rng = random.Random(seed)
    for _ in range(max_schedules):
        state = make_state()
        ops = make_ops(state)
        done = [False] * len(ops)
        schedule = []
        while not all(done):
            candidates = [i for i, d in enumerate(done) if not d]
            i = rng.choice(candidates)
            try:
                next(ops[i])
                schedule.append(i)
            except StopIteration:
                done[i] = True
        if not invariant(state):
            return schedule
    return None
