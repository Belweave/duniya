#!/usr/bin/env python3
"""What a game keeps of how it was played (D-194): a new game as `duniya new` makes it, with each choice of `kit.tape` in its door.blood, held to what skills/duniya/references/kept.md says of it.

  tape.py [--app] [--page] [--hour]
    --app    also the finished app, with no window: nothing on the disk, all of it, or the last seconds as a file, which the game's own folder and the app play again
    --page   also a page in a browser with no window: the same, handed to whoever plays; and what is offered when the game stops
    --hour   with either: an hour of a player's hands, as fast as it goes, with all of it kept and as a player has it: the memory at ten minutes and at sixty, and the disk

Without a word: the daemon and `play --unseen`. DUNIYA_BIN names a program that is built already; without it bin/duniya of this folder is taken. No window, no sound.
The last line is GREEN or RED. Exit: 0 all held, 1 not, 2 it could not be begun."""
import json, os, random, shutil, subprocess, sys, tempfile, time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import places
from places import PROGRAM, ROOT, hold, red

PAGE = (ROOT / "skills/duniya/references/kept.md").read_text()
MAC = sys.platform == "darwin"


class Yard(places.Yard):
    """A new game with two buttons more: one hands the tape out, and by the other the game breaks, as one that asks for a name nobody has."""
    def __init__(self, base, env):
        self.at, self.env = base / "yard", env
        subprocess.run([PROGRAM, "new", "yard", "--json"], cwd=base, env=env, capture_output=True)
        self.edit("feel.blood", 'kit.button("skip")]', 'kit.button("skip"), kit.button("report"), kit.button("breaks")]')
        self.edit("feel.blood", 'kit.by("skip", "Enter")', 'kit.by("skip", "Enter"), kit.by("report", "R"), kit.by("breaks", "B")')
        self.edit("feel.blood", 'kit.by("skip", "pad.east")', 'kit.by("skip", "pad.east"), kit.by("report", "pad.north"), kit.by("breaks", "pad.lb")')
        self.line = next(l for l in PAGE.split("\n") if l.startswith('    if kit.hand(HANDS, 0).pressed("report")')) + "\n"; says = next(l for l in PAGE.split("\n") if l.startswith("const REPORTS: str"))
        with open(self.at / "game/src/game.blood", "a") as f: f.write("\n" + says + "\n")
        hold("who makes a report is told first that it has what they typed", "typed" in says and "hands_out_tape" in self.line)
        self.edit("game.blood", "    moves(mut g)\n", "    moves(mut g)\n" + self.line + '    if kit.hand(HANDS, 0).pressed("breaks") { let _ = kit.hand(HANDS, 0).pressed("what nobody has") }\n')
        self.said = ""
        self.door = (self.at / "game/src/door.blood").read_text()

    def keeps(self, what):
        """Its choice, as door.blood has it; empty for none."""
        line = f"    kit.tape(mut t, {what})\n" if what else ""
        if what: hold(f"the page has {what.split('(')[0]}", f"kit.tape(mut t, {what.split('(')[0]}" in PAGE)
        a = "    kit.feel<State>("; assert self.door.count(a) == 1
        (self.at / "game/src/door.blood").write_text(self.door.replace(a, line + a))


def hands(ticks, more=(), seed=3, each=1):
    """A script of somebody who plays: the sticks go elsewhere every tenth of a second or so, or `each` times as seldom. `more`: (tick, button)."""
    r, out, t, more = random.Random(seed), [], 0, sorted(more)
    while t < ticks:
        n = min(r.randint(4, 16) * each, ticks - t); stick = f"left={r.uniform(-1, 1):.2f},{r.uniform(-1, 1):.2f} right={r.uniform(-1, 1):.2f},{r.uniform(-.3, .3):.2f}"
        if more and t + n > more[0][0]: out += [f"{max(n - 2, 1)} {stick}", f"2 {stick} {more.pop(0)[1]}"]
        else: out.append(f"{n} {stick}")
        t += n
    return "\n".join(out) + "\n"


