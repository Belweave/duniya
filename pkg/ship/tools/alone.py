#!/usr/bin/env python3
"""Shows that a bundle stands alone: runs the program inside it with an empty home, a bare path and a sandbox, with no window, and
holds what it computed against the development build's log, tick for tick.

  alone.py NAME.app FILE.tape...  [--pictures T,T=DIR]  [--pad FILE.pad]  [--open]

Each FILE.tape has its FILE.log beside it, written by the development build. With --pictures, those ticks of the first tape are
drawn by the bundle too, and must be, byte for byte, DIR/NAME-T.png, NAME being the tape's: the development build's pictures of
the same TAPE. A script's differ: its look is not rounded yet. With --pad, the window's frames are
gone through with no window and the session that is kept is left in PROOF/session.tape and .log, for the development build to play.
--open leaves the sandbox off: only to show that it was the sandbox that made a planted fault fail.

The sandbox refuses: every read under /Users, the home and the checkout, but of the bundle, the empty home and the tape; every
write but into that home (and, for pictures, the system's shader cache of this bundle); every other program; the network. That it
does refuse is tried each time. PROOF is the folder `proof` beside the bundle. Exit: 0 all held; 1 not; 2 a wrong word."""
import os, plistlib, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT, HOME = Path(__file__).resolve().parents[3], Path.home().resolve()
q = lambda p: '"' + str(p).replace("\\", "\\\\").replace('"', '\\"') + '"'


def profile(app, home, reads, may_run, cache):
    seen = {p for f in (app, home, *reads) for p in Path(f).parents}
    return "\n".join(["(version 1)", "(allow default)", "(deny network*)", "(deny process-exec*)", f"(allow process-exec* {' '.join(f'(literal {q(p)})' for p in may_run)})",
        f'(deny file-read* (subpath "/Users") (subpath {q(HOME)}) (subpath {q(ROOT)}))',
        f"(allow file-read-metadata {' '.join(f'(literal {q(p)})' for p in sorted(seen))})",
        f"(allow file-read* (subpath {q(app)}) (subpath {q(home)}) {' '.join(f'(literal {q(r)})' for r in reads)})",
        "(deny file-write*)", f'(allow file-write* (subpath {q(home)}) (literal "/dev/null") (literal "/dev/dtracehelper"){f" (subpath {q(cache)})" if cache else ""})'])


def differing(got, want):
    """What is wrong with a log: what its head names (the room, the game half), and the ticks whose hashes differ. And how many ticks there are."""
    def parts(text):
        lines = [l.split(" ", 1) for l in text.splitlines()]
        return {w: x for w, x in lines if not w.isdigit()}, {int(w): x for w, x in lines if w.isdigit()}
    (head, a), (wanted, b) = parts(got), parts(want)
    return [w for w in ("room", "image") if head.get(w) != wanted.get(w) or w not in head], sorted(i for i in a.keys() | b.keys() if a.get(i) != b.get(i)), len(b)


