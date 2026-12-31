#!/usr/bin/env python3
"""Somebody else in a new game, played: the worked example in pkg/kit/tools/yard, and every piece of code of a new folder's MORE.md and FEEL.md. No window, no sound.

  life.py [--keep DIR] [--only yard|pages|pad|feel]
    --keep DIR   the games, answers and pictures stay there (else in a scratch folder that is removed when all held)
    --only       one of the four parts

The program is DUNIYA_BIN, or bin/duniya of this checkout. The four parts need nothing of each other and run side by side. The last line is GREEN or RED.
Exit: 0 all held, 1 not, 2 it could not be begun."""
import concurrent.futures, json, math, os, random, re, shlex, shutil, struct, subprocess, sys, tempfile, threading, wave
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from touch import draw_guard

ROOT = Path(__file__).resolve().parents[3]
BIN = Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin/duniya").resolve()
ENV = dict(os.environ, PATH=f"{Path.home()}/.blood/bin{os.pathsep}{os.environ.get('PATH', '')}", DUNIYA_QUIET_S="120")
YARD = ROOT / "pkg/kit/tools/yard"
red, says = [], threading.Lock()


class Half:
    """One new game and what is held of it. What it says is printed whole at its end, for two run at once."""
    def __init__(self, base, name):
        self.at, self.lines, self.count = base / name, [], 0
        r = subprocess.run([BIN, "new", name], cwd=base, env=ENV, capture_output=True, text=True)
        if r.returncode: print(r.stdout + r.stderr); raise SystemExit(2)
        (self.at / "answers").mkdir()

    def hold(self, what, is_so, more=""):
        self.lines.append(f"   {'ok' if is_so else 'NO'}: {what}{'' if is_so else ' -- ' + str(more)[:400]}")
        if not is_so: red.append(what)
        return is_so

    def do(self, line, want="ok"):
        self.count += 1
        words = shlex.split(line)
        with draw_guard(words[0] if words else ""):
            r = subprocess.run(["./duniya", *words, "--json"], cwd=self.at, env=ENV, capture_output=True, text=True)
        (self.at / f"answers/{self.count:03d}-{re.sub(r'[^a-z0-9]+', '-', line.lower())[:40]}.json").write_text(r.stdout + r.stderr)
        try: a = json.loads(r.stdout)
        except ValueError: a = {"ok": False, "error": {"code": "no_receipt", "what": r.stdout + r.stderr}}
        if not (a.get("ok") if want == "ok" else (a.get("error") or {}).get("code") == want): self.hold(line, False, a.get("error", a))
        self.unsure = a.get("not_checked") or []
        return a.get("result") or a.get("error") or {}

    def edit(self, file, change):
        p = self.at / "game/src" / file
        old = p.read_text(); new = change(old)
        if self.hold(f"{file} is changed", new != old): p.write_text(new)

    def taken(self, how):
        s = self.do("swap")
        return self.hold(f"the swap is taken: {how}", s.get("how") == how, s.get("why") or s.get("line") or s)

    def end(self): subprocess.run(["./duniya", "daemon-stop"], cwd=self.at, env=ENV, capture_output=True)


def who(step, name): return next((p for p in step.get("people", []) if p["name"].endswith("/" + name)), {"at": {"x": 0, "y": 0, "z": 0}, "does": "", "alert": 0})
def far(a, x, z): return math.hypot(a["x"] - x, a["z"] - z)


def sounds(folder):
    """Three sounds by rule: rain, water that laps, a whistle."""
    folder.mkdir(exist_ok=True)
    rate, r = 22050, random.Random(1)
    def put(name, seconds, f):
        with wave.open(str(folder / f"{name}.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
            w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, f(i / rate))) * 30000)) for i in range(int(seconds * rate))))
    held = [0.0, 0.0]
    def soft(k, by): held[k] += (r.uniform(-1, 1) - held[k]) * by; return held[k]
    put("rain", 3, lambda t: 0.35 * soft(0, 0.35))
    put("lap", 4, lambda t: 1.6 * soft(1, 0.06) * (0.55 + 0.45 * math.sin(math.pi * t)))
    put("whistle", 0.7, lambda t: 0.5 * math.sin(2 * math.pi * 1900 * t + 12 * math.sin(2 * math.pi * 28 * t)) * max(0, min(1, t * 30, (0.7 - t) * 12)))
    (folder / "CREDITS.txt").write_text("Made by rule in pkg/kit/tools/life.py: nobody recorded them.\n")


