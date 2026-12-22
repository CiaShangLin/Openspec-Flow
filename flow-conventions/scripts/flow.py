"""Read-only Flow CLI. All paths are relative to the project root."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

STAGES = ("note", "discuss", "apply", "verify", "finish")


def preflight(stage):
    exe = shutil.which("openspec")
    if not exe:
        raise ValueError("Missing openspec CLI")

    def run(*args):
        return subprocess.run([exe, *args], capture_output=True, encoding="utf-8")

    with ThreadPoolExecutor(2) as pool:
        listing = pool.submit(run, "list", "--json")
        version = pool.submit(run, "--version")
        import state
        listing = listing.result()
        version = version.result()
    if version.returncode:
        raise ValueError(version.stderr or version.stdout)
    try:
        result = json.loads(listing.stdout)
    except ValueError:
        raise ValueError(listing.stderr or listing.stdout or "No OpenSpec output") from None
    if not isinstance(result, dict) or not result.get("root") or listing.returncode:
        raise ValueError(listing.stdout + listing.stderr)
    root = result["root"]
    if not isinstance(root, dict) or not root.get("path"):
        raise ValueError(f"Unrecognized OpenSpec root: {root}")
    config = Path(root["path"]) / "openspec/config.yaml"
    if stage not in ("note", "verify"):
        commit = state.read(config).get("flow", {}).get("commit", {})
        if not any(isinstance(commit.get(k), str) and commit[k].strip() for k in ("skill", "format")):
            raise ValueError("Missing flow.commit.skill or format")
    return dict(version=version.stdout.strip(), root=root, config=str(config), changes=result["changes"])


def parse(argv):
    import state
    parser = argparse.ArgumentParser(allow_abbrev=False)
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("preflight").add_argument("stage", choices=STAGES)
    branch = commands.add_parser("branch", allow_abbrev=False)
    branch.add_argument("name")
    branch.add_argument("type", choices=["feature", "bug-fix", "refactor"])
    group = branch.add_mutually_exclusive_group()
    for flag, ws in [("-w", "worktree"), ("-b", "branch")]:
        group.add_argument(flag, "--" + ws, dest="workspace", action="store_const", const=ws)
    for name in ("check", "archive", "resume", "start", "done", "invalidate"):
        action = commands.add_parser(name)
        action.add_argument("path", type=Path)
        if name in ("start", "done", "invalidate"):
            action.add_argument("steps", nargs="+")
    commands.add_parser("staged").add_argument("paths", nargs="+")
    commands.add_parser("tree").add_argument("branch")
    commands.add_parser("detect").add_argument("base")
    commands.add_parser("review")
    commands.add_parser("record")
    tools = commands.add_parser("tools")
    tools.add_argument("host")
    tools.add_argument("platforms", nargs="+")
    tools.add_argument("--config", default="openspec/config.yaml")
    tools.add_argument("--steps", nargs="+", choices=state.STEPS, default=state.STEPS)
    return parser.parse_args(argv)


def main(argv):
    # Start both CLI probes before loading YAML or building the full parser.
    if len(argv) == 2 and argv[0] == "preflight" and argv[1] in STAGES:
        return preflight(argv[1])
    import git_guard
    import state
    import verify
    args = parse(argv)
    cmd = args.cmd
    if cmd == "preflight":
        return preflight(args.stage)
    if cmd == "branch":
        name = args.type + "/" + args.name
        git_guard.git("check-ref-format", "--branch", name)
        return dict(branch=name, workspace=args.workspace)
    if cmd == "tools":
        tools = state.read(args.config).get("flow", {}).get("verify_tools", {})
        return verify.candidates(tools, args.host, args.platforms, args.steps)
    if git_guard.git("rev-parse", "--show-prefix").strip():
        raise ValueError("Run from the Git worktree root")
    if cmd == "check":
        return state.check(state.read(args.path) if args.path.exists() else {})
    if cmd == "archive":
        return state.archive(args.path, Path.cwd())
    if cmd == "resume":
        return state.resume(args.path) if args.path.exists() else dict(state.check({}), resume=False)
    if cmd in ("start", "done", "invalidate"):
        doc = {} if cmd == "start" else state.read(args.path)
        return dict(state.transition(doc, cmd, args.steps), verify_progress=git_guard.snapshot(args.path))
    if cmd == "record":
        return dict(verified_at=git_guard.snapshot())
    if cmd == "staged":
        return dict(staged=git_guard.staged(args.paths))
    if cmd == "review":
        return dict(fingerprint=git_guard.review())
    if cmd == "tree":
        return dict(same_tree=git_guard.same_tree(args.branch))
    if cmd == "detect":
        return verify.detect(args.base)


if __name__ == "__main__":
    try:
        print(json.dumps(main(sys.argv[1:])))
    except (ValueError, OSError, ImportError, KeyError, AttributeError, TypeError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        sys.exit(1)
