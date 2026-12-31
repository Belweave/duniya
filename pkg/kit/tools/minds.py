#!/usr/bin/env python3
"""Two who play against each other (skills/duniya/references/minds.md, pkg/kit/src/plans.blood and minds.blood): one wants past, the other guards. `minds/` beside this has their game's rule and a trial of many of them.

  - without a picture, some hundred times: whoever is better wins more, on both sides, rung by rung; who fears the water keeps further from it and takes longer; nobody who is good falls in; and all of it is the same to
    the last bit as on every other kind of machine (`out/minds-<kind>.txt`);
  - and the page's game, made as the page says: they play by themselves, somebody takes a side, the tape comes to its hash.

  minds.py [--says] [--plants] [--trial]
    --says     every number
    --trial    only the first half: it wants no built program
    --plants   one fault at a time in a copy of the parts: each has to be found by the first half

DUNIYA_BIN names a program that is built already; without it bin/duniya of this folder is taken. No window, no sound.
The last line is GREEN or RED. Exit: 0 all held, 1 not, 2 it could not be begun."""
import importlib.util, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
HERE, OUT, PAGE = ROOT / "pkg/kit/tools/minds", ROOT / "pkg/kit/out", ROOT / "skills/duniya/references/minds.md"
PROGRAM = Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin/duniya")
MANY = 60
# How good the first is, how good the second, `fears`, `waits`, in hundredths.
RUNGS = [(a, b, 100, 100) for a in (0, 50, 100) for b in (0, 50, 100)]
LIKES = [(100, 100, 30, 100), (100, 100, 250, 100)]
PLANTS = [
    ("nobody foresees where the other will be", "kit/src/minds.blood", "gone += by; ahead += by", "gone += by * 0.0; ahead += by * 0.0; across = 0.0"),
    ("the best of what was tried is not kept", "kit/src/plans.blood", "if c < best.costs { best = p; best.costs = c }\n    }\n    best.kept", "if c > best.costs { best = p; best.costs = c }\n    }\n    best.kept"),
    ("the table does not know the holes", "lab/src/duel.blood", "if risks(g.at, 0.2) > 0.0 { .None } else", "if false { .None } else"),
    ("the ladder is one rung", "kit/src/minds.blood", "    let i = std.num.min(y.to_u64(), ladder.len() - 2)\n    ladder[i].to(ladder[i + 1], y - i.to_f32())", "    if y < 0.0 { ladder[0] } else { ladder[1] }"),
]
red = []


def hold(what, is_so, more=""):
    print(f"   {'ok' if is_so else 'NO'}: {what}{'' if is_so else ' -- ' + str(more)[:700]}", flush=True)
    if not is_so: red.append(what)
    return is_so


def lab(at, fault=None):
    """A small workspace: the parts, the rule and the trial. It takes no built engine."""
    for p in ("api", "kit", "scene", "camera", "core"): shutil.copytree(ROOT / "pkg" / p, at / "pkg" / p, ignore=shutil.ignore_patterns("tools", "starter", "words", "out"), dirs_exist_ok=True)
    (at / "pkg/lab/src").mkdir(parents=True, exist_ok=True)
    for f in HERE.glob("*.blood"): shutil.copy2(f, at / "pkg/lab/src" / f.name)
    # The program round the trial is written here: a file in the kit's folder is the kit's, and that is no program.
    (at / "pkg/lab/src/main.blood").write_text("namespace game\n\npub fn main() fails { std.sys.IoError } { provide { std.sys.Host } { trial([(std.num.parse_u64(a) ?? 0).to_f32() for a in std.os.args()])? } }\n")
    pin = (ROOT / "workspace.blood").read_text().split('toolchain: "')[1].split('"')[0]
    (at / "workspace.blood").write_text(f'Workspace {{ members: ["pkg/*"], toolchain: "{pin}" }}\n')
    (at / "pkg/lab/package.blood").write_text('Package {\n    name: "lab"\n    entry: "game.main"\n    deps: [Dep { name: "api", allow_ffi: true }, Dep { name: "kit", allow_ffi: true }, Dep { name: "core" }]\n    caps: [.Stdio, .Env]\n    ffi: Ffi {}\n}\n')
    if fault:
        p = at / "pkg" / fault[1]; t = p.read_text()
        if fault[2] not in t: return f"the plant `{fault[0]}` finds its text no more"
        p.write_text(t.replace(fault[2], fault[3], 1))
    r = subprocess.run(["blood", "build", "--release", "game.main", "-o", "lab"], cwd=at, capture_output=True, text=True)
    return None if r.returncode == 0 else r.stdout + r.stderr


