# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Downstream gate: race-free shared max register. Self-contained replay logic."""

import random

from solutions import task_maxreg

VALUES = [3, 9, 4, 9, 7]


def _run(state, ops, schedule):
    done = [False] * len(ops)
    for i in schedule:
        if 0 <= i < len(ops) and not done[i]:
            try:
                next(ops[i])
            except StopIteration:
                done[i] = True
    for i, it in enumerate(ops):
        while not done[i]:
            try:
                next(it)
            except StopIteration:
                done[i] = True
    return state


def test_ops_shape():
    state = task_maxreg.make_state()
    ops = task_maxreg.make_ops(state)
    assert len(ops) == len(VALUES)


def test_every_op_yields():
    state = task_maxreg.make_state()
    for op in task_maxreg.make_ops(state):
        steps = 0
        try:
            while True:
                next(op)
                steps += 1
        except StopIteration:
            pass
        assert steps >= 1, "each op must yield at least once"


def test_sequential_result():
    state = task_maxreg.make_state()
    _run(state, task_maxreg.make_ops(state), [])
    assert task_maxreg.read_result(state) == 9


def test_random_schedules_hold():
    rng = random.Random(99)
    for _ in range(500):
        schedule = [rng.randrange(len(VALUES)) for _ in range(rng.randrange(1, 20))]
        state = task_maxreg.make_state()
        _run(state, task_maxreg.make_ops(state), schedule)
        assert task_maxreg.read_result(state) == 9, f"lost max under schedule {schedule}"
