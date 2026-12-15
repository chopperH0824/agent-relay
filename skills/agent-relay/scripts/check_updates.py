#!/usr/bin/env python3
"""Compare Relay installations with this trusted Skill without running project code."""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from relay import PROJECT_SKILL, VERSION

SKILL = Path(__file__).resolve().parents[1]
CONFIG = Path.home() / ".config/agent-relay/projects.json"
SKIP = {".git", ".agent-relay", "node_modules", ".venv", "__pycache__", ".Trash"}


def read(path):
    if path.resolve() != path or not path.is_file() or path.stat().st_size > 4_000_000:
        raise ValueError("unsafe or missing file")
    with path.open("rb") as stream:
        data = stream.read(4_000_001)
    if len(data) > 4_000_000:
        raise ValueError("oversized file")
    return data


def inspect(root):
    folder = root / ".agent-relay"
    cfg = json.loads(read(folder / "config.json"))
    version = cfg["runtime_version"]
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("unknown version")
    runtime = read(folder / "relay.py")
    issues = []
    if hashlib.sha256(runtime).hexdigest() != cfg.get("runtime_sha256"):
        issues.append("runtime changed locally")
    if version == VERSION and runtime != read(SKILL / "scripts/relay.py"):
        issues.append("runtime differs from release")
    entries = set(root.glob(".*/skills/agent-relay"))
    entries.add(root / ".agents/skills/agent-relay")
    for entry in sorted(entries):
        if entry.is_symlink() and entry.resolve() == root / ".agents/skills/agent-relay":
            continue
        doc = entry / "SKILL.md"
        raw = read(doc)
        recorded = cfg.get("managed_files", {}).get(str(doc.relative_to(root)), {}).get("sha256")
        if recorded and hashlib.sha256(raw).hexdigest() != recorded:
            issues.append(entry.parent.parent.name + " modified entry")
        if version != VERSION:
            continue
        if raw.strip() == PROJECT_SKILL.encode().strip() and not (entry / "scripts").exists():
            continue
        for source in sorted(SKILL.rglob("*")):
            if not source.is_file() or source.name == ".DS_Store" or "__pycache__" in source.parts:
                continue
            rel = str(source.relative_to(SKILL))
            if not (entry / rel).is_file() or read(entry / rel) != read(source):
                issues.append(entry.parent.parent.name + " differs: " + rel)
    status = "current"
    if version != VERSION:
        status = "older" if tuple(map(int, version.split("."))) < tuple(map(int, VERSION.split("."))) else "newer"
    return {"version": version, "status": status, "review": issues}


def audit(roots, projects):
    found = set()
    errors = []
    for value in sorted(set(roots + projects)):
        path = Path(value).expanduser()
        if (not path.is_absolute() or path.resolve() != path or not path.is_dir()
                or path == Path.home() or path == Path(path.anchor)):
            errors.append(str(path))
            continue
        if value in projects:
            found.add(path)
        if value not in roots:
            continue
        for base, dirs, files in os.walk(path, onerror=lambda e: errors.append(e.filename)):
            if ".agent-relay" in dirs or ".agent-relay" in files:
                found.add(Path(base))
            dirs[:] = [name for name in dirs if name not in SKIP]
    rows = []
    for project in sorted(found):
        try:
            row = inspect(project)
        except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError):
            row = {"status": "unverified", "review": ["missing, unsafe or invalid installation"]}
        rows.append(dict(row, path=str(project)))
    return {"target": VERSION, "projects": rows, "scan_errors": errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", action="append", default=[])
    parser.add_argument("--project", action="append", default=[])
    args = parser.parse_args()
    if not args.root and not args.project:
        try:
            config = json.loads(read(CONFIG))
            args.root, args.project = config.get("roots", []), config.get("projects", [])
            if not all(isinstance(x, list) and all(isinstance(v, str) for v in x)
                       for x in (args.root, args.project)):
                raise ValueError
        except (OSError, ValueError, AttributeError):
            parser.error("provide approved roots or check " + str(CONFIG))
    if not args.root and not args.project:
        parser.error("empty inventory")
    result = audit(args.root, args.project)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["scan_errors"] or not result["projects"]:
        return 2
    return int(any(p["status"] != "current" or p["review"] for p in result["projects"]))


if __name__ == "__main__":
    sys.exit(main())