def made(y):
    """While it is made: all is kept, unless the game wants none; then what would go back says so, and what needs no going back works."""
    print("== while it is made", flush=True)
    y.do("load", "--replace"); a = y.do("step", "300", "--walk", "forward"); y.do("rewind", "--to", "100"); b = y.do("step", "200", "--walk", "forward")
    hold("it goes back, and comes to the same again", a.get("hash") and a["hash"] == b.get("hash"), (a.get("hash"), b.get("hash")))
    y.keeps(".Never"); r = y.do("load", "--replace"); c = y.do("step", "300", "--walk", "forward")
    hold("with nothing kept the world is the same", c.get("hash") == a.get("hash") is not None, (c.get("hash"), a.get("hash")))
    y.do("rewind", "--to", "100", refused=["keeps none", ".Never"]); y.do("tape-save", "t.tape", refused=["keeps none", ".Never"])
    y.edit("game.blood", "< 2.2 {", "< 2.3 {"); s = y.do("swap"); hold("a new image is taken all the same", s.get("how") in ("kept", "swapped", "carried"), s)
    p = y.do("probe", "--ticks", "60"); d = y.do("step", "60"); hold("a look ahead and the way back from it is no going back", d.get("to_tick") == 360 and p, (d, p))
    y.do("look"); y.do("daemon-stop"); time.sleep(0.5); log = (y.at / ".duniya/daemon.log").read_text()
    hold("the daemon ends and says in its log that this session is not kept", "NOT kept, for the game keeps no tape" in log and not list((y.at / ".duniya/sessions").glob("*.tape")), log[-400:])
    y.edit("game.blood", "< 2.3 {", "< 2.2 {")


def played(y):
    print("== in the window of `play`, with no window", flush=True)
    (y.at / "p.pad").write_text(hands(400, [(240, "north"), (300, "north")])); tape = y.at / ".duniya/play/session.tape"
    def play(): r = y.do("play", "--unseen", "p.pad"); return r.get("tape"), (y.at / ".duniya/play/log.txt").read_text()
    y.keeps(""); at, said = play(); hold("all is kept while it is made, and handed out it is the session's", at == str(tape) and tape.is_file() and "hands out its tape: here it is the session's" in said, said[-600:])
    if tape.is_file(): tape.unlink()
    y.keeps(".Never"); at, said = play(); hold("with `.Never` nothing is, and it says so", at == "" and not tape.exists() and "nothing of this play is kept" in said and "nothing is kept: `kit.tape`" in said, said[-600:])


def goes(app, base, *words):
    """The app with a home of its own: what it said, the files that it left, and where they are."""
    home = Path(tempfile.mkdtemp(prefix="home-", dir=base)); most, early = 0, 0
    p = subprocess.Popen([app, *words], env={"HOME": str(home), "PATH": "/usr/bin:/bin"}, cwd="/", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); began = time.time()
    while p.poll() is None:
        r = subprocess.run(["ps", "-o", "rss=", "-p", str(p.pid)], capture_output=True, text=True).stdout.strip()
        if r: most = max(most, int(r))
        time.sleep(0.1)
    files = {f.name: f for f in home.rglob("*") if f.is_file()}
    return p.stdout.read(), files, most, time.time() - began


last = lambda said: next((w[5:] for w in said.split() if w.startswith("last=")), "none")
sizes = lambda files: {n: f.stat().st_size for n, f in sorted(files.items())}


def again(y, tape, name):
    """A tape that was handed out, in the folder where the game is made."""
    shutil.copy2(tape, y.at / name) if isinstance(tape, Path) else (y.at / name).write_bytes(tape)
    of = name.split(".")[0]; y.do("session-new", of); s = y.do("tape-run", name, "--session", of); hold(f"it is played to its hash where the game is made, {s.get('ticks')} ticks", s.get("same_as_saved") is True, s)
    return s


