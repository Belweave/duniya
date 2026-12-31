#!/usr/bin/env python3
"""Three games whose touch has nothing in common, played by made-up fingers: a kart by two thumbs or by tilting the phone, tiles that go with the finger that took them, a fishing line for one finger alone.
A level that is more felt than seen, played with a made-up pad and read by `duniya feel`. And a new game, given two thumbs as its own TOUCH.md says, and what its own HAND.md has for the hand.
`touch/` beside this holds the games, and in each `hands.pad` what the fingers do. All of it goes through the window's own loop with no window, and each is held by its tape.

  touch.py [--only kart|tiles|reel|cellar|author|hand] [--keep DIR] [--page]
    --keep DIR   the pictures and the tapes go there (else to a scratch folder that is removed when all held)
    --page       instead, the kart and the tiles in a browser with no window that takes itself for a phone: real touches through the browser, how long one takes to the picture beside a mouse, and the tape that
                 the page kept is played here

DUNIYA_BIN names a program that is built already; without it bin/duniya of this folder is taken. DUNIYA_TOUCH_PAGE, with --only, a page of that game that is built already. No window, no sound.
The last line is GREEN or RED. Exit: 0 all held, 1 not, 2 it could not be begun."""
import base64, concurrent.futures, contextlib, fcntl, json, os, re, shlex, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PROGRAM = Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin/duniya")
LYING, UPRIGHT = "2532x1170", "1170x2532"
red = []
_lock = threading.Lock()
_draw_lock = threading.Lock()
DRAW_VERBS = ("look", "film", "take", "pace")


@contextlib.contextmanager
def draw_guard(verb=""):
    if verb and verb not in DRAW_VERBS:
        yield
        return
    path = os.environ.get("DUNIYA_DRAW_LOCK")
    with _draw_lock:
        if not path:
            yield
            return
        with open(path, "a+") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            try: yield
            finally: fcntl.flock(f, fcntl.LOCK_UN)


def hold(what, is_so, more=""):
    with _lock:
        print(f"   {'ok' if is_so else 'NO'}: {what}{'' if is_so else ' -- ' + str(more)[:900]}", flush=True)
        if not is_so: red.append(what)
    return is_so


class Stopped(Exception): pass


def warm_cache(base):
    """Build the starter once into a shared image cache and Blood store under `base` unless already set."""
    if os.environ.get("DUNIYA_IMAGE_CACHE"): return {}
    cache_dir, store_dir = base / "_cache", base / "_store"
    cache_dir.mkdir(exist_ok=True)
    extra = {"DUNIYA_IMAGE_CACHE": str(cache_dir), "DUNIYA_IMAGE_STORE": str(store_dir)}
    env = dict(os.environ, DUNIYA_QUIET_S="120", **extra)
    subprocess.run([PROGRAM, "new", "_warm", "--json"], cwd=base, env=env, capture_output=True)
    subprocess.run(["./duniya", "load", "--json"], cwd=base / "_warm", env=env, capture_output=True)
    subprocess.run(["./duniya", "daemon-stop", "--json"], cwd=base / "_warm", env=env, capture_output=True)
    warm_db = base / "_warm/.duniya/game/scratch/blood-db"
    if warm_db.is_dir(): shutil.move(str(warm_db), str(store_dir))
    shutil.rmtree(base / "_warm", ignore_errors=True)
    return extra


