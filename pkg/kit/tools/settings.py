#!/usr/bin/env python3
"""What a player sets for themselves (`kit.settings`, `kit.leaves`): the two games of skills/duniya/references/kept.md, each made as the page says, and held to what the page says of it.

  settings.py [--app] [--page]
    --app    also the finished app, with no window: played twice at one home, killed while it writes, with a file that is none, with a folder that takes nothing
    --page   also a page in a browser with no window: loaded twice, hidden, closed, with a browser that keeps nothing

Without a word: `play --unseen` and the daemon. DUNIYA_BIN names a program that is built already; without it bin/duniya of this folder is taken. No window, no sound.
The last line is GREEN or RED. Exit: 0 all held, 1 not, 2 it could not be begun."""
import importlib.util, json, os, shutil, signal, subprocess, sys, tempfile, time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import places
from places import PROGRAM, ROOT, hold, red

PAGE = ROOT / "skills/duniya/references/kept.md"
MAC = sys.platform == "darwin"


class Yard(places.Yard):
    """One of the page's two games: `part` is a word of its heading. By L and the pad's upper button it is louder by a tenth, and after the loudest silent, by B or the left shoulder a track is over, by R or the right one it begins again."""
    def __init__(self, base, name, part, env):
        self.at, self.env = base / name, env
        subprocess.run([PROGRAM, "new", name, "--json"], cwd=base, env=env, capture_output=True)
        spec = importlib.util.spec_from_file_location("recipes", ROOT / "pkg/kit/tools/recipes.py"); recipes = importlib.util.module_from_spec(spec); spec.loader.exec_module(recipes)
        for called, code, _, _ in recipes.recipes(PAGE):
            if part not in called: continue
            for file, place, block in code:
                p = self.at / "game/src" / file; old = p.read_text(); new = recipes.put(old, place, block)
                hold(f"a block goes into {file}, {place}", old != new); p.write_text(new)
        self.edit("feel.blood", 'kit.button("skip")]', 'kit.button("skip"), kit.button("more"), kit.button("over"), kit.button("anew")]')
        self.edit("feel.blood", 'kit.by("skip", "Enter")', 'kit.by("skip", "Enter"), kit.by("more", "L"), kit.by("over", "B"), kit.by("anew", "R")')
        self.edit("feel.blood", 'kit.by("skip", "pad.east")', 'kit.by("skip", "pad.east"), kit.by("more", "pad.north"), kit.by("over", "pad.lb"), kit.by("anew", "pad.rb")')
        does = '    if kit.hand(HANDS, 0).pressed("more") { g.mine.loud = if g.mine.loud > 0.95 { 0.0 } else { g.mine.loud + 0.1 } }\n' if "sets" in part else '    if kit.hand(HANDS, 0).pressed("over") { let _ = g.records.beats(1, kit.seconds()) }\n'
        self.edit("game.blood", "    moves(mut g)\n", "    moves(mut g)\n" + does + '    if kit.hand(HANDS, 0).pressed("anew") { kit.again("start") }\n')
        self.kept = self.at / ".duniya/saves/settings.json"

    def plays(self, script):
        (self.at / "p.pad").write_text(script); r = self.do("play", "--unseen", "p.pad")
        try: kept = json.loads(self.kept.read_text())
        except (OSError, ValueError): kept = None
        return r.get("tape"), (self.at / ".duniya/play/log.txt").read_text(), kept

    def held_by_tape(self, tape, what):
        """A session of the daemon knows no file: what the tape has is all it can come from."""
        shutil.copy2(tape, self.at / "t.tape"); self.do("session-new", "t"); s = self.do("tape-run", "t.tape", "--session", "t")
        q = self.do("game-state", "--session", "t"); g = {f["name"]: json.loads(f["value"]) for f in q.get("fields", []) if not f["left_out"]}; self.do("session-drop", "t")
        return hold(f"its tape comes to the same with no file beside it: {what(g)}", s.get("same_as_saved") is True, s), g


about = lambda a, b: a is not None and abs(a - b) < 0.001


