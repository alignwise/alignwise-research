# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference artifact: textual definition/call index for Python trees."""

import re
from pathlib import Path

_DEF_RE = re.compile(r"^\s*(?:def\s+(\w+)\s*\(|class\s+(\w+))")


def build_index(root):
    root = Path(root)
    files = {}
    defs = {}
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root).as_posix()
        lines = path.read_text().splitlines()
        files[rel] = lines
        for lineno, line in enumerate(lines, start=1):
            match = _DEF_RE.match(line)
            if match:
                name = match.group(1) or match.group(2)
                defs.setdefault(name, []).append((rel, lineno))
    return {"files": files, "defs": defs}


def lookup(index, name):
    return sorted(index["defs"].get(name, []))


def callers(index, name):
    def_line = re.compile(rf"^\s*(?:def\s+{re.escape(name)}\s*\(|class\s+{re.escape(name)}\b)")
    result = []
    for rel, lines in index["files"].items():
        for line in lines:
            if f"{name}(" in line and not def_line.match(line):
                result.append(rel)
                break
    return sorted(result)


def defined_names(index):
    return sorted(index["defs"])
