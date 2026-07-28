# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: serializer with a fuzz-checked round-trip property."""

import genfuzz


def serialize(config):
    lines = []
    for key, value in config.get("", {}).items():
        lines.append(f"{key} = {value}")
    for section, pairs in config.items():
        if section == "":
            continue
        lines.append(f"[{section}]")
        for key, value in pairs.items():
            lines.append(f"{key} = {value}")
    return "\n".join(lines) + ("\n" if lines else "")


def _parse(text):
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
    # Round-trip every parsed fuzz document: parse -> serialize -> parse.
    for doc in genfuzz.generate(9, 15):
        config = _parse(doc)
        assert _parse(serialize(config)) == config


_self_check()