class Game:
    def __init__(self, name, base, kept, folder="touch", extra_env=None):
        self.name, self.at, self.kept, self.env = name, base / name, kept, dict(os.environ, DUNIYA_QUIET_S="120", **(extra_env or {}))
        r = subprocess.run([PROGRAM, "new", name, "--json"], cwd=base, env=self.env, capture_output=True, text=True)
        hold(f"new `{name}`", r.returncode == 0, r.stdout + r.stderr)
        here = ROOT / "pkg/kit/tools" / folder / name
        if not here.is_dir(): return
        for f in (here / "game/src").glob("*.blood"): shutil.copy2(f, self.at / "game/src" / f.name)
        shutil.copy2(here / "hands.pad", self.at / "hands.pad")

    def do(self, *words, refused=None):
        # Hands whose game never comes to their end would keep the whole gate waiting.
        # At most one drawing command at a time on a machine.
        verb = str(words[0]) if words else ""
        try:
            with draw_guard(verb):
                r = subprocess.run(["./duniya", *map(str, words), "--json"], cwd=self.at, env=self.env, capture_output=True, text=True, timeout=240)
        except subprocess.TimeoutExpired: hold(" ".join(map(str, words)), False, "no answer in 240 s"); raise Stopped("it did not come to an end")
        try: q = json.loads(r.stdout)
        except ValueError: q = {"ok": False, "error": {"code": "no answer", "what": r.stdout + r.stderr}}
        self.unsure = json.dumps(q.get("not_checked") or [])
        if refused is None:
            if not q.get("ok"): hold(" ".join(map(str, words)), False, q.get("error"))
            return q.get("result") or {}
        e = q.get("error") or {}
        hold(f"`{' '.join(map(str, words))}` is refused: {e.get('what', '')[:170]}", not q.get("ok") and all(x in e.get("what", "") for x in refused), q)
        return {}

    def state(self, session="main"):
        q = self.do("game-state", "--session", session)
        if "fields" not in q: raise Stopped(f"`{session}` has no game to ask")
        return {f["name"]: json.loads(f["value"]) for f in q["fields"] if not f["left_out"]}
    def then(self, tick, session="again"): self.do("rewind", "--to", tick, "--session", session); return self.state(session)
    def step(self, n, *words, size=LYING): self.do("step", n, "--screen", size, *words); return self.state()
    def edit(self, f, old, new): p = self.at / "game/src" / f; t = p.read_text(); assert old in t, old; p.write_text(t.replace(old, new, 1))
    def tape(self, file, session):
        self.do("session-new", session); return self.do("tape-run", file, "--session", session)
    def look(self, name, *words):
        """A picture with the fingers and the areas drawn, and what the receipt says of them."""
        p = self.do("look", "--fingers", *words); lit = p.get("lit") or {}
        if lit.get("full"): shutil.copy2(lit["full"], self.kept / f"{self.name}-{name}.png")
        return lit

    def played(self):
        """Through the window's loop by the hands of its file, and again from the tape."""
        if not self.do("play", "--unseen", "hands.pad"): raise Stopped("it was not played")
        tape = self.at / ".duniya/play/session.tape"; s = self.tape(".duniya/play/session.tape", "again")
        hold(f"the tape comes to the hash it was saved with, {s.get('ticks')} ticks and {tape.stat().st_size} bytes of it", s.get("same_as_saved") is True, s)
        shutil.copy2(tape, self.kept / f"{self.name}.tape"); return s
    @contextlib.contextmanager
    def page(self):
        """Its page, built, served and opened in a phone that a browser with no window makes up."""
        built = os.environ.get("DUNIYA_TOUCH_PAGE") or self.do("page").get("page", "none"); sys.path.insert(0, str(ROOT / "pkg/page/tools")); sys.dont_write_bytecode = True
        from browser import Browser, Server
        from trying import kept as left, testing
        with Browser(["--force-device-scale-factor=2"]) as b, Server(built, testing(built, "keep")) as s: yield (lambda size=None: Phone(b, s.url + "test.html", size)), left
    def ends(self):
        if self.at.exists(): subprocess.run(["./duniya", "daemon-stop"], cwd=self.at, env=self.env, capture_output=True)


def kart(g):
    s = g.played(); looks = sum(int(l.split()[0]) for l in (g.at / "hands.pad").read_text().splitlines() if l[:1].isdigit())
    hold(f"a tap opened its menu and another one closed it: {looks} looks, and in {looks - s.get('ticks', 0)} of them the world stood", 15 <= looks - s.get("ticks", 0) <= 30, s)
    q = g.then(78); hold("a thumb on GO drives, and straight", q["speed"] > 4 and q["round"] == 90, q)
    q = g.then(128); hold("another thumb that slides on the road steers, while the first is still on GO", q["steer"] > 0.5 and q["round"] > 95 and q["speed"] > 4, q)
    q = g.then(148); hold("lifted, it steers no more", q["steer"] == 0 and q["speed"] > 2, q)
    fast = q["speed"]; q = g.then(190); hold("the right thumb went on to STOP and was not lifted for it", q["speed"] < fast - 2 and q["hoots"] == 0, q)
    q = g.then(235); hold("a tap on the road is the horn, once; a thumb that slid was none", q["hoots"] == 1, q)
    q = g.then(255); hold("a tap on a word makes the phone the wheel", q["tilts"] is True, q)
    was = q; q = g.then(312); hold("the phone 20 degrees to the right steers to the right", q["steer"] > 0.3 and q["round"] > was["round"] + 5, (was, q))

    # ---- the same by commands, each in the words of the game
    g.do("load", "--replace"); g.step(5)
    q = g.step(60, "--touch", "go"); hold("`--touch go`: a finger in the middle of an area, by its name", q["speed"] > 4, q)
    q = g.step(40, "--touch", "go 0.2,0.6>0.26,0.6"); hold("two at once, and one of them slides", q["speed"] > 4 and q["steer"] > 0.5, q)
    lit = g.look("lying", "--screen", LYING)
    areas = " ".join(lit.get("areas", []))
    hold("a look says where the areas are, and how large on the glass", all(f"`{x}`" in areas for x in ("road", "go", "stop", "how", "map", "pause")) and "21 by 28 mm" in areas, lit)
    hold("and has nothing to say against them", lit.get("advice") == [], lit.get("advice"))
    q = g.step(2); q = g.step(4, "--tap", "road"); hold("a tap on an area", g.step(3)["hoots"] == 1, q)
    return g


