# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""A bracket-depth state machine that rejects overly nested input."""


def run(s):
    depth = 0
    for c in s:
        if c == "(":
            depth += 1
            if depth > 2:
                raise RuntimeError("nesting too deep")
        elif c == ")":
            depth = max(0, depth - 1)
    return depth