def made(mine, records):
    print("== while it is made", flush=True)
    loud = lambda s: (s or {}).get("loud")
    tape, said, kept = mine.plays("90\n"); hold("who sets nothing leaves nothing", kept is None, kept)
    tape, said, kept = mine.plays("30\n2 north\n60\n2 r1\n60\n"); hold("one press louder is written, and a play that begins again keeps it", about(loud(kept), 0.9), kept)
    tape, said, kept = mine.plays("30\n2 north\n60\n"); hold("the next play begins with it", about(loud(kept), 1.0), kept)
    _, g = mine.held_by_tape(tape, lambda g: g["mine"]); hold("and has what was set before it", about(g["mine"]["loud"], 1.0), g["mine"])
    mine.do("load", "--replace"); g = mine.state(); hold("a session of the daemon begins as somebody new", about(g["mine"]["loud"], 0.8), g["mine"])
    mine.kept.write_text('{"tongue":"fr","loud":17,"of a later game":[1]}'); tape, said, kept = mine.plays("30\n"); hold("what was typed into the file is not written over by itself", "later" in mine.kept.read_text(), kept)
    _, g = mine.held_by_tape(tape, lambda g: g["mine"]); hold("and the game bears no more than it says", g["mine"] == {"loud": 1.0, "tongue": "fr"}, g["mine"])
    mine.kept.write_text('{"loud":"very","tongue":"fr"}'); tape, said, _ = mine.plays("30\n"); hold("one that is of another kind is said, alone", "1 of the settings" in said, said[-500:]); _, g = mine.held_by_tape(tape, lambda g: g["mine"]); hold("and the other is taken", g["mine"] == {"loud": 0.8, "tongue": "fr"}, g["mine"])
    mine.kept.write_text('{"lou'); tape, said, _ = mine.plays("30\n"); hold("a file that is none is said, and stays until something is set", "cannot be read" in said and mine.kept.read_text() == '{"lou', said[-500:])
    mine.kept.write_text("[" * 200000); tape, said, kept = mine.plays("30\n2 north\n60\n"); hold("one that is too long is not read, and the game writes a good one", "cannot be read" in said and about(loud(kept), 0.9), (said[-300:], kept))
    print("== the other game", flush=True)
    tape, said, kept = records.plays("120\n2 l1\n60\n1 away\n60\n"); hold("a best time, and one time put away", kept and len(kept["best"]) == 2 and 2.0 < kept["best"][1] < 2.1 and kept["left"] == 1, kept)
    was = kept; tape, said, kept = records.plays("240\n2 l1\n60\n2 l1\n30\n1 away\n1\n1 away\n1\n"); hold("a worse one is none; it was put away twice more", kept and kept["best"] == was["best"] and kept["left"] == 3, kept)
    records.held_by_tape(tape, lambda g: g["records"])


def goes(it, home, *words):
    p = subprocess.run([it, *words], env={"HOME": str(home), "PATH": "/usr/bin:/bin"}, cwd="/", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=300); return p.stdout