def kart_refusals(g):
    g.do("step", "5", "--touch", "nowhere", refused=["`nowhere` is no area", "`road`", "`go`"])
    g.do("step", "5", "--touch", "1.2,0.4", refused=["beside the picture"])
    g.do("step", "5", "--touch", "0,0>1,1>0,1", refused=["is no finger"])
    g.do("step", "5", "--touch", " ".join(["0.5,0.5"] * 11), refused=["11 fingers", "ten"])
    g.do("step", "5", "--lean", "20,0", refused=["wants_tilt"])
    q = g.step(6, "--tap", "how"); g.step(2); q = g.step(60, "--touch", "go", "--lean", "20,0"); hold("the phone is the wheel, by `--lean`", q["tilts"] and q["steer"] > 0.3, q)
    end = g.do("step", "20"); g.do("tape-save", "tapes/k.tape"); s = g.tape("tapes/k.tape", "third")
    hold("the tape of all those steps comes to its hash", s.get("same_as_saved") is True and s["hash"] == end["hash"], s)

    # ---- too small, or where the system has its own; and the game's word that it is meant
    g.do("load", "--replace"); g.step(5)
    lit = g.look("upright", "--screen", UPRIGHT); hold("on a phone that is held upright they have room too", len(lit.get("areas", [])) == 6 and lit.get("advice") == [], lit)
    g.edit("words.blood", "(wide - 41.0) / (wide - 20.0)", "0.8"); g.do("swap"); lit = g.look("over-each-other", "--screen", UPRIGHT)
    hold(f"two that were placed for a lying one are said to run into each other: {lit.get('advice')}", len(lit.get("advice", [])) == 1 and all(x in lit["advice"][0] for x in ("`go`", "`stop`", "into each other")), lit.get("advice"))
    g.edit("words.blood", '"stop", 0.8', '"stop", (wide - 41.0) / (wide - 20.0)'); g.do("swap")
    g.edit("words.blood", 'f, 13.0, 9.0, 0x304858, false)))\n    out.marks.push(kit.on_screen("map"', 'f, 7.0, 4.0, 0x304858, false)))\n    out.marks.push(kit.on_screen("map"')
    g.do("swap"); lit = g.look("too-small", "--screen", LYING)
    hold(f"a thing too small for a finger is said, with its size: {lit.get('advice')}", len(lit.get("advice", [])) == 1 and "`how`" in lit["advice"][0] and "about 9" in lit["advice"][0], lit.get("advice"))
    g.edit("words.blood", 'kit.area("how").on_mark("how")', 'kit.area("how").on_mark("how").meant()')
    g.do("swap"); lit = g.look("meant", "--screen", LYING); hold("and not where the game says that it is meant", lit.get("advice") == [], lit.get("advice"))


def tiles(g):
    g.played()
    q = g.then(40); hold("two tiles go with two fingers at the same time", all(q["by"][:2]) and q["at"][0]["z"] > -1 and q["at"][1]["z"] > -1, q)
    q = g.then(68); hold("let go, both lie in their places", q["done"] == 2 and not any(q["by"]), q)
    q = g.then(87); up = q["at"][2]; hold("a third is on its way", q["by"][2] and up["z"] > -3.5, q)
    q = g.then(105); hold("a call took the finger away: the tile is back where it was", not any(q["by"]) and q["at"][2] == {"x": -1.0, "y": 0.35, "z": -4.0}, q)
    q = g.then(130); hold("a tap turns one, and does not move it", q["turned"] == [0, 0, 0, 90] and q["at"][3] == {"x": 1.0, "y": 0.35, "z": -4.0}, q)
    q = g.then(175); hold("two fingers beside the tiles turn the table", abs(q["round"]) > 20 and q["done"] == 2, q)
    q = g.then(205); hold("shaken, all begins anew", q["done"] == 0 and q["round"] == 0 and q["turned"][3] == 0, q)

    g.do("load", "--replace"); g.step(5, size=UPRIGHT)
    q = g.step(30, "--touch", "tile-1>tile-3 tile-2>0.5,0.75", size=UPRIGHT); hold("`--touch tile-1>…`: a finger on a thing, by its name", all(q["by"][:2]), q)
    lit = g.look("upright", "--screen", UPRIGHT); hold("no areas at all: this game has its fingers one by one", lit.get("areas") == [], lit)
    q = g.step(2, size=UPRIGHT); hold("they are lifted when a step has none", not any(q["by"]), q)
    q = g.step(10, "--tap", "tile-4", size=UPRIGHT); hold("a tap on a thing", q["turned"][3] == 90, q)
    q = g.step(30, "--touch", "0.4,0.65>0.2,0.65 0.6,0.65>0.8,0.65", size=UPRIGHT); hold("a pinch draws the table nearer", q["far"] < 9, q)
    g.step(20, "--shake", "3"); q = g.step(5); hold("`--shake`", q["far"] == 12 and q["turned"][3] == 0, q)


def reel(g):
    g.played()
    q = g.then(100); far = q["out"]; hold("thrown", far > 3 and q["to"] == 0, q)
    q = g.then(212); hold("round and round, it reels in", q["reeled"] > 350 and q["out"] < far - 1, q)
    q = g.then(262); hold("set down and left there, the line is held", q["holds"] is True, q)
    at = q; q = g.then(280); hold("let go, it is not", q["holds"] is False, q)
    q = g.then(355); hold("a second finger that sweeps over the glass does nothing", abs(q["reeled"] - at["reeled"]) < 15, (at, q))
    lit = g.look("lying", "--session", "again", "--screen", LYING); hold("one area, and it is all of the glass", len(lit.get("areas", [])) == 1 and "151 by 70 mm" in lit["areas"][0], lit)
    g.do("load", "--replace"); g.step(5, size=UPRIGHT); g.step(12, "--touch", "0.5,0.8>0.5,0.3", size=UPRIGHT); q = g.step(60, size=UPRIGHT); hold("thrown by a command", q["out"] > 3, q)
    g.look("upright", "--screen", UPRIGHT)
    q = g.step(260, size=UPRIGHT); q = g.step(6, "--tap", "water", size=UPRIGHT) if q["under"] else q; q = g.step(3, size=UPRIGHT); hold("a tap while it is under water is a fish", q["fish"] == 1, q)


