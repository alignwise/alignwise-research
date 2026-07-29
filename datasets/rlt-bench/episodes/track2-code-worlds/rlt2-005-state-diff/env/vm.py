# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""A tiny accumulator VM. State is a plain dict so snapshots are easy."""


def initial_state():
    return {"acc": 0, "mem": {}}


def step(state, instr):
    """Execute one instruction, returning a NEW state dict."""
    op, arg = instr
    acc = state["acc"]
    mem = dict(state["mem"])
    if op == "add":
        acc += arg
    elif op == "sub":
        acc -= arg
    elif op == "mul":
        acc *= arg
    elif op == "store":
        mem[arg] = acc
    elif op == "load":
        acc = mem.get(arg, 0)
    else:
        raise ValueError(f"unknown op {op!r}")
    return {"acc": acc, "mem": mem}
