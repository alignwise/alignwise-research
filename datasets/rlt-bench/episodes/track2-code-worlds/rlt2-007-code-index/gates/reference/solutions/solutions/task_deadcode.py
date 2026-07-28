# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: dead-code sweep built on the invented code index."""

import codeindex

_INDEX = codeindex.build_index("codebase")


def unused_functions():
    return sorted(
        name for name in codeindex.defined_names(_INDEX)
        if not codeindex.callers(_INDEX, name)
    )
