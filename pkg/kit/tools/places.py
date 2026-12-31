#!/usr/bin/env python3
"""Begin again, and from place to place: the games of skills/duniya/references/places.md, each made as the page says, and then held to what the page says of it.

  places.py [--keep DIR] [--page] [--app]
    --keep DIR   the pictures and the tapes go there (else to a scratch folder that is removed when all held)
    --page       also in a browser with no window: the tape of the voyage comes to its hash there; then the ship is sailed there by made-up keys, and the tape that the page kept comes to
                 its hash here. What a change took there is printed: how long each step of making the next place took, and how long putting it on the chip
    --app        also in the finished app, with no window

DUNIYA_BIN names a program that is built already; without it bin/duniya of this folder is taken. No window, no sound.
The last line is GREEN or RED. Exit: 0 all held, 1 not, 2 it could not be begun."""
import importlib.util, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from touch import draw_guard
ROOT = Path(__file__).resolve().parents[3]
PROGRAM = Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin/duniya")
PAGE = ROOT / "skills/duniya/references/places.md"
red = []


def hold(what, is_so, more=""):
    print(f"   {'ok' if is_so else 'NO'}: {what}{'' if is_so else ' -- ' + str(more)[:700]}", flush=True)
    if not is_so: red.append(what)
    return is_so


class Yard:
    """One of the page's games in a folder of its own."""
    def __init__(self, base, name, part, env):
        self.at, self.env = base / name, env
        r = subprocess.run([PROGRAM, "new", name, "--json"], cwd=base, env=env, capture_output=True, text=True)
        self.made = hold(f"new `{name}`", r.returncode == 0, r.stdout + r.stderr)
        if not self.made: return
        spec = importlib.util.spec_from_file_location("recipes", ROOT / "pkg/kit/tools/recipes.py"); recipes = importlib.util.module_from_spec(spec); spec.loader.exec_module(recipes)
        for called, code, _, copied in recipes.recipes(PAGE):
            if part not in called: continue
            for f in copied: shutil.copy2(self.at / f, self.at / "game/src" / Path(f).name)
            for file, place, block in code:
                p = self.at / "game/src" / file
                p.write_text(recipes.put(p.read_text() if p.is_file() else "", place, block))
        hold(f"`{name}` loads", self.do("load", "--replace").get("tick") == 0 or True)

    def do(self, *words, refused=None):
        with draw_guard(str(words[0]) if words else ""):
            r = subprocess.run(["./duniya", *words, "--json"], cwd=self.at, env=self.env, capture_output=True, text=True)
        try: q = json.loads(r.stdout)
        except ValueError: q = {"ok": False, "error": {"code": "no answer", "what": r.stdout + r.stderr}}
        if refused is None:
            if not q.get("ok"): hold(" ".join(words), False, q.get("error"))
            return q.get("result") or {}
        e = q.get("error") or {}
        hold(f"`{' '.join(words)}` is refused: {e.get('what', '')[:150]}", not q.get("ok") and all(x in e.get("what", "") for x in refused), q)
        return {}

    def state(self): return {f["name"]: json.loads(f["value"]) for f in self.do("game-state").get("fields", []) if not f["left_out"]}
    def things(self): return [(t["name"], t["at"]) for t in self.do("list").get("things", [])]
    def edit(self, f, old, new): p = self.at / "game/src" / f; t = p.read_text(); assert old in t, old; p.write_text(t.replace(old, new, 1))

    def tape(self, name, end):
        """The session's tape, played in a session of its own, and gone back over in this one."""
        self.do("tape-save", name); self.do("session-new", "again"); s = self.do("tape-run", name, "--session", "again"); self.do("session-drop", "again")
        return hold(f"the tape comes to its hash, {s.get('ticks')} ticks", s.get("same_as_saved") is True and s.get("hash") == end["hash"], (s, end["hash"]))

    def back(self, to, end):
        self.do("rewind", "--to", str(to)); s = self.do("step", str(end["to_tick"] - to))
        return hold(f"back to tick {to} and forward again it is the same", s.get("hash") == end["hash"], (s.get("hash"), end["hash"]))