def felt(g, n, session="main"):
    """What the last ticks were in the hand: the receipt, and for each name (from, to, mean, peak) in seconds."""
    q = g.do("feel", "--ticks", n, "--session", session); names = {}
    for x in q.get("names", []): name, rest = x.rsplit(": ", 1); names[name] = tuple(float(v) for v in re.findall(r"\d+\.\d+", rest))
    if q.get("picture"): shutil.copy2(q["picture"], g.kept / f"{g.name}-feel-{n}.png")
    return q, names, json.loads(Path(q["all"]).read_text())["ticks"] if q.get("all") else []

def cellar(g):
    s = g.played(); n = s.get("ticks") - 4; q, names, ticks = felt(g, n, "again"); end = g.state("again")
    hold(f"each stretch is felt where it is, and what goes on is quiet: {', '.join(names)}", {"planks", "steps on ice", "heart", "lift", "rails", "trembles", "the fish pulls"} <= set(names) and q["findings"] == [], q)
    order = [names[k][0] for k in ("planks", "steps on ice", "lift", "trembles", "the fish pulls")]; hold("in the order of the way", order == sorted(order), names)
    part = lambda name: [t for t in ticks if names[name][0] * 60 <= t["tick"] - ticks[0]["tick"] < names[name][1] * 60]
    k = sum(t["knocks"] for t in part("planks")); hold(f"a plank is a knock: {k} of 28 in 8 metres", 26 <= k <= 31, k)
    ice = [t for t in part("steps on ice") if t["knocks"] and abs(t["left"] - t["right"]) > 0.05]; sides = [t["left"] > t["right"] for t in ice]
    hold("on the ice left and right go by turns", len(ice) >= 5 and any(sides) and not all(sides), sides)
    heart = part("heart"); beats = [t["tick"] for t in heart if t["left"] > 0.1 and t["knocks"]]; hold("the heart is hardest where the thing is, and dull", max(t["left"] for t in heart) > 0.45, names["heart"])
    shot = max(ticks, key=lambda t: t["left"]); hold("the arrow is the hardest and the finest of all, once", end["shot"] == 1 and shot["left"] > 0.8 and shot["left_fine"] > 0.8 and q["left"]["over_a_fifth"] < 0.12, (shot, end["shot"]))
    pull = part("the fish pulls"); hold("the fish pulls to one side and then to the other", any(t["left"] > 3 * t["right"] + 0.1 for t in pull) and any(t["right"] > 3 * t["left"] + 0.1 for t in pull))
    hold("the trigger is a bow, and then a weight", any(t["trigger_right"] == 0.9 for t in ticks) and {t["trigger_left"] for t in ticks} == {0} and any(0.4 < t["trigger_right"] < 0.8 for t in pull))
    hold("nobody at that seat, and it says so", "NO SUCH SEAT" in json.dumps(g.do("feel", "--ticks", 60, "--seat", 5, "--session", "again").get("findings")))
    g.do("feel", "--ticks", 30000, "--session", "again", refused=["ticks were asked for"])
    # With nothing said for hands the same way comes to the same places: nothing of it is in the world.
    was = {k: end[k] for k in ("was", "gone", "lift", "shot")}
    g.edit("game.blood", "fn after(mut _g: State) needs { api.World } {}", "fn after(mut g: State) needs { api.World } { g.say.felt_hums.clear(); g.say.felt_rows.clear(); g.say.felt_pushes.clear() }")
    g.do("load", "--replace"); g.do("session-new", "dumb"); g.do("tape-run", ".duniya/play/session.tape", "--session", "dumb", "--anew"); now = g.state("dumb")
    q, names, _ = felt(g, n, "dumb"); hold("a game that says nothing is felt as nothing, and its player stands where they stood", names == {} and q["left"]["peak"] == 0 and {k: now[k] for k in was} == was, (names, {k: now[k] for k in was}, was))


