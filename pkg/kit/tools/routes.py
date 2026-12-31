#!/usr/bin/env python3
"""The lab of the ways (pkg/kit/src/legs, wishes): `routes/` beside this, built with the kit as it is.

  routes.py build
  routes.py plans FROM MANY SHOW FILE.png [easy]   ways from above, as lines
  routes.py wrongs FROM MANY WISH              what is wrong with those that come out, in words
  routes.py proof WISH FROM MANY [desert|night|snow|harbour] [plants]   every course out of so many seeds, driven over the triangles of its level; `plants`: with faults put in
  routes.py check FILE.blood [desert|night|snow|harbour] [OUT.png]      what is wrong with a course that is given as text, whoever drew it, with a picture
  routes.py sheet OUT.png                      twenty-four courses for the eye, as unlike each other as they come, in four worlds, each with a name
  routes.py browser [MANY]                     so many seeds of every wish, here and in a browser with no window: one number for all that comes of them, and it is the same
  routes.py times WISH [FROM MANY]             how long one waits for a course, and for its level
  routes.py bake SEED WISH NAME FILE.blood     one of them as a constant of a game's source"""
import os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent / "routes"
LAB = ROOT / "out/routes"


def put(a, b):
    if not b.exists() or a.read_bytes() != b.read_bytes():
        b.parent.mkdir(parents=True, exist_ok=True); shutil.copy(a, b)


def build(lab=LAB, name="lab", sources=None, main="lab.main", how=("--release",)):
    """A small workspace of its own: the kit as it is, and beside it the sources of a program."""
    sources = sources or {f.name: f.read_text() for f in (HERE / "src").glob("*.blood")}
    kept = set()
    for p in ("api", "kit", "scene", "camera", "core"):
        for f in (ROOT / "pkg" / p).rglob("*.blood"):
            rel = f.relative_to(ROOT / "pkg" / p)
            if rel.parts[0] in ("tools", "starter", "words") or f.name.endswith("_tests.blood"): continue
            put(f, lab / "pkg" / p / rel); kept.add(lab / "pkg" / p / rel)
    for n, text in sources.items(): put_text(lab / "pkg/lab/src" / n, text); kept.add(lab / "pkg/lab/src" / n)
    put_text(lab / "workspace.blood", 'Workspace { members: ["pkg/*"], toolchain: "0.0.26" }\n')
    put_text(lab / "pkg/lab/package.blood", (HERE / "package.blood").read_text().replace("lab.main", main))
    for f in (lab / "pkg").rglob("*.blood"):
        if f not in kept and f.name != "package.blood": f.unlink()
    got = subprocess.run(["blood", "build", *how, main, "-o", name], cwd=lab, capture_output=True, text=True)
    if got.returncode: sys.exit(got.stdout + got.stderr)


def proof_lab(given):
    """Rays on the level that examples/ways builds of a course (proof/): it knows nothing of the maker. `given`: the text of a course. Each has a folder of its own: two at once in one would each be told of the other's walls."""
    game, lab = ROOT / "examples/ways/game/src", ROOT / f"out/proof/{given.stem}"
    text = re.sub(r"(pub const )\w+(: kit.Route)", r"\1GIVEN\2", given.read_text(), count=1)
    build(lab, "lab", {**{n: (game / n).read_text() for n in ("dressed.blood", "worlds.blood", "forms.blood", "poster.blood")},
                       "wishes.blood": (HERE / "src/kart.blood").read_text().replace("namespace lab", "namespace game").replace("pub const KART:", "pub const TOY:"),
                       "given.blood": text, **{f.name: f.read_text() for f in (HERE / "proof").glob("*.blood")}}, "game.main")
    return lab / "lab"


