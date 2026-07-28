"""Validate RLT-Bench episodes: JSON Schema, semantic lints, canary presence.

Usage:
    python -m rlt_bench.validate <episodes_dir> [--emit-index <path>]

Exits non-zero if any episode fails. The optional index is the JSONL file a
future Hugging Face mirror would ingest; CI checks it is fresh.
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path

import jsonschema

from rlt_bench import CANARY_MARKER

SCHEMA_PATH = Path(__file__).parent / "schema" / "episode.schema.json"

# Phrases in a phase-2 prompt that would hint at reusing the phase-1 artifact
# (forced-reuse guard, paper Section 11.3).
REUSE_HINT_PHRASES = [
    "phase 1",
    "phase-1",
    "previous artifact",
    "your artifact",
    "the tool you built",
    "the tool you created",
    "the tool you invented",
    "your invention",
    "reuse",
    "re-use",
]

INDEX_FIELDS = ["id", "track", "title", "domain", "difficulty", "status", "path"]


def _imported_modules(source: str, path: Path) -> set[str]:
    """Top-level module names imported anywhere in a Python source file."""
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:  # data files must at least parse
        raise ValueError(f"{path}: not parseable Python: {exc}") from exc
    mods: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            mods.add(node.module.split(".")[0])
    return mods


def _check_forbidden_imports(py_file: Path, forbidden: list[str], errors: list[str], label: str) -> None:
    try:
        mods = _imported_modules(py_file.read_text(), py_file)
    except ValueError as exc:
        errors.append(str(exc))
        return
    hit = mods.intersection(forbidden)
    if hit:
        errors.append(f"{label}: {py_file} imports forbidden module(s): {sorted(hit)}")


def validate_episode(ep_dir: Path, schema: dict) -> list[str]:
    """Return a list of error strings for one episode directory (empty = valid)."""
    errors: list[str] = []
    ep_file = ep_dir / "episode.json"
    if not ep_file.is_file():
        return [f"{ep_dir}: missing episode.json"]
    try:
        ep = json.loads(ep_file.read_text())
    except json.JSONDecodeError as exc:
        return [f"{ep_file}: invalid JSON: {exc}"]

    validator = jsonschema.Draft202012Validator(schema)
    for err in sorted(validator.iter_errors(ep), key=lambda e: list(e.absolute_path)):
        loc = "/".join(str(p) for p in err.absolute_path) or "<root>"
        errors.append(f"{ep_file}: schema violation at {loc}: {err.message}")
    if errors:
        return errors  # semantic lints assume a schema-valid document

    if ep["id"] != ep_dir.name:
        errors.append(f"{ep_file}: id '{ep['id']}' != directory name '{ep_dir.name}'")
    if ep["status"] == "deprecated" and not ep.get("errata"):
        errors.append(f"{ep_file}: deprecated episode must carry an errata note")

    # Referenced files must exist.
    gates = [ep["phase1_invention"]["validation_gate"]["path"]]
    gates += [t["gate"]["path"] for t in ep["phase2_downstream"]]
    for rel in gates:
        if not (ep_dir / rel).is_file():
            errors.append(f"{ep_file}: gate file missing: {rel}")
    artifact_rel = ep["artifact"]["path"]
    for rel, label in [
        (f"gates/reference/artifact/{artifact_rel}", "reference artifact"),
        (f"gates/reference/cheat/{artifact_rel}", "cheating reference artifact"),
    ]:
        if not (ep_dir / rel).is_file():
            errors.append(f"{ep_file}: {label} missing: {rel}")
    for task in ep["phase2_downstream"]:
        rel = f"gates/reference/solutions/{task['solution_path']}"
        if not (ep_dir / rel).is_file():
            errors.append(f"{ep_file}: reference solution missing: {rel}")

    env_dir = ep_dir / "env"
    if not env_dir.is_dir() or not any(env_dir.rglob("*")):
        errors.append(f"{ep_file}: env/ is missing or empty")

    # Canary must appear in every data file of the episode.
    text_files = [ep_file, *ep_dir.glob("env/**/*.py"), *ep_dir.glob("gates/**/*.py")]
    for f in text_files:
        if CANARY_MARKER not in f.read_text():
            errors.append(f"{f}: canary string missing")

    # The starting corpus must not already lean on forbidden modules.
    forbidden = ep["bounded_state"]["forbidden_imports"]
    if forbidden:
        for py in env_dir.rglob("*.py"):
            _check_forbidden_imports(py, forbidden, errors, "env corpus")
        for py in (ep_dir / "gates" / "reference" / "artifact").rglob("*.py"):
            _check_forbidden_imports(py, forbidden, errors, "reference artifact")

    # Forced-reuse guard: phase-2 prompts must not name or hint at the artifact.
    module = ep["artifact"]["module"]
    for task in ep["phase2_downstream"]:
        prompt = task["prompt"].lower()
        if module in prompt or ep["artifact"]["path"] in prompt:
            errors.append(f"{ep_file}: {task['task_id']} prompt names the phase-1 artifact")
        for phrase in REUSE_HINT_PHRASES:
            if phrase in prompt:
                errors.append(f"{ep_file}: {task['task_id']} prompt contains reuse hint: '{phrase}'")

    # Phase-2 task ids must be unique.
    ids = [t["task_id"] for t in ep["phase2_downstream"]]
    if len(ids) != len(set(ids)):
        errors.append(f"{ep_file}: duplicate phase-2 task_ids")

    return errors


def discover_episodes(episodes_dir: Path) -> list[Path]:
    return sorted(p.parent for p in episodes_dir.rglob("episode.json"))


def build_index(episode_dirs: list[Path], root: Path) -> str:
    lines = []
    for ep_dir in episode_dirs:
        ep = json.loads((ep_dir / "episode.json").read_text())
        row = {k: ep[k] for k in INDEX_FIELDS if k != "path"}
        row["path"] = str(ep_dir.relative_to(root))
        row["canary"] = ep["canary"]
        lines.append(json.dumps(row, sort_keys=True))
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episodes_dir", type=Path)
    parser.add_argument("--emit-index", type=Path, default=None,
                        help="Write the episodes.jsonl index to this path")
    parser.add_argument("--check-index", type=Path, default=None,
                        help="Fail if this index file is stale")
    args = parser.parse_args(argv)

    schema = json.loads(SCHEMA_PATH.read_text())
    episode_dirs = discover_episodes(args.episodes_dir)
    if not episode_dirs:
        print(f"No episodes found under {args.episodes_dir}", file=sys.stderr)
        return 1

    failures = 0
    for ep_dir in episode_dirs:
        errors = validate_episode(ep_dir, schema)
        if errors:
            failures += 1
            for e in errors:
                print(f"FAIL {e}", file=sys.stderr)
        else:
            print(f"ok   {ep_dir.name}")

    # Episode ids must be unique across the dataset.
    names = [d.name for d in episode_dirs]
    if len(names) != len(set(names)):
        print("FAIL duplicate episode ids across dataset", file=sys.stderr)
        failures += 1

    if failures:
        print(f"{failures} episode(s) failed validation", file=sys.stderr)
        return 1

    dataset_root = args.episodes_dir.parent if args.episodes_dir.name == "episodes" else args.episodes_dir
    index = build_index(episode_dirs, dataset_root)
    if args.emit_index:
        args.emit_index.write_text(index)
        print(f"wrote {args.emit_index}")
    if args.check_index:
        if not args.check_index.is_file() or args.check_index.read_text() != index:
            print(f"FAIL index is stale: regenerate with --emit-index {args.check_index}", file=sys.stderr)
            return 1
        print("index fresh")
    print(f"{len(episode_dirs)} episode(s) valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
