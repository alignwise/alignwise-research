# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: single-pass linter on top of the invented lexer."""

import toklib


def lint(s):
    problems = []
    open_stack = []
    pos = 0
    for kind, text in toklib.tokenize(s):
        if kind == "error":
            problems.append(pos)
        elif kind == "lparen":
            open_stack.append(pos)
        elif kind == "rparen":
            if open_stack:
                open_stack.pop()
            else:
                problems.append(pos)
        pos += len(text)
    problems.extend(open_stack)
    return sorted(problems)
