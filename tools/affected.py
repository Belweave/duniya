#!/usr/bin/env python3
"""Which packages can a change have broken? Prints their folders, one a line: every package under
pkg/ and examples/ with a file that differs from BASE (default origin/main) or is not tracked yet, and every
package that depends on one, however far off. Prints `ALL` when it cannot tell: no such BASE, or a
change to what every package stands on (the workspace, vendor/). A change to game/ counts as one to `play`
and `live`, which build it. Documents affect no package.

  tools/affected.py [BASE]       tools/affected.py --files FILE...   (as if these had changed)"""
import re, subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent

def git(*a):
    r = subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True)
    return r.stdout.splitlines() if r.returncode == 0 else None

def changed(base):
    since = git("merge-base", base, "HEAD")
    if not since: return None
    a, b = git("diff", "--name-only", since[0]), git("ls-files", "-o", "--exclude-standard")
    return None if a is None or b is None else a + b

def main():
    a = sys.argv[1:]
    files = a[1:] if a[:1] == ["--files"] else changed(a[0] if a else "origin/main")
    if files is None: return ["ALL"]
    folder, deps = {}, {}
    for f in sorted(root.glob("pkg/*/package.blood")) + sorted(root.glob("examples/*/package.blood")) + sorted(root.glob("tools/*/package.blood")):
        names = re.findall(r'name: *"([a-z_0-9]+)"', f.read_text())
        folder[names[0]] = f"{f.parent.parent.name}/{f.parent.name}"; deps[names[0]] = set(names[1:])
    name = {v: k for k, v in folder.items()}
    hit = set()
    for f in files:
        p = f.split("/")
        if p[0] in ("pkg", "examples", "tools") and len(p) > 2:
            at = "/".join(p[:2])
            if at in name: hit.add(name[at])
            # A tool that is no package has no tests, and what is gone breaks its users at `blood check`.
            elif p[0] == "pkg" and (root / at).exists(): return ["ALL"]
        elif p[0] == "game": hit |= {"play", "live"}
        elif p[0] in ("vendor", "workspace.blood", "package.lock", ".gitmodules"): return ["ALL"]
    while True:
        more = {n for n, d in deps.items() if d & hit} - hit
        if not more: break
        hit |= more
    return [folder[n] for n in sorted(hit)]

print("\n".join(main()))
