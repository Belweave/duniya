#!/usr/bin/env python3
"""Two at one screen, who do unlike things: one on foot by half a keyboard, one in a cart by a pad; a name that is typed, a lantern that is clicked on, and a key of the player's own.
`two/` beside this is the game, and `two/both.pad` what the hands do. It is played through the window's own loop with no window, and all of it is held by the one tape.

  two.py [--keep DIR] [--page] [--app]
    --keep DIR   the pictures and the tape go there (else to a scratch folder that is removed when all held)
    --page       also in a browser with no window: the tape comes to the hash it was saved with; then the same things are done there live, by
                 made-up keys, letters, pointer and pad, and the tape that the page kept is played here
    --app        also in the finished app, with no window: the same

DUNIYA_BIN names a program that is built already; without it bin/duniya of this folder is taken. No window, no sound.
The last line is GREEN or RED. Exit: 0 all held, 1 not, 2 it could not be begun."""
import json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from touch import draw_guard

ROOT = Path(__file__).resolve().parents[3]
PROGRAM = Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin/duniya")
red = []


def hold(what, is_so, more=""):
    print(f"   {'ok' if is_so else 'NO'}: {what}{'' if is_so else ' -- ' + str(more)[:700]}", flush=True)
    if not is_so: red.append(what)
    return is_so


def by_a_hair(one, other):
    """Two pictures differ in fewer than one dot of ten thousand, and there by at most 3 of 255, but for some fifty dots, as far as `by_edges` of pkg/cut/tools/try.py lets an edge go. Seen:
    30 of 2,304,000 dots, 8 the most."""
    from faults import dots
    (a, w, h), (b, *_) = dots(one), dots(other)
    apart = [abs(x - y) for x, y in zip(a, b) if x != y]
    return len(a) == len(b) and max(apart, default=0) <= 24 and sum(x > 3 for x in apart) <= 150 and len(apart) < w * h * 3 / 10000


def live(page):
    """Plays the page by hand, as a visitor would: what became of it is the tape that it kept."""
    sys.path.insert(0, str(ROOT / "pkg/page/tools")); sys.dont_write_bytecode = True
    from browser import Browser, Server, Tab
    from trying import WATCH, kept as left, testing
    pad = """window.pad = null; navigator.getGamepads = () => [window.pad && { id: 'made up', connected: true, mapping: 'standard', timestamp: 1, axes: pad.axes, buttons: Array.from({ length: 17 }, (_, i) => ({ value: pad.down === i ? 1 : 0, pressed: pad.down === i })) }]
"""
    with Browser() as b, Server(page, testing(page, "keep")) as s:
        t = Tab(b, s.url + "test.html", WATCH + pad); t.until("window.gaps?.length > 20", 60)
        def tap(key, code=None, s=0.12): t.key(key, True, code); time.sleep(s); t.key(key, False, code); time.sleep(0.15)
        def holds(x, y, down=-1, s=0.15): t.eval(f"pad = {{ axes: [{x}, {-y}, 0, 0], down: {down} }}, 0"); time.sleep(s)
        for k in ("M", "i", "a", "Enter"): tap(k)
        x, y = 0.374 * 1280, 0.121 * 800                                        # where lantern-2 is seen before anybody walks
        t.mouse("mouseMoved", x - 60, y); time.sleep(0.1); t.mouse("mouseMoved", x, y); time.sleep(0.15)
        t.mouse("mousePressed", x, y, button="left", clickCount=1); time.sleep(0.1); t.mouse("mouseReleased", x, y, button="left", clickCount=1); time.sleep(0.2)
        locked = t.eval("document.pointerLockElement !== null")
        tap("w"); holds(0, 0, 0); holds(0, 0)                                    # both sit down
        t.key("w", True); t.key("a", True); holds(0, 1, s=0.8)                   # and go, at the same time
        t.key("a", False); t.key("w", False); holds(0, 0, 0); holds(0, 0)        # the horn
        tap("v"); time.sleep(0.4)                                                # a picture for each, and a map
        tap("k"); tap("j"); tap("j"); t.eval("pad = null, 0"); time.sleep(0.4)   # another key, and the pad is pulled out
        for k in ("Escape", "ArrowDown", "Enter"): tap(k)
        t.until("window.done", 20)
        return left(t, "session.tape"), locked, t.eval("done.wrong"), t.said()


