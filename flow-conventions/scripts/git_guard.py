"""Read-only Git probes. Run at the worktree root."""
import hashlib
import os
from pathlib import Path
import subprocess


def git(*args, data=None):
    result = subprocess.run(["git", "--no-optional-locks", *args], input=data,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace") or f"git {args[0]} failed")
    return result.stdout


def paths(raw):
    return [os.fsdecode(p) for p in raw.split(b"\0") if p]


def staged(expected):
    # Disable rename detection so both sides must be explicitly allowed.
    actual = set(paths(git("diff", "--cached", "--name-only", "-z", "--no-renames", "--")))
    allowed = {Path(p).as_posix() for p in expected}
    if not actual or actual != allowed:
        raise ValueError(f"index mismatch: unexpected={sorted(actual-allowed)}, missing={sorted(allowed-actual)}")
    return sorted(actual)


def untracked(*spec):
    return git("ls-files", "-o", "--exclude-standard", "-z", "--", *spec)


def review():
    # Frame each piece: file contents may include NULs or look like paths.
    digest = hashlib.sha256()

    def add(data):
        digest.update(len(data).to_bytes(8, "big"))
        digest.update(data)

    add(git("rev-parse", "HEAD"))
    add(git("ls-files", "--stage", "-z"))
    add(git("diff", "--binary", "--no-ext-diff", "--no-textconv", "HEAD", "--"))
    for name in paths(untracked()):
        p = Path(name)
        add(os.fsencode(name))
        add(str(p.lstat().st_mode).encode())
        add(os.fsencode(os.readlink(p)) if p.is_symlink() else p.read_bytes())
    return digest.hexdigest()


def snapshot(flow_path=None):
    """Keep the existing Git blob format, including untracked names and object IDs."""
    head = git("rev-parse", "HEAD").decode().strip()
    if flow_path is None:
        payload = git("diff", "HEAD")
    else:
        rel = flow_path.resolve().relative_to(Path.cwd().resolve()).as_posix()
        spec = (".", ":(exclude,literal)" + rel)
        payload = git("diff", "HEAD", "--", *spec)
        names = paths(untracked(*spec))
        if names:
            payload += git("ls-files", "-o", "--exclude-standard", "--", *spec)
            for i in range(0, len(names), 32):
                payload += git("hash-object", "--", *names[i:i+32])
    return {"head": head, "diff_hash": git("hash-object", "--stdin", data=payload).decode().strip()}


def same_tree(branch):
    def tree(ref):
        return git("rev-parse", "--verify", "--end-of-options", ref + "^{tree}")
    return tree("HEAD") == tree(branch)