def main(a):
    pictures, pad, sandbox, rest = None, None, True, []
    while a:
        w = a.pop(0)
        if w == "--pictures": pictures = a.pop(0).split("=", 1)
        elif w == "--pad": pad = Path(a.pop(0)).resolve()
        elif w == "--open": sandbox = False
        elif w.startswith("-"): print(__doc__); return 2
        else: rest.append(Path(w).resolve())
    if len(rest) < 1 or (len(rest) < 2 and not pad): print(__doc__); return 2
    app, tapes = rest[0], rest[1:]
    info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    program = app / "Contents/MacOS" / info["CFBundleExecutable"]
    proof = app.parent / "proof"; proof.mkdir(exist_ok=True)
    cache = Path(subprocess.run(["getconf", "DARWIN_USER_CACHE_DIR"], capture_output=True, text=True).stdout.strip()).resolve() / info["CFBundleIdentifier"]
    red = []

    def go(name, words, reads, may_run=(), command=None, draws=False):
        home = proof / f"home-{name}"; shutil.rmtree(home, ignore_errors=True); home.mkdir()
        rules = profile(app, home, reads, [program, *may_run], cache if draws else None)
        full = [*(["/usr/bin/sandbox-exec", "-p", rules] if sandbox else []), *(command or [str(program), *words])]
        r = subprocess.run(full, env={"HOME": str(home), "PATH": "/usr/bin:/bin"}, cwd="/", capture_output=True, text=True, timeout=300)
        return r, home, home / "Library/Application Support" / info["CFBundleIdentifier"]

    # The sandbox itself, tried: what it must refuse, and what it must not.
    if sandbox:
        for what, f, may in (("the checkout", ROOT / "AGENTS.md", False), ("Blood", HOME / ".blood/bin/blood", False), ("the bundle", app / "Contents/Info.plist", True)):
            r, _, _ = go("try", [], [], ["/bin/cat"], ["/bin/cat", str(f)])
            if (r.returncode == 0) != may: red.append(f"sandbox: reading {what} was {'refused' if may else 'let through'}")
        r, _, _ = go("try", [], [], ["/bin/sh"], ["/bin/sh", "-c", "/usr/bin/true"])
        if r.returncode == 0: red.append("sandbox: another program could be started")
        if not red: print("sandbox: refuses the checkout, ~/.blood and other programs; lets the bundle be read")

    def tape(t):
        words, draws = [f"replay={t}"], pictures is not None and t == tapes[0]
        if draws: words.append(f"pictures={pictures[0]}")
        r, home, saves = go(t.stem, words, [t], draws=draws)
        log, bad = saves / "replay.log", []
        if r.returncode or not log.exists(): return [f"{t.stem}: exit {r.returncode}: {' | '.join((r.stdout + r.stderr).split(chr(10))).strip(' |')[-400:]}"], ""
        other, odd, n = differing(log.read_text(), t.with_suffix(".log").read_text())
        if odd or n < 1: bad.append(f"{t.stem}: {len(odd)} of {n} ticks differ, the first is tick {odd[0] if odd else 0}")
        if other: bad.append(f"{t.stem}: another {' and another '.join(other)} than in the development build's log")
        line = f"{t.stem}: ticks={n} differ={len(odd)}"
        if draws:
            for k in pictures[0].split(","):
                one, two = saves / f"replay-{k}.png", Path(pictures[1]) / f"{t.stem}-{k}.png"
                same = one.exists() and two.exists() and one.read_bytes() == two.read_bytes()
                if not same: bad.append(f"{t.stem}: the picture of tick {k} is not {two}")
                line += f"; picture {k} {'the same bytes' if same else 'DIFFERS'}"
        out = [str(f.relative_to(home)) for f in home.rglob("*") if f.is_file() and saves not in f.parents]
        if out: bad.append(f"{t.stem}: it wrote outside its own folder: {out}")
        return bad, line

    # Each has a home of its own, so they need not wait for one another.
    with ThreadPoolExecutor(4) as pool:
        for bad, line in pool.map(tape, tapes):
            red += bad
            if line: print(line)
    if pad:
        r, home, saves = go("pad", [f"pad={pad}"], [pad])
        if r.returncode or not (saves / "session.tape").exists(): red.append(f"pad: exit {r.returncode}: {' | '.join((r.stdout + r.stderr).split(chr(10))).strip(' |')[-400:]}")
        else:
            for end in ("tape", "log"): shutil.copyfile(saves / f"session.{end}", proof / f"session.{end}")
            print(f"pad: {r.stdout.strip().splitlines()[-1].split(' kept')[0]}; kept in Library/Application Support/{saves.name}: {' '.join(sorted(f.name for f in saves.iterdir()))}")
    s = subprocess.run(["codesign", "--verify", "--strict", "--deep", str(app)], capture_output=True, text=True)
    if s.returncode and sandbox: red.append(f"the bundle is not as it was signed: {s.stderr.strip()}")
    for x in red: print(f"NOT HELD {x}")
    print("RED" if red else f"GREEN: it stands alone{'' if sandbox else ' (sandbox OFF: this proves nothing)'}")
    return 1 if red else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