def of_the_yard(g):
    """The worked example's own files in place of the new game's."""
    for f in (g.at / "game/src").glob("*.blood"): f.unlink()
    for f in (YARD / "game/src").glob("*.blood"): shutil.copy2(f, g.at / "game/src" / f.name)


def yard(g):
    of_the_yard(g)
    # A sound that is not there is refused by its name, and nothing is begun.
    g.do("load", want="game_refused")
    sounds(g.at / "sounds")
    g.do("load")
    # ---- the scene, watched and skipped
    s = g.do("step 90"); g.hold("a line is told on the way", s["player"]["line"] == "One man, and one lantern.", s["player"])
    s = g.do("step 450"); watched = s["hash"]
    g.hold("the scene walked the player to the spot", far(s["player"]["at"], -0.6, -8.6) < 0.2, s["player"]["at"])
    g.do("session-new skipped"); g.do("load --session skipped"); g.do("step 60 --session skipped"); g.do("step 2 --press skip --session skipped")
    g.hold("skipped, the world is that of who watched", g.do("step 478 --session skipped")["hash"] == watched); g.do("session-drop skipped")
    # ---- past him unseen, behind the plaster wall
    play_past(g)
    # ---- seen, chased, lost behind the wall, given up
    seen_and_lost(g)
    caught(g)
    lured(g)
    water(g)
    taped(g)


