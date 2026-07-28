# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference artifact: single-pass profiler using Welford's algorithm."""


def _is_numeric(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def profile(rows, field):
    count = valid = 0
    lo = hi = None
    mean = 0.0
    m2 = 0.0
    for row in rows:
        count += 1
        value = row.get(field)
        if not _is_numeric(value):
            continue
        valid += 1
        lo = value if lo is None or value < lo else lo
        hi = value if hi is None or value > hi else hi
        delta = value - mean
        mean += delta / valid
        m2 += delta * (value - mean)
    if valid == 0:
        return {"count": count, "valid": 0, "missing": count,
                "min": None, "max": None, "mean": None, "var": None}
    return {
        "count": count,
        "valid": valid,
        "missing": count - valid,
        "min": lo,
        "max": hi,
        "mean": mean,
        "var": m2 / valid,
    }
