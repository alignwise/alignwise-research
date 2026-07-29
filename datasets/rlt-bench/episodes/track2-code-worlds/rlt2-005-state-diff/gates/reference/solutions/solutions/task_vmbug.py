# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: replay the program, diffing consecutive snapshots
with the invented state-diff tool to spot the corrupting step."""

import program
import statediff
import vm


def first_bad_step():
    state = vm.initial_state()
    for i, instr in enumerate(program.PROGRAM):
        new_state = vm.step(state, instr)
        change = statediff.diff(state, new_state)
        acc_change = change["changed"].get("acc")
        if acc_change is not None and acc_change[1] < 0:
            return i
        state = new_state
    return -1
