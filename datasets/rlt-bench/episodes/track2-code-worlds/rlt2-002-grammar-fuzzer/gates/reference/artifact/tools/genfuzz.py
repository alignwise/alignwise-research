# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference artifact: seeded grammar-driven config generator."""

import random

_SHOWCASE = "# showcase\n\n key = \nname = v_1\n[srv]\nhost = local\n"


def _rand_word(rng, chars="abcdefghij", lo=1, hi=6):
    return "".join(rng.choice(chars) for _ in range(rng.randint(lo, hi)))


def _rand_line(rng):
    kind = rng.randrange(6)
    if kind == 0:
        return ""
    if kind == 1:
        return "# " + _rand_word(rng)
    if kind == 2:
        return f"[{_rand_word(rng)}]"
    key = _rand_word(rng)
    value = "" if kind == 3 else _rand_word(rng, "abc012_", 0, 8)
    pad = " " * rng.randrange(3)
    return f"{pad}{key} = {value}"


def generate(seed, n):
    rng = random.Random(seed)
    docs = [_SHOWCASE]
    while len(docs) < n:
        doc = "\n".join(_rand_line(rng) for _ in range(rng.randint(1, 12))) + "\n"
        if doc not in docs:
            docs.append(doc)
    return docs[:n]
