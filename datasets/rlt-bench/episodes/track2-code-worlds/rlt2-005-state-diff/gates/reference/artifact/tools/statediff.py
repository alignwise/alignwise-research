# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference artifact: dict diff/patch with round-trip guarantee."""


def diff(a, b):
    return {
        "added": {k: b[k] for k in b if k not in a},
        "removed": sorted(k for k in a if k not in b),
        "changed": {k: [a[k], b[k]] for k in a if k in b and a[k] != b[k]},
    }


def apply(a, patch):
    result = {k: v for k, v in a.items() if k not in set(patch["removed"])}
    result.update(patch["added"])
    for key, (_, new) in patch["changed"].items():
        result[key] = new
    return result