def check(f, world="desert", out=None):
    """WHAT IS WRONG WITH ANY COURSE, made or drawn by hand, given as text: by the maker's check and by the one that stands apart; with the place, and a picture from above on which each fault is a numbered ring."""
    said = subprocess.run([str(proof_lab(Path(f))), "given", "0", "0", world, "check"], check=True, stdout=subprocess.PIPE, text=True).stdout.splitlines()
    ways = [[tuple(map(float, p.split(","))) for p in l.split()[1:]] for l in said if l.startswith("way ")]
    faults = []
    for l in said:
        if l.startswith("way "): continue
        at = re.search(r"\((-?[\d.]+) (-?[\d.]+) (-?[\d.]+)\)", l) if l.startswith("FAULT") else None
        if at: faults.append((float(at[1]), float(at[3]))); l = f"[{len(faults)}] {l}"
        print(l.replace("FAULT 0 ", ""))
    if out:
        xs, zs = [p[0] for w in ways for p in w], [p[1] for w in ways for p in w]
        k = 900 / max(max(xs) - min(xs), max(zs) - min(zs)); at = lambda x, z: (50 + (max(xs) - x) * k, 50 + (max(zs) - z) * k)
        ink = {0: "#123b46", 1: "#d64026", 2: "#b79a5a", 3: "#e0a526"}
        s = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1000" style="background:#f3e6c8">']
        for w in ways:
            for a, b in zip(w, w[1:] + (w[:1] if w is ways[0] else [])): (x, y), (u, v) = at(*a[:2]), at(*b[:2]); s.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{u:.1f}" y2="{v:.1f}" stroke="{ink[int(a[3])]}" stroke-width="{12*k:.1f}" stroke-linecap="round"/>')
        for n, f in enumerate(faults, 1): x, y = at(*f); s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="none" stroke="#c0102a" stroke-width="4"/><text x="{x+20:.1f}" y="{y-12:.1f}" font-size="22" font-family="Helvetica" fill="#c0102a">{n}</text>')
        LAB.mkdir(parents=True, exist_ok=True); picture("\n".join(s) + "</svg>", 1000, 1000, out)