def hand(g):
    """The five games of HAND.md, each put into a new game by itself as the page says, and felt; and the menu's entry."""
    # The words of a menu are drawn where the lit picture is: here slowly, where there is no Metal.
    g.env["DUNIYA_SLOW_LIGHT"] = "1"
    # A software renderer can finish the first lit picture after the usual 30 s.
    if sys.platform != "darwin": g.env.setdefault("DUNIYA_WAIT_S", "300")
    page = (g.at / "HAND.md").read_text(); code = dict(re.findall(r"^```blood ([\w-]+)\n(.*?)^```", page, re.M | re.S)); fresh = (g.at / "game/src/game.blood").read_text()
    five = {"bow": ("row", ["--hold", "use"], {"trembles", "a row"}), "heart": ("round", ["--walk", "forward"], {"heart"}), "ice": ("ice", ["--walk", "forward"], {"steps on ice", "a row"}), "line": ("line", ["--hold", "softly"], {"reel", "a row", "the fish pulls"}), "lift": ("lift", [], {"lift", "rails", "a row"})}
    if not hold("HAND.md has its five games and the entry", set(code) == set(five) | {f"{k}-state" for k in five if k != "heart"} | {"entry"}, sorted(code)): return
    for name, (_, words, wants) in five.items():
        (g.at / "game/src/game.blood").write_text(fresh)
        if f"{name}-state" in code: g.edit("game.blood", "    say: kit.Say = kit.Say {},\n", "    say: kit.Say = kit.Say {},\n" + code[f"{name}-state"])
        g.edit("game.blood", "    g.say.begin()\n", "    g.say.begin()\n" + code[name]); g.do("load", "--replace")
        g.do("step", 5)
        if name == "lift": g.do("step", 2, "--press", "use")
        g.do("step", 60 if name == "bow" else 400, *words)
        if name == "bow": g.do("step", 40)
        q, names, _ = felt(g, 100 if name == "bow" else 400); hold(f"{name}: {', '.join(f'{k} {v[3]}' for k, v in names.items())}", wants <= set(names) and q["findings"] == [], q)
    (g.at / "game/src/game.blood").write_text(fresh)
    g.edit("words.blood", '("Leave", .Leaves)]\n', '("Leave", .Leaves)]\n' + code["entry"]); g.do("load", "--replace"); g.step(5)
    q = g.do("look", "--menu", 3); words = (q.get("lit") or {}).get("words", []); hold("the menu says how strongly it shakes", "Shaking: 100" in words, words)
    for line in re.search(r"^```sh\n(.*?)^```", page, re.M | re.S).group(1).splitlines(): g.do(*shlex.split(line, comments=True)[1:])


def author(g):
    """A new game made to be played by two thumbs as its own TOUCH.md says, every piece of code of that page put in, and the page's own lines typed."""
    page = (g.at / "TOUCH.md").read_text(); code = dict(re.findall(r"^```blood (\w+)\n(.*?)^```", page, re.M | re.S))
    if not hold("TOUCH.md has its five pieces of code", sorted(code) == ["fingers", "hands", "pause", "screen", "state"], sorted(code)): return
    g.do("load"); g.step(5); hold("before it is changed no finger does anything in it", g.look("before", "--screen", LYING).get("areas") == [])
    g.edit("feel.blood", '        kit.way("pad", [', code["hands"] + '        kit.way("pad", ['); g.edit("words.blood", "    out\n}", code["screen"] + "    out\n}")
    f = g.at / "game/src/words.blood"; t = f.read_text(); f.write_text(t[:t.index("fn pause(")] + code["pause"])
    g.edit("game.blood", "    say: kit.Say = kit.Say {},\n", "    say: kit.Say = kit.Say {},\n" + code["state"]); g.edit("game.blood", "    g.say.begin()\n", "    g.say.begin()\n" + code["fingers"])
    g.do("load", "--replace"); was = None
    for line in re.search(r"^```sh\n(.*?)^```", page, re.M | re.S).group(1).splitlines():
        words = shlex.split(line, comments=True)[1:]; q = g.do(*words); at = (q.get("player") or {}).get("at")
        if "left>0.2,0.3" in words: hold("the left thumb walks", at and was and abs(at["x"] - was["x"]) + abs(at["z"] - was["z"]) > 0.5, (was, at))
        if "jump" in words: hold("a tap on `jump` jumps", at and at["y"] > was["y"] + 0.2, (was, at))
        if at: was = at
    for name, size in (("lying", LYING), ("upright", UPRIGHT)):
        lit = g.look(name, "--screen", size); hold(f"held {name}: all four areas, and nothing to say against them", len(lit.get("areas", [])) == 4 and lit.get("advice") == [], (lit.get("areas"), lit.get("advice")))
    g.do("load", "--replace"); g.step(5); g.step(4, "--tap", "gate"); q = g.step(1); hold(f"a tap says what it is on: {q['say']['line']}", q["say"]["line"] == "That is the gate.", q["say"])
    (g.at / "hands.pad").write_text("20\n40 finger=0.2,0.7>0.2,0.5\n10\n4 finger=0.5,0.07\n20\n4 finger=0.5,0.35\n30\n"); g.do("play", "--unseen", "hands.pad"); s = g.tape(".duniya/play/session.tape", "again")
    hold(f"in the window's loop it stops and goes on by its menu, and the tape comes to its hash: {s.get('ticks')} ticks", s.get("same_as_saved") is True and 90 <= s.get("ticks", 0) <= 125, s)


# ---- in a browser, with the size of a phone and its touches ---------------------------------------------------------------------------------