def app(y, base, hour):
    print("== the finished app", flush=True)
    pad = base / "p.pad"; pad.write_text(hands(3000, [(2340, "north"), (2400, "north")])); broken = base / "b.pad"; broken.write_text(hands(3000, [(2000, "l1")]))
    def make(what):
        y.keeps(what); r = y.do("app"); it = Path(r.get("app", "none")) / "Contents/MacOS/yard"; hold(f"an app with {what or 'nothing said'}", it.is_file(), r); return it
    it = make("")
    said, files, _, _ = goes(it, base, f"pad={pad}"); whole = last(said); hold("whoever proves it has all of it", "session.tape" in files and whole != "none", said)
    said, files, _, _ = goes(it, base, f"pad={pad}", "played"); hold("a player's play leaves nothing but what it said last", list(files) == ["run.txt"] and sizes(files)["run.txt"] < 9000, sizes(files))
    hold("and it is the same world", last(said) == whole, said); hold("handed out there is nothing, and it says so", "nothing is kept: `kit.tape`" in said, said)
    if hour: hours(it, base)
    it = make(".Last(0.2)"); once = base / "once.pad"; once.write_text(hands(3000, [(2400, "north")]))
    said, files, _, _ = goes(it, base, f"pad={once}", "played"); hold("asked for once there is no file: first the player is told what is in one", list(files) == ["run.txt"], sizes(files))
    said, files, _, _ = goes(it, base, f"pad={pad}", "played"); hold("the last seconds: one file, handed out", sorted(files) == ["report.tape", "run.txt"], sizes(files)); hold("the same world again", last(said) == whole, said)
    if "report.tape" in files:
        s = again(y, files["report.tape"], "report.tape"); end = s.get("to_tick") or s.get("ticks"); line = next(l for l in said.split("\n") if l.startswith("report.tape ")); n = int(line.split("ticks=")[1].split()[0])
        hold(f"it has the last {n} ticks, of 720 that were asked for", 720 <= n <= 1080, line)
        y.do("look", "--session", "report"); y.do("rewind", "--to", "10", "--session", "report", refused=["begins after tick"])
        r = goes(it, base, f"replay={files['report.tape']}")[0]; hold("and the app plays it", "same_as_saved=true" in r, r)
    said, files, _, _ = goes(it, base, f"pad={broken}", "played"); hold("a game that stops leaves it by itself", sorted(files) == ["report.tape", "run.txt"] and "STOPPED" in said, said)
    if "report.tape" in files:
        y.do("session-new", "b"); shutil.copy2(files["report.tape"], y.at / "broke.tape"); r = subprocess.run(["./duniya", "tape-run", "broke.tape", "--session", "b"], cwd=y.at, env=y.env, capture_output=True, text=True)
        hold("and where the game is made it stops in the same tick", "what nobody has" in r.stdout + r.stderr, r.stdout + r.stderr)
    it = make(".All"); said, files, _, _ = goes(it, base, f"pad={pad}", "played"); hold("all of it, for whoever says so", "session.tape" in files and last(said) == whole, sizes(files))


def hours(it, base):
    ten, sixty = base / "ten.pad", base / "sixty.pad"; ten.write_text(hands(36000)); sixty.write_text(hands(216000, each=6))
    rows = {}
    for how, words in (("all of it", []), ("a player's", ["played"])):
        for name, pad in (("10 min", ten), ("60 min", sixty)):
            said, files, most, took = goes(it, base, f"pad={pad}", *words); rows[how, name] = (most, sum(sizes(files).values()), last(said))
            print(f"   {how}, {name}: {most} kB of memory at most, {rows[how, name][1]} bytes on the disk, {took:.1f} s", flush=True)
    a, b = rows["a player's", "10 min"], rows["a player's", "60 min"]
    # The script itself is in memory; the hour's has as many lines as that of ten minutes, so what is more is the play's.
    hold("the same world after an hour", rows["all of it", "60 min"][2] == b[2] != "none"); hold("an hour leaves no more on the disk than ten minutes", b[1] < a[1] + 100, (a, b))
    hold("and an hour with all of it takes more memory than a player's", rows["all of it", "60 min"][0] > b[0] + 5000, rows)
    hold("which is no more after an hour than after ten minutes", b[0] < a[0] + 1500, (a, b))