def main(a):
    if not PROGRAM.is_file(): print(f"RED: there is no {PROGRAM}: build it, or name one in DUNIYA_BIN"); return 2
    base = Path(tempfile.mkdtemp(prefix="duniya-two-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    kept = Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else base / "kept"
    kept.mkdir(parents=True, exist_ok=True)
    env, at = dict(os.environ, DUNIYA_QUIET_S="120"), base / "two"

    def do(*words, refused=None):
        with draw_guard(str(words[0]) if words else ""):
            r = subprocess.run(["./duniya", *words, "--json"], cwd=at, env=env, capture_output=True, text=True)
        try: q = json.loads(r.stdout)
        except ValueError: q = {"ok": False, "error": {"code": "no answer", "what": r.stdout + r.stderr}}
        do.unsure = json.dumps(q.get("not_checked") or [])
        if refused is None:
            if not q.get("ok"): hold(" ".join(words), False, q.get("error"))
            return q.get("result") or {}
        e = q.get("error") or {}
        hold(f"`{' '.join(words)}` is refused: {e.get('what', '')[:150]}", not q.get("ok") and all(x in e.get("what", "") for x in refused), q)
        return {}

    def unfit(*words):
        r = do("swap"); hold(f"a swap is refused: {str(r.get('why'))[:200]}", r.get("how") == "refused" and all(w in str(r.get("why")) for w in words), r)

    def state(session="main"): return {f["name"]: json.loads(f["value"]) for f in do("game-state", "--session", session)["fields"] if not f["left_out"]}
    def edit(f, old, new): p = at / "game/src" / f; t = p.read_text(); assert old in t, old; p.write_text(t.replace(old, new, 1))

    try:
        r = subprocess.run([PROGRAM, "new", "two", "--json"], cwd=base, env=env, capture_output=True, text=True)
        if not hold("new `two`", r.returncode == 0, r.stdout + r.stderr): return 1
        for f in (ROOT / "pkg/kit/tools/two/game/src").glob("*.blood"): shutil.copy2(f, at / "game/src" / f.name)
        shutil.copy2(ROOT / "pkg/kit/tools/two/both.pad", at / "both.pad")

        # ---- played by hand, through the window's loop, and played again from its tape
        do("play", "--unseen", "both.pad")
        tape = at / ".duniya/play/session.tape"
        do("session-new", "again"); s = do("tape-run", ".duniya/play/session.tape", "--session", "again")
        hold(f"the tape comes to the hash it was saved with, {s.get('ticks')} ticks and {tape.stat().st_size} bytes of it", s.get("same_as_saved") is True, s)
        shutil.copy2(tape, kept / "both.tape")
        def then(tick): do("rewind", "--to", str(tick), "--session", "again"); return state("again")
        g = then(55); hold("the name was typed, and nobody sits yet", g["name"] == "Mia" and g["named"] and g["there"] == [False, False], g)
        where = lambda: do("show", "player", "--session", "again")["position"]
        g = then(100); here = where(); hold("both sit, and the presses by which they sat down did nothing", g["there"] == [True, True] and g["hoots"] == 0 and g["cart"]["x"] == 3.0, g)
        g = then(202); there = where()
        hold("one walks and the other drives, at the same time", there["x"] > here["x"] + 1.0 and there["z"] > here["z"] + 1.0 and g["cart"]["x"] < -1.0, (here, there, g["cart"]))
        low = where()["y"]; g = then(218); hold("a jump and the horn in one tick", g["hoots"] == 1 and where()["y"] > low + 0.2, (g["hoots"], low, where()))
        g = then(420); hold("the click lit the lantern that was under the pointer, and no other", g["lit"] == [False, True, False] and g["under"] == "lantern-2", g)
        p = do("look", "--session", "again"); shutil.copy2(p["lit"]["full"], kept / "two-lit.png")
        g = then(475); hold("the jump has another key", [m["inputs"] for m in g["mine"]] == ["J"], g)
        ys = []
        for t in range(490, 505): then(t); ys.append(where()["y"])
        zs = []
        for t in range(550, 580): then(t); zs.append(where()["y"])
        hold("that key jumps, and the one it had does nothing", max(ys) > low + 0.2 and max(zs) < low + 0.02, (low, max(ys), max(zs)))
        g = then(605); hold("the pad is pulled out: its seat is empty", g["there"] == [True, False], g)
        g = then(700); hold("it is back in its seat, and drives and hoots", g["there"] == [True, True] and g["hoots"] == 2, g)
        p = do("look", "--session", "again", "--pad"); shutil.copy2(p["lit"]["full"], kept / "two-pad.png")

        # ---- several pictures in one: which there are, where each stands, one of them alone; and none of it is in the world
        def panes(tick, *names):
            g = then(tick); p = do("look", "--session", "again"); rows = {q["name"]: q for q in p.get("panes", [])}
            hold(f"{len(names)} pictures in one: {', '.join(names)}", list(rows) == list(names), (g["views"], list(rows)))
            return p, rows
        seen = lambda r, least=1: {t["name"].split("/")[-1] for t in r["things"] if t["dots"] >= least}
        if sys.platform == "darwin":
            p, q = panes(742, "foot", "cart", "map"); shutil.copy2(p["lit"]["full"], kept / "views-two-and-a-map.png")
            # Panes that nobody has seen before are as settled in the first look as in a later one. A busy chip's picture may differ by a hair, in any of the looks: seen beside
            # another gate, 36 of 2,304,000 dots by at most 2 of 255. A picture's file has the beginning of its sum in its name.
            named = lambda r: Path(r["lit"]["full"]).name
            later = [do("look", "--session", "again") for _ in range(3)]
            hold("the first look at new panes is the picture of every later one", named(p) in map(named, later) or by_a_hair(p["lit"]["full"], later[-1]["lit"]["full"]), (named(p), [*map(named, later)]))
            near = lambda part, want: len(part) == 4 and all(abs(x - y) < 0.01 for x, y in zip(part, want))
            hold("each stands where the game says", near(q["foot"]["part"], [0, 0, 0.497, 1]) and near(q["cart"]["part"], [0.503, 0, 0.497, 1]) and near(q["map"]["part"], [0.39, 0.7, 0.22, 0.27]), {k: v["part"] for k, v in q.items()})
            hold("the one on foot is seen in both", all("nobody" not in q[k]["player"] and q[k]["report"]["things"] for k in ("foot", "cart")), {k: q[k]["player"] for k in q})
            one = do("look", "--pane", "cart", "--session", "again"); shutil.copy2(one["lit"]["full"], kept / "views-the-cart-alone.png")
            shape = lambda r: r["width"] / r["height"]
            hold("a look at one of them is of that one, as it stands there", abs(shape(one["report"]) - shape(q["cart"]["report"])) < 0.02 and "cart" in seen(q["cart"]["report"], 50) <= seen(one["report"]), (one["report"]["width"], one["report"]["height"], q["cart"]["report"]["width"], q["cart"]["report"]["height"]))
            p, q = panes(786, "foot", "cart", "pond", "map"); shutil.copy2(p["lit"]["full"], kept / "views-four.png")
        else:
            # Without the deferred frame there is one picture and not several: `look` has to say which one it is and what the others are called, and each is had by its name.
            for tick, names in ((742, ("foot", "cart", "map")), (786, ("foot", "cart", "pond", "map"))):
                then(tick); do("look", "--session", "again"); said = do.unsure
                hold(f"where one picture is drawn of {len(names)}, the look says which", f"this is `{names[0]}` alone" in said and all(f"`{n}`" in said for n in names), said)
                if tick == 742: hold("and each is had by its name", "cart" in seen(do("look", "--pane", "cart", "--session", "again")["report"], 50) and "wheel-1" in seen(do("look", "--pane", "map", "--session", "again")["report"]), said)
        then(742)
        one = do("look", "--pane", "shed", "--session", "again"); shutil.copy2(one["lit"]["full"], kept / "views-what-the-board-shows.png")
        hold("what the board on the wall shows is another place", "top" in seen(one["report"]) and not seen(one["report"]) & {"cart", "player", "lantern-2"}, seen(one["report"]))
        do("look", "--pane", "nobody", "--session", "again", refused=["no pane `nobody`", "`foot`, `cart`, `map`, `shed`"])
        hold("nobody looks into a world that changes it", s["hash"] == do("rewind", "--to", str(s["ticks"]), "--session", "again")["hash"], s)

        # ---- the same by commands, each in the words of the game
        do("load", "--replace")
        do("step", "1"); do("step", "10", "--letters", "Bo\\n"); g = state(); hold("letters by a command", g["name"] == "Bo" and g["named"], g)
        was = do("show", "player")["position"]; do("step", "60", "--seat", "1", "--push", "go=0,1"); g = state(); now = do("show", "player")["position"]
        hold("the second seat alone drives", g["cart"]["x"] < 1.5 and abs(now["x"] - was["x"]) + abs(now["z"] - was["z"]) < 0.02 and g["there"] == [False, True], (g, was, now))
        do("step", "1", "--point", "lantern-3", "--click"); do("step", "30"); hold("a click on a thing by its name", state()["lit"] == [False, False, True], state())
        do("step", "10", "--seat", "1", "--press", "act"); hold("an action by its name", state()["hoots"] == 1, state())
        do("step", "10", "--press", "dance", refused=["no action `dance`", "go, act, other key"])
        do("step", "10", "--seat", "2", "--press", "act", refused=["seat 2", "takes 2 at one screen"])
        do("step", "10", "--letters", "x", refused=["wants no letters now"])

        # ---- hands that change under a tape that was made with others
        end = do("step", "20")
        edit("feel.blood", 'does: [kit.stick("go"), kit.button("act")', 'does: [kit.button("wave"), kit.stick("go"), kit.button("act")'); edit("feel.blood", 'kit.by("act", "Space")', 'kit.by("wave", "Q"), kit.by("act", "Space")')
        do("swap"); do("step", "10", "--seat", "1", "--press", "act"); g = state(); hold("after a swap that puts an action before it, the horn is still the horn", g["hoots"] == 2, g)
        last = do("step", "5"); do("tape-save", "tapes/two.tape"); do("session-new", "third"); s = do("tape-run", "tapes/two.tape", "--session", "third")
        hold("the tape over that swap comes to its hash", s.get("same_as_saved") is True and s["hash"] == last["hash"], s)
        do("rewind", "--to", str(end["to_tick"] - 15)); s = do("step", "15"); hold("and back before the swap and forward again", s["hash"] == end["hash"], (s["hash"], end["hash"]))
        edit("feel.blood", 'kit.by("act", "Space")', 'kit.by("act", "Q")')
        unfit("Q does both `wave` and `act` (the way `left keys`)")
        edit("feel.blood", 'kit.by("act", "Q")', 'kit.by("act", "Space")')
        edit("game.blood", 'one.pressed("other key")', 'one.pressed("another key")'); unfit("another key", "wave, go, act, other key")
        edit("game.blood", 'one.pressed("another key")', 'one.pressed("other key")')
        edit("feel.blood", 'kit.button("wave"), ', ''); edit("feel.blood", 'kit.by("wave", "Q"), ', '')

        if "--page" in a:
            page = do("page"); r = subprocess.run([sys.executable, "-B", ROOT / "pkg/page/tools/trying.py", page.get("page", "none"), "--tape", kept / "both.tape", "--picture", kept / "two-in-a-browser.png"], capture_output=True, text=True, env=env)
            hold("the page plays the tape to the hash it was saved with", r.returncode == 0 and "same_as_saved=true" in r.stdout, r.stdout + r.stderr)
            tape, locked, wrong, said = live(page["page"]); at.joinpath("live.tape").write_bytes(tape); shutil.copy2(at / "live.tape", kept / "live.tape")
            do("session-new", "live"); s = do("tape-run", "live.tape", "--session", "live"); g = state("live")
            hold(f"what was played live in the page comes to the same hash here, {s.get('ticks')} ticks", s.get("same_as_saved") is True and wrong == 0, (s, wrong, said[-5:]))
            hold("the page heard letters", g["name"] == "Mia" and g["named"], g)
            hold("it heard two at once, by keys and by a pad, and the pad go", g["hoots"] == 1 and g["cart"]["x"] < 2.5 and g["there"] == [True, False], g)
            hold("it heard the pointer with its ray, a click, and left the mouse free", g["lit"] == [False, True, False] and not locked, (g, locked))
            hold("it went on to a picture for each", g["views"] == 1, g)
            hold("it took another key", [m["inputs"] for m in g["mine"]] == ["J"], g)
        if "--app" in a:
            app = do("app", "--tape", ".duniya/play/session.tape"); hold("the app plays the tape to the hash it was saved with", app.get("tape", "").startswith("the same hash"), app)
            if app.get("picture"): shutil.copy2(app["picture"], kept / "two-in-the-app.png")
    finally:
        if at.exists(): subprocess.run(["./duniya", "daemon-stop"], cwd=at, env=env, capture_output=True)
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    shutil.rmtree(base)
    print(f"GREEN: two at one screen, a name, a click and a key of one's own, by one tape{f'; kept in {kept}' if '--keep' in a else ''}"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
