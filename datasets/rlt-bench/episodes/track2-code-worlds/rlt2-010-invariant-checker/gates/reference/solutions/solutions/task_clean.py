# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: keep only records the invented validator passes."""

import pipecheck
import pipeline


def clean():
    bad = {index for index, _, _ in pipecheck.check(pipeline.RECORDS, pipeline.RULES)}
    return [r for i, r in enumerate(pipeline.RECORDS) if i not in bad]