def proof(wish, first, many, *rest):
    lab, hands = proof_lab(HERE / "kept/kind.blood"), 3
    each = -(-int(many) // hands)
    go = lambda k: subprocess.run([str(lab), wish, str(int(first) + k * each), str(each), *rest], check=True, stdout=subprocess.PIPE, text=True, preexec_fn=lambda: os.nice(10)).stdout
    with ThreadPoolExecutor(hands) as ex: print("".join(ex.map(go, range(hands))), end="")


def times(wish, first="1", many="600", world="desert"):
    """How long a key press waits for a course: trying seeds until one comes out, and then its whole level. Measured from outside, one process, nothing beside it."""
    lab, took = str(proof_lab(HERE / "kept/kind.blood")), {}
    subprocess.run([lab, wish, first, "1", world, "tries"], check=True, stdout=subprocess.PIPE)
    for how in ("tries", "levels"):
        t = time.perf_counter(); said = subprocess.run([lab, wish, first, many, world, how], check=True, stdout=subprocess.PIPE, text=True).stdout; took[how] = time.perf_counter() - t
    made = int(re.search(r"(\d+) courses out of", said)[1])
    print(f"{made} courses out of {many} seeds: {took['tries'] / max(made, 1) * 1000:.0f} ms of trying seeds for each, and {(took['levels'] - took['tries']) / max(made, 1) * 1000:.0f} ms for its whole level")


def browser(many="400"):
    """The same seeds on this machine and in WebAssembly, by a browser with no window: every place of every course and every corner of what is laid, dressed and solid of it."""
    sys.path.insert(0, str(ROOT / "pkg/page/tools")); sys.dont_write_bytecode = True
    import browser as web
    if not web.found(): sys.exit("NOT CHECKED: there is no browser here (DUNIYA_BROWSER names one)")
    lab, made = ROOT / "out/routes-web", {f: (HERE / "src" / f).read_text() for f in ("kart.blood", "wish.blood")} | {"sum.blood": (HERE / "web/sum.blood").read_text()}
    build(lab, "lab", made | {"main.blood": (HERE / "web/main.blood").read_text()})
    # As `duniya page` builds a game.
    build(lab, "lab.wasm", made, "lab.ways_sum", ("--release", "--lto", "full", "--opt", "s", "--target", "wasm32-unknown-unknown", "--emit", "cdylib"))
    bad, all = [], 0
    # Where each begins: near a number that gives one, for a wish that few numbers meet compares nothing otherwise.
    names = {"kart": 1, "kind": 14500, "pass": 5500, "leaps": 1, "dark": 1, "streets": 45200, "river": 1}
    here = lambda k, first: int(subprocess.run([str(lab / "lab"), str(k), str(first), many], check=True, stdout=subprocess.PIPE, text=True).stdout)
    with web.Server(lab, {"index.html": b"<!doctype html><title>ways</title>"}) as server, web.Browser() as b:
        tab = web.Tab(b, server.url)
        asks = tab.eval("(async () => { const m = await WebAssembly.compileStreaming(fetch('lab.wasm')); const asks = {}; for (const i of WebAssembly.Module.imports(m)) (asks[i.module] ??= {})[i.name] = () => { throw Error('it asked for ' + i.name) }; window.ways = (await WebAssembly.instantiate(m, asks)).exports; return WebAssembly.Module.imports(m).map(i => i.name).join(' ') })()")
        if asks: print(f"   it asks the page for: {asks}")
        for k, (name, first) in enumerate(names.items()):
            mine, theirs = here(k, first), int(tab.eval(f"BigInt.asUintN(64, ways.ways_sum({k}, {first}, {many})).toString()", 600))
            all += mine % 4096
            print(f"   {name}: {mine % 4096} courses of {many} seeds from {first} on, {mine:016x} here and {theirs:016x} there"); bad += [name] if mine != theirs or mine % 4096 == 0 else []
        said = tab.eval("navigator.userAgentData?.brands.map(b => b.brand + ' ' + b.version).join(', ') ?? navigator.userAgent")
    if bad: sys.exit(f"RED: not the same in a browser: {', '.join(bad)}")
    print(f"GREEN: {all} courses, each with its road, ground, things and rails, the same to the last bit in {said}")


def put_text(f, t):
    if not f.exists() or f.read_text() != t: f.parent.mkdir(parents=True, exist_ok=True); f.write_text(t)


def run(*a): return subprocess.run([str(LAB / "lab"), *map(str, a)], check=True, stdout=subprocess.PIPE, text=True, preexec_fn=lambda: os.nice(5)).stdout


def picture(svg, wide, high, out):
    """An SVG as a PNG, by what the Mac has: Quick Look draws squares, so it is laid on one and cut."""
    side = max(wide, high)
    f = LAB / "sheet.svg"
    f.write_text(svg.replace(f'width="{wide}" height="{high}"', f'width="{side}" height="{side}"', 1))
    subprocess.run(["qlmanage", "-t", "-s", str(side), "-o", str(LAB), str(f)], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(f) + ".png", "-vf", f"crop={wide}:{high}:0:0", "-frames:v", "1", out], check=True)