def page(y, base, hour):
    print("== a page", flush=True)
    sys.path.insert(0, str(ROOT / "pkg/page/tools"))
    from browser import Browser, Server, Tab, found
    from trying import FIRST_FRAMES, WATCH, kept as left, play_for, press, testing
    if not found(): print("   NOT RUN: there is no browser here that can be used with no window"); return
    y.keeps(".Last(0.2)"); r = y.do("page"); folder = Path(r.get("page", "none"))
    if not hold("the page is made", (folder / "index.html").is_file(), r): return
    memory = "(() => { const of = WebAssembly.instantiate; WebAssembly.instantiate = async (...a) => { const it = await of(...a); window.program = it.exports ?? it.instance.exports; return it } })();\n"
    given = lambda t, name: bytes(t.eval(f"[...(done.given.get({json.dumps(name)})?.bytes ?? [])]"))
    with Browser() as b, Server(folder, testing(folder, "")) as s:
        def begun(): t = Tab(b, s.url + "test.html", WATCH); t.until("window.gaps?.length > 20", FIRST_FRAMES); return t
        t = begun(); t.key("w", True)
        play_for(t, 20)  # Beyond the twelve seconds it keeps.
        press(t, "r"); press(t, "r"); time.sleep(0.5); t.key("w", False)
        for k in ("Escape", "ArrowDown", "ArrowDown", "Enter"): press(t, k)
        t.until("window.done", 20); tape = given(t, "report.tape"); hold("the last seconds are handed to whoever plays, when they say so", len(tape) > 1000 and t.eval("done.given.get('report.tape').now") is True, t.said()[-5:])
        hold("and nothing else is kept", t.eval("done.kept.size") == 0, t.eval("[...done.kept.keys()]"))
        if tape: again(y, tape, "page.tape")
        t.close(); t = begun(); t.key("w", True); time.sleep(3); press(t, "b"); t.until("window.done", 20)
        link = t.eval("(a => a && [a.download, a.textContent])(document.querySelector('#says a'))"); hold("a game that stops offers it beside what it says", link and link[0] == "report.tape" and "typed" in t.eval("document.querySelector('#says').textContent") and len(given(t, "report.tape")) > 100, (link, t.said()[-3:]))
    if not hour: return
    y.keeps(""); r = y.do("page"); folder = Path(r.get("page", "none")); hold("a page that says nothing of it is made", (folder / "index.html").is_file(), r)
    files = {"ten.pad": hands(36000).encode(), "sixty.pad": hands(216000, each=6).encode()}; rows = {}
    for how, words in (("all of it", ""), ("a player's", " played")):
        for name in ("ten", "sixty"):
            with Browser() as b, Server(folder, testing(folder, f"pad=/packs/{name}.pad{words}", files)) as s:
                t = Tab(b, s.url + "test.html", memory); t.until("window.done", 300); rows[how, name] = (t.eval("program.memory.buffer.byteLength") // 1024, last(" ".join(t.said())))
                print(f"   {how}, {name} minutes: the program has {rows[how, name][0]} kB", flush=True)
    hold("the same world after an hour on a page", rows["all of it", "sixty"][1] == rows["a player's", "sixty"][1] != "none", rows)
    hold("an hour with all of it takes more memory there than a player's", rows["all of it", "sixty"][0] > rows["a player's", "sixty"][0] + 5000, rows)
    hold("which is no more after an hour than after ten minutes", rows["a player's", "sixty"][0] < rows["a player's", "ten"][0] + 1000, rows)


def main(a):
    if not PROGRAM.is_file(): print(f"RED: there is no {PROGRAM}: build it, or name one in DUNIYA_BIN"); return 2
    base = Path(tempfile.mkdtemp(prefix="duniya-tape-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    y = Yard(base, dict(os.environ, DUNIYA_QUIET_S="120"))
    try:
        if "--only" not in a: made(y); played(y)
        if "--app" in a and MAC: app(y, base, "--hour" in a)
        if "--page" in a: page(y, base, "--hour" in a)
    finally: subprocess.run(["./duniya", "daemon-stop"], cwd=y.at, env=y.env, capture_output=True)
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    shutil.rmtree(base)
    print("GREEN: what a game keeps of a play is what it says: all while it is made, and in a finished one nothing, the last minutes or all"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
