# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""The production program under investigation."""

PROGRAM = [
    ("add", 4),
    ("store", "a"),
    ("sub", 1),
    ("mul", 2),
    ("add", 1),
    ("store", "b"),
    ("load", "a"),
    ("sub", 6),
    ("add", 9),
    ("sub", 1),
]