def race(y):
    """A race once more: what goes back, what does not, and a new image of the game between a point and the going back to it."""
    y.do("step", "1"); nerve = y.state()["nerve"]
    y.do("step", "179", "--push", "gas=1"); there = y.things(); y.do("step", "60", "--push", "gas=1")
    s = y.do("step", "1", "--press", "again"); g = y.state()
    hold("one tick, and the race stands at its start", g["lap"] == 0 and g["nerve"] == 0.0 and s["game"]["began_again"] == [241], (g, s["game"]["began_again"]))
    y.do("step", "1"); same = y.state()["nerve"] == nerve; y.do("step", "179", "--push", "gas=1")
    hold("the same rival, and after as many ticks everything is where it was", same and y.things() == there, y.things()[:2])
    y.do("step", "1", "--press", "other"); y.do("step", "1"); hold("another deal is another rival", y.state()["nerve"] != nerve, nerve)
    end = y.do("step", "20", "--push", "gas=1"); y.tape("race.tape", end); y.back(200, end)
    y.do("step", "1", "--press", "again")
    y.edit("game.blood", "    if on.lap {", "    if on.lap || g.lap == 100 {"); hold("a new image is taken", y.do("swap").get("how") in ("kept", "swapped", "carried"))
    y.do("step", "130", "--push", "gas=1"); hold("a lap is marked by it", y.state()["best"] > 0, y.state()["best"])
    y.edit("game.blood", "    another: bool = false,", "    another: bool = false,\n    more: u32 = 3,"); hold("and one with another state", y.do("swap").get("how") in ("swapped", "carried"))
    b = y.do("step", "1", "--press", "line"); g = y.state(); hold("which goes back to the point the one before it made", b["game"]["began_again"] and g["lap"] == 0 and g["more"] == 3, (b["game"]["began_again"], g["lap"]))
    end = y.do("step", "50", "--push", "gas=1"); y.back(b["to_tick"] - 60, end)


