#!/usr/bin/env python3
"""Times how long a bundle takes to its first picture, drawn off screen at the window's size: cold and warm.

  start.py NAME.app [--cold N] [--warm N]      (5 and 5)

macOS keeps compiled shaders by bundle identifier. A cold start is therefore a copy of the bundle with an identifier this machine
has never seen, signed again; that the system had nothing for it before, and has after, is held each time. A warm start is that copy
once more. `wall` is from the start of the process to its end, with the picture written; `picture` is the program's own count from
the first line of its main. The bundle's bytes are in memory, not read from the disk: a start after the Mac's own start is slower
by that. Run it through `tools/quiet.sh run`. The copies and their shader folders are removed. Exit 0 when every start was one."""
import os, plistlib, re, shutil, statistics, subprocess, sys, time
from pathlib import Path


def main(a):
    if not a or a[0].startswith("-"): print(__doc__); return 2
    n = {"cold": 5, "warm": 5}
    for k in n:
        if f"--{k}" in a: n[k] = int(a[a.index(f"--{k}") + 1])
    app = Path(a[0]).resolve()
    info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    caches = Path(subprocess.run(["getconf", "DARWIN_USER_CACHE_DIR"], capture_output=True, text=True).stdout.strip()).resolve()
    work = app.parent / "proof/start"; shutil.rmtree(work, ignore_errors=True); work.mkdir(parents=True)
    got, made = {"cold": [], "warm": []}, []

    def start(kind, copy, home):
        t = time.perf_counter()
        r = subprocess.run([copy / "Contents/MacOS" / info["CFBundleExecutable"], "first"], env={"HOME": str(home), "PATH": "/usr/bin:/bin"}, cwd="/", capture_output=True, text=True, timeout=120)
        wall = (time.perf_counter() - t) * 1000
        said = {k: int(v) for k, v in re.findall(r"(ready_ms|pictures_ms)=(\d+)", r.stdout)}
        if r.returncode or "check=ok" not in r.stdout: raise SystemExit(f"RED: a {kind} start failed: {r.stdout}{r.stderr}")
        got[kind].append((wall, said["pictures_ms"], said["ready_ms"]))

    try:
        for i in range(n["cold"]):
            name = f"{info['CFBundleIdentifier']}.start{os.getpid()}n{i}"
            copy, home, cache = work / f"{i}.app", work / f"home{i}", caches / name
            home.mkdir(); subprocess.run(["cp", "-Rc", app, copy], check=True); made.append(cache)
            (copy / "Contents/Info.plist").write_bytes(plistlib.dumps(dict(info, CFBundleIdentifier=name)))
            subprocess.run(["codesign", "--force", "--sign", "-", "--identifier", name, copy], check=True, capture_output=True)
            if cache.exists(): raise SystemExit(f"RED: the system knew {name} before")
            start("cold", copy, home)
            if not cache.exists(): raise SystemExit(f"RED: the system kept nothing for {name}: this was no cold start")
            for _ in range(n["warm"] if i == 0 else 0): start("warm", copy, home)
    finally:
        for c in made: shutil.rmtree(c, ignore_errors=True)
        shutil.rmtree(work, ignore_errors=True)
    for kind, x in got.items():
        if x:
            col = lambda k: f"{statistics.median(v[k] for v in x):.0f} (worst {max(v[k] for v in x):.0f})"
            print(f"{kind}: starts={len(x)} wall_ms={col(0)} picture_ms={col(1)} of which ready_ms={col(2)}")
    return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