def play_past(g):
    """From the start through the opening in the wall, behind the plaster, while he looks the other way."""
    seen, s = [], {}
    # He is let go by first: he comes along the wall and turns up the yard.
    for _ in range(40):
        s = g.do("step 30"); p = who(s, "guard")
        if p["at"]["x"] > 4.5 and p["at"]["z"] > -2.5: break
    g.hold("he walks his round", "walks" in who(s, "guard")["does"], s.get("people"))
    for to, n in (("0,-6.5", 150), ("-2.4,-1.2", 330)):
        for _ in range(n // 30): s = g.do(f"step 30 --to {to} --hold softly"); seen.append(who(s, "guard")["alert"])
    g.hold("they came behind the plaster wall unseen", far(s["player"]["at"], -2.4, -1.2) < 0.5 and max(seen) < 1.0 and not s["player"]["told"], (s["player"], max(seen)))
    return s


def seen_and_lost(g):
    """In the opening with the torch on, while he is at the far side of the yard; then away, behind the wall of the court, until he gives up."""
    did, whistled, s = [], False, {}
    for _ in range(140):
        if who(g.do("step 15"), "guard")["at"]["z"] > 4.5: break
    g.do("step 240 --to 0,-5.0")
    for k in range(160):
        s = g.do("step 15 --press torch" if k == 0 else "step 15"); did.append(who(s, "guard")["does"])
        whistled = whistled or any("whistle" in x for x in s["player"]["sounds"])
        if "chases" in did[-1]: break
    g.hold("he notices the torch from afar, whistles, and goes after them", "chases" in did[-1] and whistled, did[-4:])
    g.do("step 1 --press torch")
    # He hears a runner through the wall as well, and goes to where he heard them last: so far away while they run, and softly where they hide.
    way = [(0.8, -7.0), (4.8, -8.9), (8.2, -9.2), (8.2, -11.2), (6.8, -11.3)]
    for k in range(160):
        at = s["player"]["at"]
        while len(way) > 1 and far(at, *way[0]) < 0.6: way.pop(0)
        s = g.do(f"step 10 {'--hold run' if len(way) > 1 else '--hold softly'} --to {way[0][0]},{way[0][1]}"); did.append(who(s, "guard")["does"])
        if len(did) > 12 and (did[-1].startswith("stands") or did[-1].startswith("walks")): break
    kinds = {w for d in did for w in ("chases", "searches", "looks round") if w in d}
    g.hold("he loses them, searches where he last knew them to be, looks round, and goes back to his round", kinds == {"chases", "searches", "looks round"} and did[-1].startswith("walks") and not s["player"]["line"], (sorted(kinds), did[-3:]))


def caught(g):
    for to in ("8.2,-11.2", "8.2,-9.0", "0.0,-7.4"): g.do(f"step 200 --to {to}")
    s = g.do("step 1")
    for k in range(80):
        s = g.do("step 30 --to 1.5,-3.5")
        if s["player"]["line"].startswith("The guard"): break
    g.hold("he caught them, and both are back where they began", "Out with you" in s["player"]["line"] and far(s["player"]["at"], -0.6, -9.6) < 1.5, s["player"])


def lured(g):
    """The bottle is thrown against the wall of the court while he passes behind it: he leaves his round and comes to look."""
    for to in ("5.0,-10.8", "5.0,-8.8"): s = g.do(f"step 420 --to {to} --hold softly")
    g.hold("the prompt says what can be done", s["player"]["prompt"].endswith("Throw the bottle"), s["player"])
    for _ in range(140):
        s = g.do("step 15"); p = who(s, "guard")
        if abs(p["at"]["x"] - 4.5) < 1.5 and p["at"]["z"] < -3.0: break
    s = g.do("step 60 --press use"); did = [who(s, "guard")["does"]]
    for _ in range(20):
        s = g.do("step 15"); did.append(who(s, "guard")["does"])
        if "chases" in did[-1]: break
    g.hold("what fell drew him from his round", any("goes to see what it heard" in d for d in did), did[:8])


def blind(g, on):
    """The guard sees and hears nothing for a while, or does again: a swap that changes his numbers where he stands."""
    if on: g.edit("game.blood", lambda t: t.replace("sees: 8.0, lit: 1.9, hears: 0.7", "sees: 0.2, near: 0.2, hears: 0.0"))
    else: g.edit("game.blood", lambda t: t.replace("sees: 0.2, near: 0.2, hears: 0.0", "sees: 8.0, lit: 1.9, hears: 0.7"))
    was = who(g.do("step 1"), "guard"); g.taken("kept"); now = who(g.do("step 1"), "guard")
    g.hold("he is where he was, and forgot nothing by it", far(was["at"], now["at"]["x"], now["at"]["z"]) < 0.15 and abs(was["alert"] - now["alert"]) < 0.1, (was, now))


def water(g):
    """The pool drained, the plate on its bottom trodden on, the gate up, and the pool filled again with the crate floating."""
    blind(g, True)
    for to in ("0,-5", "-0.5,3.4", "1.6,9.6"): g.do(f"step 400 --to {to}")
    s = g.do("step 1"); high = g.do("show crate")["position"]["y"]
    g.hold("the wheel offers to let the water out", s["player"]["prompt"].endswith("Let the water out"), s["player"])
    g.do("step 5 --press use"); g.do("step 480"); low = g.do("show crate")["position"]["y"]
    g.hold("the pool drains and the crate lies on its bottom", high > -0.7 and low < -1.3, (high, low))
    for to in ("2.4,8.3", "5.6,8.3", "6.2,5.0"): s = g.do(f"step 330 --to {to}")
    g.hold("on the bottom the plate is trodden on", s["player"]["at"]["y"] < -1.6 and any("Something heavy" in t for t in s["player"]["told"]), s["player"])
    for to in ("5.6,8.3", "2.2,8.3", "1.6,9.6"): g.do(f"step 330 --to {to}")
    g.hold("the gate is up", g.do("show gate")["position"]["y"] > 4.0)
    g.do("step 5 --press use"); g.do("step 600"); again = g.do("show crate")["position"]["y"]
    g.hold("filled again, the crate has floated up", abs(again - high) < 0.15, (high, again))
    blind(g, False)


def taped(g):
    """All of it from the tape: from a snapshot in its middle, and in another session, over the swaps that changed the guard's numbers."""
    end = g.do("step 60"); at = end["to_tick"]
    g.do(f"rewind --to {at - 900}"); s = g.do("step 900")
    g.hold("from fifteen seconds before it comes to the same again", s["hash"] == end["hash"] and s["same_as_first"] is True, s["hash"])
    g.do("tape-save tapes/yard.tape"); g.do("session-new again")
    s = g.do("tape-run tapes/yard.tape --session again")
    g.hold("in another session the whole tape comes to its hash, over two swaps", s.get("same_as_saved") is True and s["hash"] == end["hash"], s)
    a = g.do("look --plain"); g.hold("look says of each where they are and what they do", len(a["people"]) == 2 and all(p["does"] for p in a["people"]), a.get("people"))
    a = g.do("listen --ticks 180"); g.hold("what is heard has no fault", a.get("findings") == [], a.get("findings"))


def piece(g):
    """Every piece of MORE.md, put in in its order as the page says, each taken by a swap and seen to do what it says."""
    page = (g.at / "MORE.md").read_text()
    code = re.findall(r"^```blood\n(.*?)^```", page, re.M | re.S)
    if not g.hold("the page has its thirty-one pieces of code", len(code) == 31, len(code)): return
    lantern = code.pop(next(n for n, c in enumerate(code) if "round_shadow" in c))
    behind = lambda mark: lambda new: lambda old: old.replace(mark, mark + new, 1)
    before = lambda mark: lambda new: lambda old: old.replace(mark, new + mark, 1)
    instead = lambda line: lambda new: lambda old: re.sub(line, lambda _: new, old, count=1, flags=re.M)
    end_of = lambda fn: lambda new: lambda old: re.sub(r"(\nfn " + fn + r"\(.*?\n)\}\n", lambda m: m.group(1) + new + "}\n", old, count=1, flags=re.S)
    level, state, table = behind("        open: 0.55\n"), behind("    gate: f32 = 0.0,\n"), behind("{ g => g.say.clone() }\n")
    above, pieces, lamps = before("/// All that this game remembers."), behind("let all: Vec<kit.Piece> = [\n"), behind("    lamps: [\n")
    def put(*what):
        for n, file, how in what: g.edit(file + ".blood", how(code[n]))
    g.do("load")
    # ---- somebody else
    put((0, "level", level), (1, "game", state), (2, "game", instead(r"^fn after\(.*\n")), (3, "door", table)); g.taken("restarted")
    s = g.do("step 30"); a = who(s, "porter"); s = g.do("step 700"); b = who(s, "porter")
    g.hold("two people are there, and the porter goes about", len(s["people"]) == 2 and "walks" in a["does"] and far(a["at"], b["at"]["x"], b["at"]["z"]) > 1.0, s["people"])
    # ---- one who hunts
    put((4, "game", above), (5, "game", end_of("after"))); g.taken("kept")
    did = []
    for _ in range(60):
        s = g.do("step 30 --to -3.0,2.0"); did.append(who(s, "guard")["does"])
        if s["player"]["line"].startswith("The guard"): break
    g.hold("he sees them, runs them down, and they are back at the start", any("chases" in d for d in did) and "Out with you" in s["player"]["line"] and far(s["player"]["at"], -2.3, -4.1) < 1.2, (did[-3:], s["player"]))
    # ---- water and a lamp in his hand
    put((6, "level", level), (7, "level", pieces), (8, "game", end_of("happens")), (9, "light", lamps)); g.taken("restarted")
    g.do("step 60"); low = g.do("show tub")["position"]["y"]
    # He would have them on the way to the gate: another future, in which he is blind.
    g.edit("game.blood", lambda t: t.replace("sees: 9.0", "sees: 0.5, hears: 0.0")); g.taken("kept")
    g.do("step 420 --to 0,4.6"); g.do("step 20 --press use"); g.do("step 420"); high = g.do("show tub")["position"]["y"]
    g.hold("with the gate open the trough fills, and the tub floats up in it", high > low + 0.35, (low, high))
    # ---- a scene, and sounds
    sounds(g.at / "sounds")
    put((10, "game", above), (11, "game", state), (12, "feel", instead(r"^    kit\.steps\(steps, PACE\)\n")), (13, "door", instead(r"^    fn fresh\(.*\n")), (14, "door", table), (15, "level", level), (16, "game", end_of("after")))
    g.edit("game.blood", lambda t: t.replace("sees: 0.5, hears: 0.0", "sees: 9.0")); g.taken("restarted")
    s = g.do("step 60"); g.hold("the scene is on, and says its line", s["player"]["line"] == "They lock up at ten.", s["player"])
    g.do("step 330"); s = g.do("step 90 --walk forward"); g.hold("then the player walks", any(m["name"].endswith("/player") for m in s["moved"]), s["moved"])
    heard = g.do("listen --ticks 120"); g.hold("the rain is heard, and nothing is wrong with it", heard.get("findings") == [] and heard["lufs"] > -60, heard.get("findings"))
    # ---- the questions of the page's table, as a game would ask them
    asks = """    let from = kit.player()
    let _ = kit.between(LEVEL, from, kit.at(0.0, 1.0, 20.0))
    let _ = kit.is_seen(from, kit.ahead(), 60.0, 12.0, kit.at(0.0, 1.0, 0.0)) || g.torch || kit.TORCH.shines_on(LEVEL, "gate") || kit.TORCH.shines_at(from)
    let _ = kit.lamp_shines_at(LEVEL, LIGHT, g.say, "lantern", from) || kit.stepped_in_water(LEVEL, "player") is .In
    if kit.depth_of(LEVEL, "player") > 9.0 || kit.stands_on(LEVEL, "player") == "gate" || kit.piece_now(LEVEL, "gate").y > 90.0 || kit.person_now(LEVEL, "guard").y > 90.0 { g.out = !g.out }
    g.folk.noise(kit.at(4.0, 0.0, 4.0), 0.1)
    let _ = kit.throws(LEVEL, "tub", kit.ahead().scale(0.1))
    let part = 0.0f32
    kit.turns(mut part, LEVEL, "wheel", g.opened, kit.at(0.0, 1.0, 0.0), kit.at(0.0, 0.0, 1.0), 540.0, 3.0)
    let _ = kit.turned_about(LEVEL, "fan", kit.at(0.0, 1.0, 0.0), kit.at(0.0, 0.0, 1.0), 30.0)
"""
    g.edit("game.blood", end_of("after")(asks)); g.taken("kept"); g.do("step 30")
    # ---- clothes: another picture of the player, and the same world
    was = g.do("show player")["position"]
    first = g.do("look")
    put((17, "level", instead(r"^        player: .*\n"))); g.taken("restarted")
    then = g.do("look")
    g.hold("the player is dressed anew where they stood, and is another in the picture", first["hash"] != then["hash"] and (then.get("lit") or {}).get("player", "seen") in ("seen", "partly-hidden") and math.dist([was[k] for k in "xz"], [g.do("show player")["position"][k] for k in "xz"]) < 0.3, then.get("lit"))

    # ---- a lantern that throws shadows all round: the world goes on, the picture is another, and it has its maps and is not shut in
    was = g.do("look"); g.edit("light.blood", lamps(lantern)); g.taken("kept"); then = g.do("look")
    drawn = was["hash"] != then["hash"] if sys.platform == "darwin" else "none of the game's lamps" in json.dumps(g.unsure).lower()    # without the deferred frame no lamp is drawn, and look has to say so
    g.hold("the lantern burns in the same world, has its maps, and nothing shuts it in", drawn and "post" not in json.dumps([(then.get("lit") or {}).get(k) for k in ("asks", "cut_short")]), then.get("lit"))
    # ---- a lift, and one who is sent where there is no way
    put((18, "level", pieces), (19, "game", state), (20, "game", end_of("happens")), (21, "game", instead(r"^    if g\.folk\.goes\(.*\n"))); g.taken("restarted")
    did, high = [], 0.0
    for _ in range(60):
        s = g.do("step 40"); p = who(s, "porter"); did.append(p.get("way", "")); high = max(high, p["at"]["y"])
        if high > 2.3 and p["at"]["y"] < 0.3: break
    g.hold("the porter waits for the lift, rides it up, and comes down with it", high > 2.3 and p["at"]["y"] < 0.3 and any("waits for `lift`" in d for d in did), (high, p, did[:12]))
    # A lift that never comes down to him: he stands beside it and says so.
    g.edit("game.blood", lambda t: t.replace("{ !g.out } else { kit.person_now(LEVEL, \"porter\").y > 2.0 }", "{ true } else { true }")); g.taken("kept")
    for _ in range(40):
        p = who(g.do("step 40"), "porter")
        if "waits for `lift`" in p.get("way", "") and p["at"]["y"] < 0.3: break
    g.hold("where it does not come he waits, and it is said for what", "waits for `lift`" in p.get("way", ""), p)
    # ---- a mind of one's own
    put((22, "level", behind("        people: [\n")), (23, "game", above), (24, "game", state), (25, "game", end_of("after"))); g.taken("restarted")
    did = []
    for k in range(24):
        if k == 12: g.edit("game.blood", lambda t: t.replace("    g.cat.lives(", "    if api.World.tick() % 300 == 0 { g.folk.noise(kit.player(), 14.0) }\n    g.cat.lives(", 1)); g.taken("kept")
        did.append(who(g.do("step 60"), "cat")["does"])
    g.hold("the cat comes near to who stands still, and flees when something bangs", any("comes near" in d for d in did) and any("flees" in d for d in did[12:]), did)
    # ---- a camera that somebody holds: the scene once more, now with two shots, read as it ran
    put((28, "game", instead(r"^const OPENING: (?s:.*?)^\] \}\n")), (29, "door", table)); g.do("load --replace")
    r = g.do("shots down"); g.hold("before it has run a shot is read against the level as it stands", r["faults"] == 0 and r["shots"][0]["ran"] is False and "can make this move" in r["shots"][0]["says"], r)
    g.do("step 620"); r = g.do("shots")
    g.hold("then the scene is read as it ran: a crane, and one who walks behind them, and nothing is wrong with either", [s["name"] for s in r["shots"]] == ["down", "behind"] and all(s["ran"] for s in r["shots"]) and r["faults"] == 0, r)
    g.edit("game.blood", lambda t: t.replace(".mark(4.2, kit.at(1.0, 2.1, -6.6)", ".mark(1.2, kit.at(1.0, 2.1, -9.6)")); g.do("load --replace"); g.do("step 620"); r = g.do("shots down")["shots"][0]
    g.hold("a crane that is torn round and goes through the wall is a fault, by the second and the wall's name, and it is said what mends it",
        any(f["rule"] == "set.through" and "`piece-" in f["note"] for f in r["found"]) and any(f["rule"].startswith("travel.") and f["level"] == "FAULT" and f["fix"] for f in r["found"]), r)
    g.edit("game.blood", lambda t: t.replace(".mark(1.2, kit.at(1.0, 2.1, -9.6)", ".mark(4.2, kit.at(1.0, 2.1, -6.6)"))
    # ---- the hunter out of `minds`, his world held against that of the kit's own
    ends = []
    for copied in (False, True):
        if copied:
            shutil.copy2(g.at / "minds/hunter.blood", g.at / "game/src/hunter.blood")
            put((26, "game", state), (27, "game", instead(r"^    let guard = g\.folk\.hunts\(.*\n")))
            g.edit("game.blood", lambda t: t.replace("const GUARD: kit.Hunter = kit.Hunter {", "const GUARD: Hunter = Hunter {"))
        g.do("load --replace")
        for _ in range(8): s = g.do("step 60 --to -3.0,2.0")
        ends.append([(p["name"], p["at"], p["does"].split(",")[0]) for p in s["people"]] + [s["player"]["at"]])
    g.hold("the hunter that was copied does what he did", ends[0] == ends[1], ends)


def pad(g):
    """The window's own loop with no window, by a pad script: the scene watched, and skipped; then a walk in. The same world, and its tape plays again."""
    of_the_yard(g)
    sounds(g.at / "sounds")
    ends = []
    for name, script in (("watched", "480\n60 left=0,1\n20\n"), ("skipped", "40\n4 east\n436\n60 left=0,1\n20\n")):
        (g.at / f"{name}.pad").write_text(script)
        g.do(f"play --unseen {name}.pad"); g.do(f"session-new {name}")
        s = g.do(f"tape-run .duniya/play/session.tape --session {name}")
        # By the clock: a picture may bring two ticks, so a walk can begin a tick later. What is compared is the world after the scene and before the walk.
        g.hold(f"{name} by the pad, its tape plays again to its hash", s.get("same_as_saved") is True and s["ticks"] >= 560, s)
        ends.append(g.do(f"rewind --to 470 --session {name}").get("hash"))
    g.hold("who skipped is in the world of who watched", ends[0] == ends[1] and ends[0], ends)


def feel(g):
    """Every feel of FEEL.md in the same yard, one after another, each begun anew: the same hand on the stick, and another thing each time."""
    code = re.findall(r"^```blood\n(.*?)^```", (g.at / "FEEL.md").read_text(), re.M | re.S)
    if not g.hold("the page has its seventeen pieces of code", len(code) == 17, len(code)): return
    born = (g.at / "game/src/feel.blood").read_text()
    def feels(name, *of, thing=None):
        text = born
        for n in of:
            for fn in ("view", "moves"):
                if f"fn {fn}(" in code[n]: text = re.sub(r"(^///[^\n]*\n)*^fn " + fn + r"\(.*?(\}\n(?=\n|\Z))", lambda _: code[n], text, count=1, flags=re.M | re.S)
        (g.at / "game/src/feel.blood").write_text(text); g.hold(f"{name}: is written otherwise", (text != born) == bool(of)); g.do("load --replace")
        def goes(how, way): r = g.do(f"step {how}" + ((f" --push walk={way}" if thing else f" --walk {'right' if way == '1,0' else 'forward'}") if way else "")); return g.do(f"show {thing}")["position"] if thing else r["player"]["at"]
        look = g.do("look"); a = goes(1, ""); b = goes(60, "1,0"); g.do("load --replace"); g.do("step 1"); c = goes(60, "0,1")
        return look, (b["x"] - a["x"], b["z"] - a["z"]), (c["x"] - a["x"], c["z"] - a["z"])
    drawn = lambda l: ((l.get("lit") or {}).get("player") or "seen")
    g.do("load")
    l, right, ahead = feels("as it is born")
    g.hold("over the shoulder: seen, and right is a step to the side", drawn(l) != "not-there" and right[0] < -1.0 and abs(right[1]) < 0.4 and ahead[1] > 1.0, (drawn(l), right, ahead))
    l, right, ahead = feels("through their eyes", 0)
    g.hold("through their eyes: nobody is on the picture, and they go as they look", (drawn(l) not in ("seen", "partly-hidden") or not l.get("lit")) and right[0] < -1.0, (drawn(l), right))
    l, right, ahead = feels("from above", 1, 2)
    g.hold("from above: up on the stick is up in the picture", ahead[1] > 1.0 and right[0] < -1.0 and drawn(l) != "not-there", (drawn(l), right, ahead))
    l, right, ahead = feels("cameras on walls", 3, 4)
    g.hold("a camera on the wall: ahead is away from it, aslant over the yard", ahead[0] < -0.5 and ahead[1] > 0.3, (right, ahead))
    l, right, ahead = feels("driven", 5, 6)
    g.hold("driven: the stick to the side goes nowhere", math.hypot(*right) < 0.1 and ahead[1] > 0.6, (right, ahead))
    g.edit("game.blood", lambda t: t.replace("    gate: f32 = 0.0,\n", "    gate: f32 = 0.0,\n    breath: f32 = 0.0,\n    footing: kit.Footing = kit.Footing {},\n"))
    l, right, ahead = feels("a body of its own", 7)
    g.do("load --replace"); g.do("step 1"); a = g.do("step 1")["player"]["at"]; b = g.do("step 60 --walk forward --press jump")["player"]["at"]
    g.hold("a body of its own: the stick alone goes nowhere, a press throws it", math.hypot(*ahead) < 0.05 and b["z"] - a["z"] > 1.5, (ahead, a, b))
    # ---- nobody: a marble in the same yard, and then it is as it was
    held(g, code)
    files = {f: (g.at / "game/src" / f).read_text() for f in ("level.blood", "game.blood")}
    g.edit("level.blood", lambda t: re.sub(r"^        player: .*\n", "", t.replace("    let all: Vec<kit.Piece> = [\n", "    let all: Vec<kit.Piece> = [\n" + code[8], 1).replace("start: kit.at(-2.3, 0.0, -4.1), facing: 13.0", "who: .Nobody"), flags=re.M))
    g.edit("game.blood", lambda t: t.replace('kit.away(LEVEL, "gate")', 'kit.apart(LEVEL, "gate", "marble")'))
    l, right, ahead = feels("nobody at all", 9, 10, thing="marble")
    g.hold("a marble: it is what is steered, nobody is drawn, and it rolls on when it is let go", drawn(l) == "not-drawn" and right[0] < -1.0 and ahead[1] > 1.0, (drawn(l), right, ahead))
    a = g.do("show marble"); g.do("step 60"); b = g.do("show marble"); people = g.do("load --replace")
    g.hold("nobody is in the level, and what only somebody with legs can do is refused", b["position"]["z"] - a["position"]["z"] > 0.3 and people.get("walkers") == 0, (a["position"], b["position"], people))
    g.do("step 1 --walk forward", "no_person"); g.do("show player", "no_thing")
    g.edit("feel.blood", lambda t: t.replace('about: .Some(kit.piece_now(LEVEL, "marble")), ', "")); r = g.do("load --replace", "game_refused")
    g.hold("a view that follows nobody is refused before the first tick, with what to say", "who: .Nobody" in str(r) and "about:" in str(r), r)
    for f, t in files.items(): (g.at / "game/src" / f).write_text(t)
    # ---- edges: the yard as it came is closed; with a wall gone it is not; and with the footing nobody is lost
    (g.at / "game/src/feel.blood").write_text(born); g.edit("game.blood", lambda t: re.sub(r"^fn after\(.*\n", lambda _: "fn after(mut g: State) needs { api.World } {\n" + code[11] + "}\n", t, flags=re.M)); g.do("load --replace")
    r = g.do("roam --places 900"); g.hold("the yard is closed all round", r.get("falls") == [] and r.get("traps") == [] and r.get("stuck") == [] and r.get("reached", 0) > 100, r)


def held(g, code):
    """Somebody has the camera in the hand: another picture, the same world, and a key that takes the hand away."""
    feel = g.at / "game/src/feel.blood"; was, state = feel.read_text(), (g.at / "game/src/game.blood").read_text()
    ends = []
    for hand in (False, True):
        g.edit("game.blood", lambda t: t.replace("    gate: f32 = 0.0,\n", "    gate: f32 = 0.0,\n" + code[13], 1)) if not hand else None
        text = re.sub(r"^fn view\(.*?(\}\n(?=\n|\Z))", lambda _: code[12] if hand else code[12].replace("held: .Some(kit.Held { by: .Shoulder, sway: kit.Sway { steps: 0.8 } })", "held: .None"), was, count=1, flags=re.M | re.S)
        text = text.replace('kit.button("skip")]\n', 'kit.button("skip"), ' + code[14].strip() + ']\n', 1).replace('kit.by("skip", "Enter")', 'kit.by("skip", "Enter"), ' + code[15].strip(), 1); text = re.sub(r"(\nfn moves\(.*?\n)\}\n", lambda m: m.group(1) + code[16] + "}\n", text, count=1, flags=re.S)
        feel.write_text(text); g.do("load --replace")
        def eye(): at = g.do("look")["report"]["camera"]["again"]; return at, g.do(f"look --plain --view {at}")["hash"]
        s = g.do("step 90 --walk forward"); a = g.do("look")["hash"]; again = g.do("look")["hash"]; was_seen = eye()
        g.do("rewind --to 60"); g.do("step 30"); back = eye()
        # The lit picture after going back is held by `faults.py --only back`.
        ends.append((s["hash"], s["player"]["at"], a)); g.hold("the same tick has the same picture, and after going back the same camera before the same things", a == again and was_seen == back, (a, again, was_seen, back))
    g.hold("a hand on the camera is seen, and the world knows nothing of it", ends[0][:2] == ends[1][:2] and ends[0][2] != ends[1][2], ends)
    feel.write_text(was); (g.at / "game/src/game.blood").write_text(state)


def half(base, name, f):
    g = Half(base, name)
    try: f(g)
    except Exception as e: g.hold(f"{name} went to its end", False, repr(e))
    finally:
        g.end()
        with says: print(f"== {name}\n" + "\n".join(g.lines), flush=True)
    return g


def main(a):
    base = Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else Path(tempfile.mkdtemp(prefix="duniya-life-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    base.mkdir(parents=True, exist_ok=True)
    only = a[a.index("--only") + 1] if "--only" in a else ""
    todo = [(n, f) for n, f in (("yard", yard), ("pages", piece), ("pad", pad), ("feel", feel)) if not only or n == only]
    for n, _ in todo:
        if (base / n).exists(): shutil.rmtree(base / n)
    workers = max(1, min(len(todo), int(os.environ.get("DUNIYA_WORKERS", "4"))))
    if workers <= 1:
        for n, f in todo: half(base, n, f)
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            for _ in pool.map(lambda item: half(base, item[0], item[1]), todo): pass
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    if "--keep" not in a: shutil.rmtree(base)
    print("GREEN: people, water, a scene, sounds and lamps, as a new game has them"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
