# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: audit the batch with the invented validator."""

import pipecheck
import pipeline


def bad_indices():
    hits = pipecheck.check(pipeline.RECORDS, pipeline.RULES)
    return sorted({index for index, _, _ in hits})
