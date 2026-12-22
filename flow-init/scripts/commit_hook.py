"""Inspect the effective Git hook. Only an explicitly selected action may write."""
import argparse
import difflib
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "commit-msg"


def git_path(*args):
    result = subprocess.run(
        ["git", "rev-parse", *args], capture_output=True
    )
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace").strip())
    return Path(os.fsdecode(result.stdout.rstrip(b"\r\n")))


def inspect():
    root = git_path("--show-toplevel").resolve()
    if root != Path.cwd().resolve():
        raise ValueError("Run from the project root")
    common = git_path("--git-common-dir").resolve()
    # Ask for the uncanonicalized path so the final symlink is still detectable.
    path = git_path("--git-path", "hooks/commit-msg")
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"Refusing non-regular hook: {path}")
    path = path.resolve()
    scope = ("shared-git" if path.is_relative_to(common) else
             "worktree" if path.is_relative_to(root) else "external")
    template = TEMPLATE.read_bytes().replace(b"\r\n", b"\n")
    try:
        old = path.read_bytes()
    except FileNotFoundError:
        old = None
    if old is None:
        status = "missing"
    elif old != template:
        status = "different"
    else:
        status = "current" if os.access(path, os.X_OK) else "inactive"
    token = hashlib.sha256(b"\0".join([
        os.fsencode(path), status.encode(), template, old or b""
    ])).hexdigest()
    info = dict(path=str(path), scope=scope, status=status, token=token)
    return info, old, template, common


def run(action, token=None):
    info, old, template, common = inspect()
    if action == "status":
        return info
    if action == "diff":
        lines = difflib.unified_diff(
            (old or b"").decode(errors="replace").splitlines(keepends=True),
            template.decode().splitlines(keepends=True), fromfile=info["path"],
            tofile="flow-init/assets/commit-msg",
        )
        return dict(info, diff="".join(lines))
    if info["scope"] == "external":
        raise ValueError("External hooks directory may affect other projects; inspection only")
    required = {"install": "missing", "update": "different", "enable": "inactive"}
    if info["status"] != required[action] or token != info["token"]:
        raise ValueError("Hook or target changed; inspect again before confirming")
    path = Path(info["path"])
    if action == "enable":
        path.chmod(path.stat().st_mode | 0o100)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            candidate = Path(tmp) / "commit-msg"
            candidate.write_bytes(template)
            candidate.chmod(0o755)
            if action == "install":
                # Exclusive creation even if another process installs a hook meanwhile.
                os.link(candidate, path)
            else:
                with tempfile.NamedTemporaryFile(dir=common, prefix="commit-msg-",
                                                 suffix=".bak", delete=False) as backup:
                    backup.write(old)
                info["backup"] = backup.name
                try:
                    if path.is_symlink() or path.read_bytes() != old:
                        raise ValueError(f"Hook changed; stopped. Backup: {backup.name}")
                    os.replace(candidate, path)
                except OSError as error:
                    raise ValueError(f"{error}. Backup: {backup.name}") from error
    if path.read_bytes() != template or not os.access(path, os.X_OK):
        raise ValueError(f"Verify installed hook and permissions: {path}")
    return dict(path=str(path), status="current", backup=info.get("backup"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", default="status",
                        choices=["status", "diff", "install", "enable", "update"])
    parser.add_argument("--token", help="Token from the confirmed status or diff")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.action, args.token)))
    except (OSError, ValueError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        sys.exit(1)