def app(mine, base):
    print("== the finished app", flush=True)
    r = mine.do("app"); it = Path(r.get("app", "none")) / f"Contents/MacOS/{mine.at.name}"
    if not hold("it is made", it.is_file(), r): return
    home = base / "home"; home.mkdir(); pad = base / "a.pad"; pad.write_text("30\n2 north\n60\n"); last = lambda said: next((w[5:] for w in said.split() if w.startswith("last=")), "none")
    find = lambda: next(iter(home.rglob("settings.json")), None)
    a = goes(it, home, f"pad={pad}"); hold("whoever proves it leaves no settings", find() is None and last(a) != "none", a)
    b = goes(it, home, f"pad={pad}", "played"); f = find(); hold("a player does", f and about(json.loads(f.read_text())["loud"], 0.9), b); hold("in the same world", last(a) == last(b), (a, b))
    if not f: return
    goes(it, home, f"pad={pad}", "played"); hold("and has them in the next play", about(json.loads(f.read_text())["loud"], 1.0), f.read_text())
    c = goes(it, home, f"pad={pad}"); hold("whoever proves it begins as somebody new all the same", last(c) == last(a) and about(json.loads(f.read_text())["loud"], 1.0), c)
    hold("nothing else lies there", sorted(x.name for x in f.parent.iterdir()) == ["run.txt", "session.log", "session.tape", "settings.json"] or sorted(x.name for x in f.parent.iterdir() if not x.name.startswith("session")) == ["run.txt", "settings.json"], list(f.parent.iterdir()))
    # Killed at any moment while it changes them as fast as it can: the file is whole every time, and it is one of its own.
    f.write_text('{"loud":0.0,"tongue":"en"}'); busy = base / "busy.pad"; busy.write_text("".join("31\n2 north\n" if i % 9 else "2 r1\n" for i in range(4000))); whole, others = 0, set()
    for i in range(24):
        f.write_text('{"loud":0.0,"tongue":"en"}')
        p = subprocess.Popen([it, f"pad={busy}", "played"], env={"HOME": str(home), "PATH": "/usr/bin:/bin"}, cwd="/", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(0.12 + 0.017 * i); p.send_signal(signal.SIGKILL); p.wait()
        try: at = json.loads(f.read_text()); whole += set(at) == {"loud", "tongue"}; others.add(round(at["loud"], 1))
        except ValueError: hold("killed while it plays, the file is whole", False, f.read_text())
    hold(f"killed {whole} times, the file is whole every time, and it was a new one: {sorted(others)}", whole == 24 and len(others) > 3)
    f.parent.chmod(0o500)
    try: d = goes(it, home, f"pad={pad}", "played")
    finally: f.parent.chmod(0o700)
    hold("a folder that takes nothing is said, and the game goes on", "NOTE the settings could not be kept" in d and "session ticks=" in d, d); hold("and what was there stays", set(json.loads(f.read_text())) == {"loud", "tongue"}, f.read_text())


def page(mine, records, base):
    print("== a page", flush=True)
    sys.path.insert(0, str(ROOT / "pkg/page/tools"))
    from browser import Browser, Server, Tab, found
    from trying import FIRST_FRAMES, WATCH, play_for, press, testing
    if not found(): print("   NOT RUN: there is no browser here that can be used with no window"); return False
    # Suspend frames while hidden. A request made out of sight still runs when the tab comes back.
    away = WATCH + """
    window.away = false
    Object.defineProperty(document, 'hidden', { get: () => away })
    {
      const next = requestAnimationFrame.bind(window), held = []
      window.requestAnimationFrame = f => next(t => away ? held.push(f) : f(t))
      window.hide = on => {
        away = on
        document.dispatchEvent(new Event('visibilitychange'))
        if (!away) for (const f of held.splice(0)) next(f)
      }
    }
    """
    refuses = WATCH + "Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('no', 'SecurityError') } })\n"
    r = mine.do("page"); folder = Path(r.get("page", "none"))
    if not hold("the page is made", (folder / "index.html").is_file(), r): return
    with Browser() as b, Server(folder, testing(folder, "")) as s:
        def begun(first=WATCH): t = Tab(b, s.url + "test.html", first); t.until("window.gaps?.length > 20", FIRST_FRAMES); return t
        def there(t): return t.eval("Object.fromEntries(Object.entries(localStorage))")
        def loud(t): v = there(t); return json.loads(next(iter(v.values())))["loud"] if len(v) == 1 else None
        t = begun(); time.sleep(1); hold("who sets nothing leaves nothing", there(t) == {}, there(t))
        press(t, "l", after=0); play_for(t, 1.6); hold("one press louder is kept in the browser, by the game's own name", about(loud(t), 0.9) and all(k.endswith("/settings.json") for k in there(t)), there(t))
        t.close(); t = begun(away); press(t, "l", after=0); time.sleep(0.1); t.eval("hide(true)")
        # On software WebGPU the game may still be drawing. No further frame can deliver the event.
        if sys.platform == "linux": t.until("JSON.parse(Object.values(localStorage)[0]).loud > 0.99")
        else: time.sleep(0.05)
        hold("the next visit begins with it, and a page that is hidden has written at once", about(loud(t), 1.0), there(t))
        t.close()
    r = records.do("page"); folder = Path(r.get("page", "none")); hold("the other game's page is made", (folder / "index.html").is_file(), r)
    with Browser() as b, Server(folder, testing(folder, "")) as s:
        left = lambda t: json.loads(t.eval("Object.values(localStorage)[0] ?? 'null'") or "null")
        t = begun(away); t.eval("hide(true)")
        if sys.platform == "linux": t.until("localStorage.length")
        at = left(t); hold("hidden it has one tick that says so, within the browser's own call or right behind it", at and at["left"] == 1, at)
        time.sleep(0.3); t.eval("hide(true)"); hold("and one only, however often the browser says it", left(t)["left"] == 1, left(t))
        t.eval("hide(false)"); time.sleep(0.1); t.eval("new Promise(r => requestAnimationFrame(r))"); time.sleep(0.3); t.eval("hide(true)")
        if sys.platform == "linux": t.until("JSON.parse(Object.values(localStorage)[0]).left >= 2")
        else: time.sleep(0.1)
        hold("seen again and hidden again it is another", left(t)["left"] == 2, left(t)); t.close()
        t = begun(); n = left(t)["left"]
        # Leave while waiting for a frame. Navigation can destroy the tab before a busy GPU returns.
        if sys.platform == "linux": t.eval("new Promise(r => { window.requestAnimationFrame = () => { r(true); return 0 } })")
        t.call("Page.navigate", {"url": s.url + "nowhere"}); time.sleep(0.5); t.close(); t = begun(); hold("one that goes to another address had its tick", left(t)["left"] == n + 1, (n, left(t)))
        n = left(t)["left"]; b.call("Target.closeTarget", {"targetId": t.target}); time.sleep(0.5); t = begun(); print(f"   this browser gave a tab that was closed {left(t)['left'] - n} tick", flush=True); t.close()
        t = begun(refuses); press(t, "b", after=0); play_for(t, 1.5); said = t.said(); hold("a browser that keeps nothing: the game is played, and the journal says so", any("this browser keeps nothing" in l for l in said) and any("could not be kept" in l for l in said) and not any("STOPPED" in l for l in said), said[-6:]); t.close()
    return True


def main(a):
    if not PROGRAM.is_file(): print(f"RED: there is no {PROGRAM}: build it, or name one in DUNIYA_BIN"); return 2
    base = Path(tempfile.mkdtemp(prefix="duniya-settings-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve(); env = dict(os.environ, DUNIYA_QUIET_S="120")
    mine, records = Yard(base, "tuned", "sets-for-themselves", env), Yard(base, "timed", "no-save-at-all", env)
    checked = []
    try:
        if "--only" not in a: made(mine, records); checked.append("play and replay")
        if "--app" in a and MAC: app(mine, base); checked.append("Mac app")
        if "--page" in a and page(mine, records, base): checked.append("page")
    finally:
        for y in (mine, records): subprocess.run(["./duniya", "daemon-stop"], cwd=y.at, env=y.env, capture_output=True)
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    shutil.rmtree(base)
    if not checked: print("NOT RUN: no requested host available"); return 2
    print("GREEN: what a player set is there in the next play (" + ", ".join(checked) + ")"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