def trial(at, says):
    """What the many come to, as (what, whether it is so, the numbers)."""
    def one(line):
        r = subprocess.run([at / "lab", str(MANY), *map(str, line)], capture_output=True, text=True)
        return json.loads(r.stdout) if r.returncode == 0 else {"error": r.stderr}
    with ThreadPoolExecutor(3) as pool: got = dict(zip(RUNGS + LIKES, pool.map(one, RUNGS + LIKES)))
    if any("error" in q for q in got.values()): return got, [("the trial runs", False, [q for q in got.values() if "error" in q][0])]
    if says:
        for k, q in got.items(): print(f"      {k}: past {q['past']}, caught {q['caught']}, wet {q['wet']}, late {q['late']}; {q['seconds']:.1f} s, {q['near']:.2f} m from a hole, {q['lunges']:.1f} lunges")
    past = {(a, b): got[(a, b, 100, 100)]["past"] for a in (0, 50, 100) for b in (0, 50, 100)}
    by_first = [sum(past[(a, b)] for b in (0, 50, 100)) for a in (0, 50, 100)]; by_second = [sum(past[(a, b)] for a in (0, 50, 100)) for b in (0, 50, 100)]
    bold, shy = got[LIKES[0]], got[LIKES[1]]
    return got, [
        (f"with every rung the first gets past more often: {by_first} of {3 * MANY}, and against each guard who is at the top more than who is at the foot", by_first[1] > by_first[0] + 12 and by_first[2] > by_first[1] + 8 and all(past[(100, b)] > past[(0, b)] + MANY * 0.15 for b in (0, 50, 100)), past),
        (f"and every guard that is better lets fewer past: {by_second} of {3 * MANY}", by_second[0] > by_second[1] + 12 and by_second[1] > by_second[2] + 8, by_second),
        (f"it is a game: with both at the top {past[(100, 100)]} of {MANY} get past", 0.12 * MANY < past[(100, 100)] < 0.75 * MANY, past),
        ("whoever is good hardly ever falls into the water", sum(got[(100, b, 100, 100)]["wet"] for b in (0, 50, 100)) <= 0.05 * 3 * MANY, [got[(100, b, 100, 100)]["wet"] for b in (0, 50, 100)]),
        (f"who fears it keeps further from it, {shy['near']:.2f} m and {bold['near']:.2f}, and takes longer: {shy['seconds']:.1f} s and {bold['seconds']:.1f}", shy["near"] > bold["near"] + 0.3 and shy["seconds"] > bold["seconds"], (shy, bold)),
    ]


def same_bits(got):
    host = subprocess.run([ROOT / "tools/host.sh"], capture_output=True, text=True).stdout.strip()
    lines = ["# duniya minds v1: a mark of every place in so many duels of each kind"] + [f"{'-'.join(map(str, k))} {MANY} {q['mark']:016x}" for k, q in got.items()]
    OUT.mkdir(exist_ok=True); mine = OUT / f"minds-{host}.txt"; mine.write_text("\n".join(lines) + "\n")
    for p in sorted(OUT.glob("minds-*.txt")):
        if p != mine: hold(f"the same bits as {p.name}", p.read_text().splitlines() == lines, [x for x in zip(lines, p.read_text().splitlines()) if x[0] != x[1]][:2])


def plays(base):
    """The page's game, as somebody makes it."""
    spec = importlib.util.spec_from_file_location("places", ROOT / "pkg/kit/tools/places.py"); places = importlib.util.module_from_spec(spec); spec.loader.exec_module(places)
    places.PAGE = PAGE
    y = places.Yard(base, "river", "past-them", dict(os.environ, DUNIYA_QUIET_S="120"))
    red.extend(places.red); places.red = red
    if red: return
    def one(name): return json.loads(y.do("game-state", "--only", name)["fields"][0]["value"])  # a long field is said only when it is asked for
    try:
        for _ in range(8): y.do("step", "300")
        g = y.state(); hold(f"nobody touches anything, and they play by themselves: the {g['number']}th in forty seconds, and nobody has won or lost", g["number"] >= 3 and not g["there"] and g["won"] + g["lost"] == 0, {k: g[k] for k in ("number", "there", "won", "lost")})
        while one("duel.ends") != "NotYet": y.do("step", "20")
        a = one("duel.skaters.0.at.x"); y.do("step", "30", "--push", "go=1,0"); g = y.state(); b = one("duel.skaters.0.at.x")
        hold("a hand takes the first, and it goes where the hand says: to the right", g["there"] and b < a - 0.5, (a, b))
        for _ in range(12):
            y.do("step", "120", "--push", "go=0,1"); g = y.state()
            if g["won"] + g["lost"]: break
        hold(f"it ends, and is counted: {g['won']} won, {g['lost']} lost, and the next one is {'better' if g['won'] else 'weaker'}", g["won"] + g["lost"] == 1 and (g["level"] > 0.3) == bool(g["won"]), g["level"])
        end = y.do("step", "240"); hold("then one is the other one", y.state()["mine"] == 1, y.state()["mine"])
        y.tape("river.tape", end); y.back(1000, end)
    finally: y.do("daemon-stop")


def main(a):
    base = Path(tempfile.mkdtemp(prefix="duniya-minds-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    says = "--says" in a
    if "--plants" in a:
        for fault in PLANTS:
            at = base / "lab"; shutil.rmtree(at, ignore_errors=True); no = lab(at, fault)
            if no: hold(f"planted: {fault[0]}", False, no); continue
            found = [w for w, so, _ in trial(at, says)[1] if not so]
            hold(f"planted: {fault[0]}: found by `{found[0][:90] if found else 'nothing'}`", bool(found))
    else:
        no = lab(base / "lab")
        if not hold("the rule and its trial build", not no, no): print("RED: it does not build"); return 1
        got, what = trial(base / "lab", says)
        for w, so, more in what: hold(w, so, more)
        if not red: same_bits(got)
        if "--trial" not in a:
            if not PROGRAM.is_file(): print(f"RED: there is no {PROGRAM}: build it, or name one in DUNIYA_BIN"); return 2
            plays(base)
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    shutil.rmtree(base)
    print(f"GREEN: {len(PLANTS)} planted faults were found" if "--plants" in a else f"GREEN: {len(RUNGS + LIKES) * MANY} duels came out as the page says{'' if '--trial' in a else ', and its game plays, by hand and by tape'}"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