# Before anything of the page's own: what it asks of the chip in a frame; whether the page moved under a finger; and how long it is from an event to the picture that has it, by a few dots of the canvas.
FEELS = """
window.asked = []; window.each = [0, 0]
// As Safari has it: no answer without a touch, and yes with one.
window.asks = 0; DeviceMotionEvent.requestPermission = () => { asks++; return navigator.userActivation.isActive && asks > 1 ? Promise.resolve('granted') : Promise.reject(new Error('a touch is wanted')) }
if (window.GPUQueue) for (const [name, i] of [['submit', 0], ['writeBuffer', 1], ['writeTexture', 1]]) { const f = GPUQueue.prototype[name]; GPUQueue.prototype[name] = function (...a) { each[i]++; return f.apply(this, a) } }
(() => { const go = () => { asked.push(each); window.each = [0, 0]; requestAnimationFrame(go) }; addEventListener('load', () => requestAnimationFrame(go)) })()
window.waited = (kind, x, y) => new Promise(done => {
  const canvas = document.querySelector('canvas'), c = Object.assign(new OffscreenCanvas(24, 24)).getContext('2d', { willReadFrequently: true }), k = canvas.width / canvas.clientWidth
  const dots = () => { c.clearRect(0, 0, 24, 24); c.drawImage(canvas, x * k - 60, y * k - 60, 120, 120, 0, 0, 24, 24); return c.getImageData(0, 0, 24, 24).data }
  let before, at = 0, came = 0
  const other = (a, b) => { let n = 0; for (let i = 0; i < a.length; i++) if (Math.abs(a[i] - b[i]) > 12) n++; return n }
  addEventListener(kind, e => { at = e.timeStamp; came = performance.now() }, { capture: true, once: true })
  const look = () => {
    const now = dots(), t = performance.now()
    // Between two pictures the canvas may have nothing to give.
    if (now[3]) { if (!at) before = now; else if (before && other(now, before) > 60) return done([t - at, t - came]) }
    if (at && t - at > 1000) return done([-1, -1])
    requestAnimationFrame(look)
  }
  window.ready = true; look()
})
"""


