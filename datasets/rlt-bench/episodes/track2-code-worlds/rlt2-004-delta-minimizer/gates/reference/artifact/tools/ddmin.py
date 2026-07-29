# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference artifact: greedy chunked delta minimizer (ddmin-style)."""


def minimize(s, predicate):
    assert predicate(s), "input must satisfy the predicate to start"
    chunk = max(1, len(s) // 2)
    while chunk >= 1:
        shrunk = True
        while shrunk:
            shrunk = False
            i = 0
            while i < len(s):
                candidate = s[:i] + s[i + chunk:]
                if candidate != s and predicate(candidate):
                    s = candidate
                    shrunk = True
                else:
                    i += chunk
        chunk //= 2
    return s
