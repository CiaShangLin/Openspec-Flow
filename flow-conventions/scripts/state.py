"""Decide verification state without rewriting existing project YAML."""
from pathlib import Path
import re
import yaml

from git_guard import snapshot

STEPS = ("unit-test", "doc-comment", "code-review")
ALIASES = {"junit": "unit-test", "kdoc": "doc-comment"}


def read(path):
    try:
        doc = yaml.safe_load(Path(path).read_bytes())
    except yaml.YAMLError as exc:
        raise ValueError(f"Invalid YAML in {path}: {getattr(exc, 'problem', 'parse error')}") from exc
    if doc is None:
        return {}
    if not isinstance(doc, dict):
        raise ValueError(f"Expected mapping: {path}")
    return doc


def canonical(items):
    if not isinstance(items, (list, tuple)) or not all(isinstance(x, str) and x.strip() for x in items):
        raise ValueError("Expected a list of step names")
    return list(dict.fromkeys(ALIASES.get(x, x) for x in items))


def check(doc):
    selected = canonical(doc.get("verify_selected", STEPS))
    verified = canonical([] if doc.get("verified") is None else doc["verified"])
    missing = [x for x in selected if x not in verified]
    return dict(selected=selected, verified=verified, missing=missing, complete=not missing)


def archive(path, root):
    """Return literal allowed paths for a resumed archive, never a Git pathspec."""
    finish = read(path).get("finish")
    if not isinstance(finish, dict) or not isinstance(finish.get("synced_specs"), list):
        raise ValueError("Missing archive metadata or synced_specs")
    folder = finish.get("archive_path", "")
    match = re.fullmatch(r"openspec/changes/archive/\d{4}-\d{2}-\d{2}-([\w.-]+)", folder)
    if not match or match[1] in {".", "..", "archive"} or path.name != ".flow.yaml":
        raise ValueError("Invalid archive path")
    if path.resolve() != (root / folder / ".flow.yaml").resolve():
        raise ValueError("Archive path does not match selected change")
    specs = finish["synced_specs"]
    for spec in specs:
        if not re.fullmatch(r"openspec/specs/[\w.-]+/spec\.md", spec) or spec.split("/")[2] in (".", ".."):
            raise ValueError("Invalid spec path")
    active = "openspec/changes/" + match[1]
    for item in [folder, active, *specs]:
        if (root / item).resolve() != root.resolve() / item:
            raise ValueError("Indirect or ambiguous archive path")
    return dict(archive_path=folder, active_path=active, synced_specs=specs)


def resume(path):
    doc = read(path)
    result = check(doc)
    partial = ("verify_selected" in doc and bool(result["verified"])
               and set(result["verified"]) < set(result["selected"]))
    result["resume"] = bool(partial and doc.get("verify_progress")
                            and doc["verify_progress"] == snapshot(path))
    return result


def transition(doc, action, items):
    items = canonical(items)
    if not items or not set(items) <= set(STEPS):
        raise ValueError("Select supported steps")
    if action == "start":
        return {"verify_selected": [s for s in STEPS if s in items], "verified": []}
    result = check(doc)
    selected = result["selected"]
    if "verify_selected" not in doc or not set(items) <= set(selected):
        raise ValueError("Cannot change unselected steps")
    done = set(result["verified"])
    if action == "done":
        if items != result["missing"][:1]:
            raise ValueError("Complete one pending step in order")
        done.update(items)
    elif action == "invalidate":
        done.difference_update(items)
        done.discard("code-review")
    else:
        raise ValueError("Unknown transition")
    return {"verify_selected": selected, "verified": [s for s in selected if s in done]}