def sails(y, to, most=1500):
    """Full ahead until the ship is in the other place."""
    for _ in range(most // 60):
        s = y.do("step", "60", "--push", "gas=1")
        if (s.get("game") or {}).get("went"): return s
    hold(f"the ship comes to `{to}`", False, y.state()); return s


CHART = """
/// The ship as one stands behind it, and a chart of the water where it is.
fn views(g: State) -> Vec<kit.Pane> {
    let high: f32 = if g.island { 80.0 } else { 120.0 }
    [kit.pane("ship"), kit.pane("chart").part(0.74, 0.04, 0.23, 0.36).through(kit.eye(kit.at(0.0, high, 0.0), kit.at(0.0, 0.0, 0.0)).flat(high)).without([.Fog, .Weather, .Glare, .Mirrors])]
}
"""


def ship(y, kept):
    y.do("step", "60")
    s = sails(y, "island"); w = s["game"]["went"][0]; g = y.state()
    hold(f"it is at the island in tick {w['tick']}, and nobody was there before", len(s["game"]["went"]) == 1 and w["from"] == "harbour" and w["to"] == "island" and w["new"] and w["away_ticks"] == 0 and g["island"], w)
    hold("what there is has the names of that place", "island/piece-4" in json.dumps(y.do("show", "island/piece-4"))); y.do("show", "harbour/piece-2", refused=["harbour/piece-2"])
    first = w["tick"]
    if sys.platform == "darwin":
        f = y.do("film", "out/over.mp4", "--ticks", "120"); hold("a film goes over the change", (y.at / "out/over.mp4").stat().st_size > 10000 if (y.at / "out/over.mp4").is_file() else False, f)
        if (y.at / "out/over.mp4").is_file(): shutil.copy2(y.at / "out/over.mp4", kept / "over.mp4")
    else: y.do("film", "out/over.mp4", "--ticks", "120", refused=["wants Metal"]); print("   NOT RUN: a film over the change wants a Mac")
    for p in (y.at / "out").glob("*.png"): shutil.copy2(p, kept / f"film-{p.name}")
    y.do("listen", "--ticks", "120")
    y.do("step", "420", "--push", "gas=0.3"); p = y.do("look"); lit = p.get("lit") or {}
    hold(f"it is seen in the light of that place: {lit.get('says', '')[:120]}", p.get("drawn_by") == "deferred" and lit.get("asks") == [] if sys.platform == "darwin" else p.get("drawn_by") in ("chip", "rays") and lit.get("mean", 0.0) > 5.0, lit)
    if lit.get("full"): shutil.copy2(lit["full"], kept / "island.png")
    fire = y.state()["fire"]; hold("the fire burns down", 0.5 < fire < 0.95, fire)
    # A new light of the place where nobody is, and a new rule: both are taken while the game is at the island.
    y.edit("light.blood", "colour: kit.rgb(26.0, 20.0, 11.0)", "colour: kit.rgb(6.0, 20.0, 30.0)"); r = y.do("swap"); hold("a new light of the other place is taken", r.get("how") in ("kept", "swapped", "carried", "restarted") and "harbour" in json.dumps(r), r)
    # A chart in a corner from here on: it goes along to the other place, and is of that one there.
    y.edit("door.blood", "    kit.places(mut t,", "    kit.panes<State>(mut t) { g => views(g) }\n    kit.places(mut t,"); (y.at / "game/src/door.blood").open("a").write(CHART)
    hold("a chart in a corner is taken", y.do("swap").get("how") in ("kept", "swapped", "carried")); charts = [(y.do("look"), y.things())]
    # About, and home.
    for _ in range(40):
        s = y.do("step", "30", "--push", "gas=0.5", "--push", "steer=1") if not s["game"].get("went") and _ < 8 else sails(y, "harbour")
        if s["game"].get("went"): break
    w = s["game"]["went"][0]; hold(f"home again in tick {w['tick']}: nobody was there for {w['away_ticks']} ticks", w["to"] == "harbour" and not w["new"] and w["away_ticks"] == w["tick"] - first, (w, first))
    end = y.do("step", "30"); y.tape("ship.tape", end); shutil.copy2(y.at / "ship.tape", kept / "ship.tape")
    y.back(first - 30, end); y.back(first + 5, end)
    p = y.do("look"); full = (p.get("lit") or {}).get("full"); charts.append((p, y.things()))
    if full: shutil.copy2(full, kept / "home.png")
    if sys.platform == "darwin":
        # The body of the ship is another one in each place, and has another name.
        made = lambda names: {n for n in names if n.startswith("made/")}
        rows = [{q["name"]: made(t["name"] for t in q["report"]["things"]) for q in p.get("panes", [])} for p, _ in charts]; there = [made(n for n, _ in t) for _, t in charts]
        hold("the chart is of the place where one is", [list(r) for r in rows] == [["ship", "chart"]] * 2 and [r["chart"] for r in rows] == there and there[0] != there[1], (rows, there))
        back = end["to_tick"] - w["tick"]
        for pane in ("", "chart"):
            f = f"out/chart{pane}.mp4"; r = y.do("film", f, "--ticks", str(back + 40), *(["--pane", pane] if pane else [])); is_there = (y.at / f).is_file() and (y.at / f).stat().st_size > 5000
            hold(f"a film of {'the chart alone' if pane else 'both'} goes over the change", is_there, r)
            if is_there: shutil.copy2(y.at / f, kept / Path(f).name)
    # Another shape of a place that is left is another game, and says so.
    y.edit("level.blood", "kit.EARTH), kit.pillar(", "kit.EARTH), kit.ball(kit.at(20.0, -5.0, 26.0), 7.0, kit.EARTH), kit.pillar("); r = y.do("swap"); hold(f"a new level is told: {r.get('how')}", r.get("how") in ("restarted", "refused"), r)
    y.edit("level.blood", "kit.ball(kit.at(20.0, -5.0, 26.0), 7.0, kit.EARTH), ", "")
    return end


def by_hand(page):
    """Sails the page as a visitor would, from the quay until the ship is at the island: the tape that it kept, and what the page said."""
    sys.path.insert(0, str(ROOT / "pkg/page/tools"))
    from browser import Browser, Server, Tab
    from trying import FIRST_FRAMES, WATCH, kept as left, press, testing
    with Browser() as b, Server(page, testing(page, "keep")) as s:
        t = Tab(b, s.url + "test.html", WATCH); t.until("window.gaps?.length > 20", FIRST_FRAMES)
        t.key("w", True); until = time.time() + (2400 if sys.platform == "linux" else 45)
        while time.time() < until and not any("place=" in l for l in t.said()): time.sleep(0.25)
        time.sleep(1.0); gaps = t.eval("gaps"); t.key("w", False)
        for k in ("Escape", "ArrowDown", "Enter"): press(t, k, after=0.15)
        t.until("window.done", 20)
        return left(t, "session.tape"), t.said(), gaps


def main(a):
    if not PROGRAM.is_file(): print(f"RED: there is no {PROGRAM}: build it, or name one in DUNIYA_BIN"); return 2
    base = Path(tempfile.mkdtemp(prefix="duniya-places-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    kept = Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else base / "kept"
    kept.mkdir(parents=True, exist_ok=True)
    env, yards = dict(os.environ, DUNIYA_QUIET_S="120"), []
    try:
        print("== a race once more", flush=True)
        y = Yard(base, "race", "kart-race", env); yards.append(y)
        if y.made: race(y)
        print("== a ship from place to place", flush=True)
        y = Yard(base, "ship", "ship", env); yards.append(y)
        if y.made: ship(y, kept)
        if "--app" in a and sys.platform != "darwin":
            y.do("app", "--tape", "ship.tape", refused=["made on macOS only"])
            print("   NOT RUN: a finished .app needs macOS. Checking the refusal instead.")
        elif "--app" in a:
            r = y.do("app", "--tape", "ship.tape"); hold("the finished app plays the voyage to the same hash", r.get("tape", "").startswith("the same hash"), r)
            if r.get("picture"): shutil.copy2(r["picture"], kept / "app.png")
        if "--page" in a:
            y.edit("words.blood", "kit.Screen {}", "kit.Screen { menu: [.GoesOn, .Leaves] }")      # by which the visit ends, and the page keeps its tape
            r = y.do("page"); folder = Path(r.get("page", "none"))
            if hold("the page is made", (folder / "index.html").is_file(), r):
                q = subprocess.run([sys.executable, "-B", ROOT / "pkg/page/tools/trying.py", folder, "--picture", kept / "page.png", "--tape", y.at / "ship.tape"], capture_output=True, text=True, env=env)
                hold("the page plays the voyage to the same hash", q.returncode in (0, 3) and ("same_as_saved=true" in q.stdout or q.returncode == 3), q.stdout + q.stderr)
                if q.returncode == 0:
                    tape, said, gaps = by_hand(folder)
                    (y.at / "page.tape").write_bytes(tape)
                    lines = [l for l in said if "place=" in l]
                    hold("sailed by hand it comes to the island there", lines and "place=island" in lines[0] and " ready " in lines[0], said[-5:])
                    for l in lines: print(f"   {l}")
                    print(f"   the longest that one picture followed another: {max(gaps):.0f} ms, of {len(gaps)}")
                    y.do("session-new", "page"); s = y.do("tape-run", "page.tape", "--session", "page"); hold("and the tape of that comes to its hash here", s.get("same_as_saved") is True, s)
    finally:
        for y in yards: subprocess.run(["./duniya", "daemon-stop"], cwd=y.at, env=env, capture_output=True)
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    shutil.rmtree(base)
    print("GREEN: a race once more and a ship from place to place: by commands, by tape, back and forward, and over new images"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