def found(first, many, wish, hands=3):
    """The seeds that come out, looked for by a few processes side by side: (seed, how good, how soon its bends are seen)."""
    each = -(-many // hands)
    with ThreadPoolExecutor(hands) as ex: parts = list(ex.map(lambda k: run("seeds", first + k * each, each, wish), range(hands)))
    return [tuple(map(float, l.split())) for p in parts for l in p.splitlines()]


def plans(first, many, show, out, wish="kart"):
    """A sheet of ways from above. The higher the redder; a bridge over what it goes over."""
    all = found(int(first), int(many), wish)
    print(f"# {len(all)} of {many}")
    if not all: sys.exit("none of these seeds has a way: `routes.py losses MANY WISH WISH` says why")
    ways = []
    for l in run("plans", show, wish, ",".join(str(int(a[0])) for a in all)).splitlines():
        if l.startswith("#"): print(l); continue
        w = l.split()
        if w[0] == "byway": ways[-1][4].append([tuple(map(float, p.split(","))) for p in w[1:]]); continue
        if w[0] == "leap": ways[-1][5].append(int(w[1])); continue
        ways.append((w[1], float(w[2]), w[3], [tuple(map(float, p.split(","))) for p in w[4:]], [], []))
    cell, cols = 300, 6
    rows = -(-len(ways) // cols)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{cell*cols}" height="{cell*rows}" style="background:#f3e6c8">']
    low, high = (18, 59, 70), (214, 64, 38)
    for i, (seed, long, good, pts, byways, leaps) in enumerate(ways):
        xs, zs, ys = [p[0] for p in pts], [p[1] for p in pts], [p[2] for p in pts]
        k = min((cell - 50) / (max(xs) - min(xs)), (cell - 50) / (max(zs) - min(zs)), 0.95)
        at = lambda p: (cell * (i % cols) + cell / 2 - (p[0] - (max(xs) + min(xs)) / 2) * k, cell * (i // cols) + cell / 2 + 6 - (p[1] - (max(zs) + min(zs)) / 2) * k)
        n = len(pts)
        open_ = max(abs(pts[0][0] - pts[-1][0]), abs(pts[0][1] - pts[-1][1])) > 9        # it comes round to nowhere: nothing is drawn from its end to its beginning
        for b in byways: s.append('<polyline points="' + " ".join(f"{at(p)[0]:.1f},{at(p)[1]:.1f}" for p in b) + f'" fill="none" stroke="#e0a526" stroke-width="{7*k:.1f}"/>')
        for up in (0, 2, 1):
            for j in range(n):
                if pts[j][3] != up or open_ and j in (0, n - 1): continue
                a, b, c = at(pts[j - 1]), at(pts[j]), at(pts[(j + 1) % n])
                t = (pts[j][2] - min(ys)) / 16
                col = "#%02x%02x%02x" % tuple(int(l + (h - l) * min(max(t, 0), 1)) for l, h in zip(low, high))
                if up == 2: col = "#e8d9b0"
                if up == 1: s.append(f'<polyline points="{a[0]:.1f},{a[1]:.1f} {b[0]:.1f},{b[1]:.1f} {c[0]:.1f},{c[1]:.1f}" fill="none" stroke="#f3e6c8" stroke-width="{16.5*k:.1f}"/>')
                s.append(f'<polyline points="{a[0]:.1f},{a[1]:.1f} {b[0]:.1f},{b[1]:.1f} {c[0]:.1f},{c[1]:.1f}" fill="none" stroke="{col}" stroke-width="{12.4*k:.1f}"/>')
        for x in leaps: a = at(pts[x]); s.append(f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="{8*k:.1f}" fill="#e0a526"/>')
        a = at(pts[0])
        s.append(f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="4" fill="#f3e6c8"/><text x="{cell*(i%cols)+8}" y="{cell*(i//cols)+16}" font-size="12" font-family="Helvetica">{seed} · {long:.0f} m · {max(ys)-min(ys):.0f} m up · {good}</text>')
    picture("\n".join(s) + "</svg>", cell * cols, cell * rows, out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "proof": sys.exit(proof(*a[1:]))
    if a[0] == "times": sys.exit(times(*a[1:]))
    if a[0] == "check": sys.exit(check(*a[1:]))
    if a[0] == "browser": sys.exit(browser(*a[1:]))
    build()
    if a[0] == "six": print(run("six"))
    if a[0] in ("losses", "wrongs"): print(run(*a))
    if a[0] == "bake": Path(a[4]).write_text(run(*a[:4]))
    if a[0] == "plans": plans(*a[1:6])
    if a[0] == "sheet": sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True; import sheet; sheet.sheet(sys.modules[__name__], a[1])
