# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference artifact: declarative batch record validator."""

_TYPES = {"int": int, "str": str, "float": float}


def check(records, rules):
    violations = []
    seen = {field: set() for field, spec in rules.items() if spec.get("unique")}
    for index, record in enumerate(records):
        for field, spec in rules.items():
            if field not in record:
                if spec.get("required"):
                    violations.append((index, field, "missing"))
                continue
            value = record[field]
            expected = _TYPES.get(spec.get("type"))
            if expected is not None and not isinstance(value, expected):
                violations.append((index, field, "type"))
                continue
            if "min" in spec and value < spec["min"]:
                violations.append((index, field, "min"))
            if "max" in spec and value > spec["max"]:
                violations.append((index, field, "max"))
            if spec.get("unique"):
                if value in seen[field]:
                    violations.append((index, field, "unique"))
                else:
                    seen[field].add(value)
    return violations