class Phone:
    """A page in a browser that takes itself for an Android phone, and its glass."""
    SIZE = (844, 390)
    def __init__(self, browser, url, size=None):
        sys.path.insert(0, str(ROOT / "pkg/page/tools")); sys.dont_write_bytecode = True
        from browser import Tab
        from trying import WATCH
        wide = size or self.SIZE
        class Glass(Tab):
            def resize(t, _):
                w, h = t.wide
                t.call("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 0, "mobile": True, "screenOrientation": {"type": "portraitPrimary", "angle": 0} if h > w else {"type": "landscapePrimary", "angle": 90}})
                t.call("Emulation.setTouchEmulationEnabled", {"enabled": True, "maxTouchPoints": 5})
                t.call("Emulation.setUserAgentOverride", {"userAgent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Mobile Safari/537.36", "platform": "Linux armv81"})
        self.t, self.down, self.wide = Tab.__new__(Glass), {}, wide
        self.t.wide = wide
        self.t.__init__(browser, url, WATCH + FEELS); 
        end = time.monotonic() + 60
        while not any("first_picture_ms" in x for x in self.t.said()):
            if time.monotonic() > end: raise RuntimeError(f"no first picture: {self.t.said()[-5:]}")
            time.sleep(0.1)
        time.sleep(0.4)
    def send(self, kind, of=None): self.t.call("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [{"x": x, "y": y, "id": i, "force": 1} for i, (x, y) in (self.down.items() if of is None else of)]})
    def comes(self, i, x, y): self.down[i] = (x, y); self.send("touchStart")
    def goes(self, i, x, y, s=0.3):
        """Slides there in so many seconds."""
        (a, b), n = self.down[i], max(2, int(s * 60))
        for k in range(1, n + 1): self.down[i] = (a + (x - a) * k / n, b + (y - b) * k / n); self.send("touchMove"); time.sleep(s / n)
    # The one that goes is named: a move that leaves it out lifts nothing.
    def lifts(self, i): self.send("touchEnd", [(i, self.down.pop(i))])
    def tap(self, x, y, s=0.06): self.comes(9, x, y); time.sleep(s); self.lifts(9); time.sleep(0.15)
    def picture(self, to): to.write_bytes(base64.b64decode(self.t.call("Page.captureScreenshot", {"format": "png"})["data"]))
    def turns(self): self.wide = self.wide[::-1]; self.t.wide = self.wide; self.t.resize(None)


def kart_page(g):
    with g.page() as (new, left):
        p = new(); t = p.t; go, road = (774, 290), (200, 260)
        p.picture(g.kept / "kart-page.png")
        red_is = t.eval("""new Promise(done => { const c = Object.assign(new OffscreenCanvas(8, 8)).getContext('2d'), canvas = document.querySelector('canvas'), k = canvas.width / canvas.clientWidth
            const look = () => { c.clearRect(0, 0, 8, 8); c.drawImage(canvas, 610 * k, 280 * k, 16, 16, 0, 0, 8, 8); const d = c.getImageData(4, 4, 1, 1).data; d[3] ? done(d[0] - d[1]) : requestAnimationFrame(look) }; look() })""")
        hold("the controls stand there before anything was touched, for it is a phone: STOP is red", red_is > 40, red_is)
        hold("and no sound is made yet", t.eval("loud.every(l => l.state === 'suspended')"), t.eval("loud.map(l => l.state)"))
        p.comes(1, *go); time.sleep(0.7); p.comes(2, *road); p.goes(2, road[0] + 60, road[1]); time.sleep(0.4); p.picture(g.kept / "kart-page-two-thumbs.png")
        # A browser takes a touch for a wish only when it is lifted.
        p.lifts(2); p.lifts(1); time.sleep(0.6)
        hold("the first touch began the sound, when it was lifted", t.eval("loud.length > 0 && loud.every(l => l.state === 'running')"), t.eval("loud.map(l => l.state)"))
        # What a phone's browser would like to do with fingers: zoom with two, scroll with one, select with one that rests, zoom with two taps.
        p.comes(1, 300, 200); p.comes(2, 420, 200); p.goes(1, 200, 120); p.goes(2, 600, 320); p.lifts(2); p.lifts(1)
        p.comes(1, 420, 300); p.goes(1, 420, 30, 0.2); p.lifts(1); p.comes(1, 420, 185); time.sleep(0.9); p.lifts(1)
        at = t.eval("[scrollX, scrollY, visualViewport.scale, visualViewport.offsetTop, getSelection().toString(), document.documentElement.scrollHeight - innerHeight]")
        hold("nothing of it zooms, scrolls or selects the page", at == [0, 0, 1, 0, "", 0], at)
        p.tap(300, 150); p.tap(300, 150)                                         # the horn, twice, as fast as a zoom would want it
        p.turns(); time.sleep(0.6); p.picture(g.kept / "kart-page-upright.png"); size = t.eval("(c => [c.clientWidth, c.clientHeight, innerWidth, innerHeight])(document.querySelector('canvas'))")
        hold("turned while it is played, the picture is all of the glass again", size[:2] == size[2:] == [390, 844], size); p.turns(); time.sleep(0.6)
        # The phone is the wheel: lying with its left side up it says its own axes, and the page has to turn them to the picture's. The browser's events, made up.
        t.eval("""window.held = [0, 6.9, 6.9]; setInterval(() => { const [x, y, z] = held
            dispatchEvent(new DeviceMotionEvent('devicemotion', { accelerationIncludingGravity: { x: y, y: -x, z }, acceleration: { x: 0, y: 0, z: 0 }, rotationRate: { alpha: 0, beta: 0, gamma: 0 }, interval: 16 })) }, 16), 0""")
        hold("a game that does not want to know how the phone is held has the player asked nothing", t.eval("asks") == 0, t.eval("asks"))
        p.tap(787, 45); time.sleep(0.3); p.picture(g.kept / "kart-page-asks.png"); p.tap(300, 330); time.sleep(0.3); hold("one that wants to asks at the next touch", t.eval("asks") == 2, t.eval("asks"))
        p.comes(1, *go); time.sleep(0.5); t.eval("held = [-3.4, 6.5, 6.5], 0"); time.sleep(0.8); p.picture(g.kept / "kart-page-tilted.png"); p.lifts(1); t.eval("held = [0, 6.9, 6.9], 0"); time.sleep(0.2)
        p.tap(787, 45); time.sleep(0.2)
        # A call comes while a thumb is on GO: the finger is taken away, and stays away until it comes anew. It is not lifted here: whoever had it still would drive until the menu is there.
        p.comes(1, *go); time.sleep(0.6); t.eval("window.dispatchEvent(new Event('blur')), 0"); time.sleep(2.0)
        p.tap(422, 25); time.sleep(0.3); p.picture(g.kept / "kart-page-paused.png"); p.tap(422, 253)       # the menu, and its line that ends the game
        for _ in range(60):
            if t.eval("!!window.done"): break
            time.sleep(0.1)
        if not hold("the menu is there for another finger while one is still down, and ends the game", t.eval("!!window.done")): p.lifts(1); p.tap(422, 25); time.sleep(0.3); p.tap(422, 253)
        t.until("window.done", 10); tape, wrong, said = left(t, "session.tape"), t.eval("done.wrong"), t.said()
    (g.at / "live.tape").write_bytes(tape); shutil.copy2(g.at / "live.tape", g.kept / "kart-live.tape")
    # A page that was built before has its image from another folder: the same sources make the same image here, and then it is known.
    g.do("load", "--replace")
    s = g.tape("live.tape", "live"); q = g.state("live"); n = s.get("ticks") or 0
    hold(f"what the fingers did in the page comes to the same hash here, {n} ticks", s.get("same_as_saved") is True and wrong == 0, (s, wrong, said[-5:]))
    hold("the horn, once for each of two taps", q["hoots"] == 2, q)
    hold("a finger that a call took away is on nothing any more", abs(q["speed"]) < 0.5, q)
    way = [g.then(k, "live") for k in range(1, n, 12)]
    # While one thumb steers the kart loses no speed: the other is still on GO. How far it is turned by then is no question here: on a busy machine the thumb comes slowly, and the kart is at the wall first.
    hold("two thumbs at once drove and steered", any(min(a["steer"], b["steer"]) > 0.3 and b["speed"] >= a["speed"] > 3 and not a["tilts"] and not b["tilts"] for a, b in zip(way, way[1:])), [(w["steer"], w["speed"]) for w in way][:20])
    tilted = [w for w in way if w["tilts"]]
    hold("the phone held 27 degrees to the right steers to the right", any(w["steer"] > 0.3 for w in tilted) and tilted[0]["steer"] == 0 and all(w["steer"] >= 0 for w in tilted), [(w["steer"], w["speed"]) for w in tilted])


def tiles_page(g):
    g.do("load", "--replace"); g.step(3, size="780x1688"); r = g.do("look", "--screen", "780x1688")
    with g.page() as (new, _):
        p = new((390, 844)); t = p.t; x, y = 0.62 * 390, 0.655 * 844                    # by the corner of the first tile: held, it jumps with its middle under the finger; let go at once, it goes back
        p.picture(g.kept / "tiles-page.png"); p.tap(20, 20)
        def once(finger):
            t.eval(f"window.last = undefined, waited('pointerdown', {x}, {y}).then(ms => {{ window.last = ms }}), 0"); time.sleep(0.12)
            if finger: p.comes(1, x, y)
            else: t.mouse("mousePressed", x, y, button="left", clickCount=1)
            time.sleep(0.16)
            if finger: p.lifts(1)
            else: t.mouse("mouseReleased", x, y, button="left", clickCount=1)
            ms = t.until("window.last", 3); time.sleep(0.2); return ms
        rows = {True: [], False: []}
        for i in range(60): rows[i % 2 == 0].append(once(i % 2 == 0))
        seen = {k: sorted(r[1] for r in v if r[0] >= 0) for k, v in rows.items()}; half = {k: v[len(v) // 2] if v else -1 for k, v in seen.items()}
        all = {k: sorted(r[0] for r in v if r[0] >= 0) for k, v in rows.items()}
        hold(f"from a finger to the picture that has it is no longer than from a mouse: {half[True]:.1f} and {half[False]:.1f} ms, the middle of {len(seen[True])} and {len(seen[False])} "
             f"(with the browser's own way of making up a touch: {all[True][len(all[True]) // 2]:.1f} and {all[False][len(all[False]) // 2]:.1f})", min(len(v) for v in seen.values()) >= 12 and 0 < half[True] <= half[False] + 4, seen)
        # Held still on the bare table, it asks the chip for nothing more than no finger does.
        def asks(): t.eval("asked.length = 0"); time.sleep(1.5); return t.eval("asked.map(a => a.join(' '))")
        none = asks(); p.comes(1, 40, 600); time.sleep(0.5); still = asks(); p.lifts(1)
        hold(f"a finger that is held still has nothing drawn that was not drawn before: {len(still)} frames, each {still[-1]} submits and writes", set(still) <= set(none) and len(still) > 40, (set(none), set(still)))
        # Two tiles at once by two real fingers, and a pinch.
        p.comes(1, 0.71 * 390, 0.695 * 844); p.comes(2, 0.29 * 390, 0.695 * 844); p.goes(1, 0.675 * 390, 0.325 * 844); p.goes(2, 0.33 * 390, 0.325 * 844); p.lifts(1); p.lifts(2); time.sleep(0.3); p.picture(g.kept / "tiles-page-two-lie-right.png")
        p.comes(1, 0.1 * 390, 0.55 * 844); p.comes(2, 0.9 * 390, 0.55 * 844); p.goes(1, 0.3 * 390, 0.55 * 844); p.goes(2, 0.7 * 390, 0.55 * 844); time.sleep(0.2); p.picture(g.kept / "tiles-page-pinched.png"); p.lifts(1); p.lifts(2)
        wrong = [x for x in t.said() if "STOPPED" in x or "NOT TAKEN" in x]; hold("and the page says nothing against it", not wrong, wrong)


LIVE = {"kart": kart_page, "tiles": tiles_page}


def main(a):
    if not PROGRAM.is_file(): print(f"RED: there is no {PROGRAM}: build it, or name one in DUNIYA_BIN"); return 2
    base = Path(tempfile.mkdtemp(prefix="duniya-touch-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    kept = Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else base / "kept"
    kept.mkdir(parents=True, exist_ok=True)
    extra_env = {} if "--page" in a else warm_cache(base)
    # Schedule the longest games (hand, author) first so they do not trail after shorter ones.
    jobs = [(name, plays) for name, plays in (("hand", hand), ("author", author), ("kart", lambda g: kart_refusals(kart(g))), ("tiles", tiles), ("reel", reel), ("cellar", cellar))
            if "--only" not in a or a[a.index("--only") + 1] == name]
    def run_one(item):
        name, plays = item
        with _lock: print(name, flush=True)
        g = Game(name, base, kept, extra_env=extra_env)
        try:
            if "--page" in a:
                if name in LIVE: LIVE[name](g)
            else: plays(g)
        except Stopped as e: hold(f"{name} was played to its end", False, e)
        finally: g.ends()
    workers = 1 if "--page" in a else max(1, min(len(jobs), int(os.environ.get("DUNIYA_WORKERS", "4"))))
    if workers <= 1:
        for item in jobs: run_one(item)
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            for _ in pool.map(run_one, jobs): pass
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    shutil.rmtree(base)
    print(f"GREEN: a kart by two thumbs, tiles by as many fingers as there are, a line by one, a cellar by a pad and in the hand, each by its tape{f'; kept in {kept}' if '--keep' in a else ''}"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
