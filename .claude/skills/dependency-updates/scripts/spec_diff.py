"""Summarise what changed in docs/apis/*.json.gz between a git ref and the working tree.

Usage: uv run python .claude/skills/dependency-updates/scripts/spec_diff.py [REF] [SPEC...]
REF defaults to HEAD; SPEC defaults to every spec in REF or the working tree. Stdlib only.
"""

import gzip
import json
import subprocess
import sys
from pathlib import Path

METHODS = {"get", "post", "put", "patch", "delete"}
APIS = "docs/apis"


def git(*args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(["git", *args], capture_output=True, check=False)


def load(ref: str | None, name: str) -> dict:
    """The spec at REF (None: the working tree), or {} when it does not exist there."""
    path = f"{APIS}/{name}.json.gz"
    if ref is None:
        return json.load(gzip.open(path)) if Path(path).exists() else {}
    raw = git("show", f"{ref}:{path}")
    return json.loads(gzip.decompress(raw.stdout)) if raw.returncode == 0 else {}


def spec_names(ref: str) -> list[str]:
    listed = git("ls-tree", "--name-only", f"{ref}:{APIS}").stdout.decode().split()
    on_disk = (p.name for p in Path(APIS).glob("*.json.gz"))
    return sorted(
        {n.removesuffix(".json.gz") for n in [*listed, *on_disk] if n.endswith(".json.gz")}
    )


def ops(spec: dict) -> dict[str, dict]:
    return {
        f"{m.upper()} {p}": o
        for p, item in spec.get("paths", {}).items()
        for m, o in item.items()
        if m in METHODS
    }


def schemas(spec: dict) -> dict[str, dict]:
    return spec.get("components", {}).get("schemas") or spec.get("definitions") or {}


def diff(old: dict, new: dict) -> list[str]:
    """One line per added or removed operation or schema, and per changed field or property."""
    out = []
    o_ops, n_ops = ops(old), ops(new)
    out += [
        f"+ {k}  {n_ops[k].get('summary', '')}".rstrip()
        for k in sorted(n_ops.keys() - o_ops.keys())
    ]
    out += [f"- {k}" for k in sorted(o_ops.keys() - n_ops.keys())]
    changed: dict[str, list[str]] = {}
    for k in sorted(n_ops.keys() & o_ops.keys()):
        for f in sorted(n_ops[k].keys() | o_ops[k].keys()):
            if n_ops[k].get(f) != o_ops[k].get(f):
                changed.setdefault(f, []).append(k)
    for f, ks in sorted(changed.items()):
        more = " ..." if len(ks) > 5 else ""
        out.append(f"~ {f} changed on {len(ks)} operation(s): {', '.join(ks[:5])}{more}")
    o_s, n_s = schemas(old), schemas(new)
    out += [f"+ schema {s}" for s in sorted(n_s.keys() - o_s.keys())]
    out += [f"- schema {s}" for s in sorted(o_s.keys() - n_s.keys())]
    for s in sorted(n_s.keys() & o_s.keys()):
        op_, np_ = o_s[s].get("properties", {}), n_s[s].get("properties", {})
        add, rem = sorted(np_.keys() - op_.keys()), sorted(op_.keys() - np_.keys())
        mod = sorted(k for k in np_.keys() & op_.keys() if np_[k] != op_[k])
        if add or rem or mod:
            out.append(f"~ schema {s}: +{add} -{rem} ~{mod}")
    return out


def main(argv: list[str]) -> int:
    ref = "HEAD"
    if (
        argv
        and not Path(f"{APIS}/{argv[0]}.json.gz").exists()
        and git("rev-parse", "--verify", "-q", argv[0]).returncode == 0
    ):
        ref = argv.pop(0)
    if git("rev-parse", "--verify", "-q", ref).returncode != 0:
        print(f"not a git ref: {ref}", file=sys.stderr)
        return 2
    names = argv or spec_names(ref)
    for name in names:
        old, new = load(ref, name), load(None, name)
        if not old and not new:
            print(f"no spec named {name!r} in {ref} or the working tree", file=sys.stderr)
            return 2
        if old != new:
            print(
                f"== {name}" + (" (new spec)" if not old else " (removed spec)" if not new else "")
            )
            print("\n".join(f"  {line}" for line in diff(old, new)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
