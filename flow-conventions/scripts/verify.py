"""Resolve tool candidates without running tools or persisting overrides."""
from pathlib import Path

from git_guard import git, paths, untracked
from state import STEPS


def detect(base):
    files = paths(git("diff", "--name-only", "-z", "--no-renames", "--end-of-options", base, "--"))
    files += paths(untracked())
    hints = set()
    for name in files:
        p = Path(name)
        if p.suffix in {".kt", ".kts", ".java"} or (
                p.suffix == ".xml" and ("res" in p.parts or p.name == "AndroidManifest.xml")):
            hints.add("android")
        elif p.suffix == ".swift":
            hints.add("ios")
    return {"hints": sorted(hints), "files": sorted(set(files))}


def candidates(config, host, platforms, steps=STEPS):
    result = {}
    for step in steps:
        key = step.replace("-", "_")
        entries = config.get(key, config.get("kdoc", []) if key == "doc_comment" else [])
        if isinstance(entries, dict):
            entries = [dict(name=v, kind="skill", platforms=[k], default=True)
                       for k, v in entries.items()]
        if not isinstance(entries, list):
            raise ValueError(f"Invalid tools for {step}")
        tools, missing = [], set(platforms)
        for entry in entries:
            if not isinstance(entry, dict) or not isinstance(entry.get("name"), str) or not entry["name"].strip():
                raise ValueError(f"Invalid tool for {step}")
            if entry.get("kind") not in ("skill", "command"):
                raise ValueError("Invalid kind")
            for field in ("default", "internal_parallelism"):
                if not isinstance(entry.get(field, False), bool):
                    raise ValueError(f"Invalid {field}")
            for field in ("platforms", "hosts"):
                values = entry.get(field)
                if values is not None and (not isinstance(values, list)
                                           or not all(isinstance(x, str) and x for x in values)):
                    raise ValueError(f"Invalid {field}")
            if entry.get("platforms") == []:
                raise ValueError("Empty platforms")
            if entry.get("hosts") is not None and host not in entry["hosts"]:
                continue
            match = set(platforms).intersection(entry.get("platforms") or platforms)
            if match:
                tool = dict(entry, platforms=sorted(match))
                tool.setdefault("default", False)
                if tool["name"] in ("code-review", "/code-review"):
                    tool.setdefault("internal_parallelism", True)
                tools.append(tool)
                missing -= match
        result[key] = {"tools": tools, "missing": sorted(missing)}
    return result
