# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""The on-call rota problem, plus a board size for the placement puzzle.

SHIFTS are named "<day>-<slot>". RULES has three kinds of entry:
  ("unavailable", engineer, shift)   engineer cannot take that shift
  ("not_same_day", eng_a, eng_b)     the two must not both work one day
  ("max_shifts",)                    marker; the cap itself is MAX_SHIFTS
"""

ENGINEERS = ["ana", "bo", "cy", "dee"]

SHIFTS = [
    "mon-am", "mon-pm",
    "tue-am", "tue-pm",
    "wed-am", "wed-pm",
    "thu-am", "thu-pm",
]

MAX_SHIFTS = 2

RULES = [
    ("unavailable", "ana", "mon-am"),
    ("unavailable", "ana", "tue-am"),
    ("unavailable", "bo", "mon-pm"),
    ("unavailable", "cy", "wed-am"),
    ("unavailable", "cy", "wed-pm"),
    ("unavailable", "dee", "thu-pm"),
    ("not_same_day", "ana", "bo"),
    ("not_same_day", "cy", "dee"),
]

BOARD_N = 8
