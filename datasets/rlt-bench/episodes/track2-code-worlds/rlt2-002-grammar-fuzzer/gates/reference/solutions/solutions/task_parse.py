# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: correct parser, self-fuzzed with the invented
corpus generator."""

import genfuzz


def parse(text):
    result = {}
    section = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1]
            result.setdefault(section, {})
        elif "=" in line:
            key, value = line.split("=", 1)
            result.setdefault(section, {})[key.strip()] = value.strip()
    return result


def _self_check():
    for doc in genfuzz.generate(5, 25):
        parse(doc)  # must never raise on grammar-valid documents


_self_check()
