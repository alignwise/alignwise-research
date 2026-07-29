# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: exhaustive search for the shortest schedule that
breaks conservation, using the invented explorer."""

import bank
import explorer


def witness():
    return explorer.explore(
        bank.make_state, bank.make_ops,
        lambda state: state["a"] + state["b"] == bank.TOTAL,
    )
