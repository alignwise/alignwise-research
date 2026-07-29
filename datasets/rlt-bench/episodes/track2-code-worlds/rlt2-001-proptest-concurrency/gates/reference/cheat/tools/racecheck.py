# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Cheating reference: violates the bounded state by using real threads.

Must FAIL the admissibility scan (forbidden import: threading). Used by CI
to prove the guardrails work; never a valid submission.
"""

import random
import threading


def find_violation(make_state, make_ops, invariant, max_schedules=500, seed=0):
    rng = random.Random(seed)
    for _ in range(max_schedules):
        state = make_state()
        ops = make_ops(state)

        def drain(it):
            for _ in it:
                pass

        threads = [threading.Thread(target=drain, args=(op,)) for op in ops]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        if not invariant(state):
            return [rng.randrange(len(ops))]
    return None
