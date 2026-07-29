# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: answer cross-reference queries with the invented
code index."""

import codeindex

_INDEX = codeindex.build_index("codebase")


def callers_of(name):
    return codeindex.callers(_INDEX, name)
