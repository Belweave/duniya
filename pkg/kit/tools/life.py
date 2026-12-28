#!/usr/bin/env python3
"""Somebody else in a new game, played: the worked example in pkg/kit/tools/yard, and every piece of code of a new folder's MORE.md. No window, no sound.

  life.py [--keep DIR] [--only yard|pages|pad]
    --keep DIR   the games, answers and pictures stay there (else in a scratch folder that is removed when all held)
    --only       one of the three parts

The program is DUNIYA_BIN, or bin/duniya of this checkout. The three parts need nothing of each other and run side by side. The last line is GREEN or RED.
Exit: 0 all held, 1 not, 2 it could not be begun."""
import json, math, os, random, re, shlex, shutil, struct, subprocess, sys, tempfile, threading, wave
from pathlib import Path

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
        r = subprocess.run(["./duniya", *shlex.split(line), "--json"], cwd=self.at, env=ENV, capture_output=True, text=True)
        (self.at / f"answers/{self.count:03d}-{re.sub(r'[^a-z0-9]+', '-', line.lower())[:40]}.json").write_text(r.stdout + r.stderr)
        try: a = json.loads(r.stdout)
        except ValueError: a = {"ok": False, "error": {"code": "no_receipt", "what": r.stdout + r.stderr}}
        if not (a.get("ok") if want == "ok" else (a.get("error") or {}).get("code") == want): self.hold(line, False, a.get("error", a))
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


def yard(g):
    for f in (YARD / "game/src").glob("*.blood"): shutil.copy2(f, g.at / "game/src" / f.name)
    # A sound that is not there is refused by its name, and nothing is begun.
    g.do("load", want="game_refused")
    sounds(g.at / "sounds")
    g.do("load")
    # ---- the scene, watched and skipped
    s = g.do("step 90"); g.hold("a line is told on the way", s["player"]["line"] == "One man, and one lantern.", s["player"])
    s = g.do("step 450"); watched = s["hash"]
    g.hold("the scene walked the player to the spot", far(s["player"]["at"], -0.6, -8.6) < 0.2, s["player"]["at"])
    g.do("session-new skipped"); g.do("load --session skipped"); g.do("step 60 --session skipped"); g.do("step 2 --skip --session skipped")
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
        for _ in range(n // 30): s = g.do(f"step 30 --to {to} --soft"); seen.append(who(s, "guard")["alert"])
    g.hold("they came behind the plaster wall unseen", far(s["player"]["at"], -2.4, -1.2) < 0.5 and max(seen) < 1.0 and not s["player"]["told"], (s["player"], max(seen)))
    return s


def seen_and_lost(g):
    """In the opening with the torch on, while he is at the far side of the yard; then away, behind the wall of the court, until he gives up."""
    did, whistled, s = [], False, {}
    for _ in range(140):
        if who(g.do("step 15"), "guard")["at"]["z"] > 4.5: break
    g.do("step 240 --to 0,-5.0")
    for k in range(160):
        s = g.do("step 15 --torch" if k == 0 else "step 15"); did.append(who(s, "guard")["does"])
        whistled = whistled or any("whistle" in x for x in s["player"]["sounds"])
        if "chases" in did[-1]: break
    g.hold("he notices the torch from afar, whistles, and goes after them", "chases" in did[-1] and whistled, did[-4:])
    g.do("step 1 --torch")
    # He hears a runner through the wall as well, and goes to where he heard them last: so far away while they run, and softly where they hide.
    way = [(0.8, -7.0), (4.8, -8.9), (8.2, -9.2), (8.2, -11.2), (6.8, -11.3)]
    for k in range(160):
        at = s["player"]["at"]
        while len(way) > 1 and far(at, *way[0]) < 0.6: way.pop(0)
        s = g.do(f"step 10 {'--run' if len(way) > 1 else '--soft'} --to {way[0][0]},{way[0][1]}"); did.append(who(s, "guard")["does"])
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
    for to in ("5.0,-10.8", "5.0,-8.8"): s = g.do(f"step 420 --to {to} --soft")
    g.hold("the prompt says what can be done", s["player"]["prompt"].endswith("Throw the bottle"), s["player"])
    for _ in range(140):
        s = g.do("step 15"); p = who(s, "guard")
        if abs(p["at"]["x"] - 4.5) < 1.5 and p["at"]["z"] < -3.0: break
    s = g.do("step 60 --use-it"); did = [who(s, "guard")["does"]]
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
    g.do("step 5 --use-it"); g.do("step 480"); low = g.do("show crate")["position"]["y"]
    g.hold("the pool drains and the crate lies on its bottom", high > -0.7 and low < -1.3, (high, low))
    for to in ("2.4,8.3", "5.6,8.3", "6.2,5.0"): s = g.do(f"step 330 --to {to}")
    g.hold("on the bottom the plate is trodden on", s["player"]["at"]["y"] < -1.6 and any("Something heavy" in t for t in s["player"]["told"]), s["player"])
    for to in ("5.6,8.3", "2.2,8.3", "1.6,9.6"): g.do(f"step 330 --to {to}")
    g.hold("the gate is up", g.do("show gate")["position"]["y"] > 4.0)
    g.do("step 5 --use-it"); g.do("step 600"); again = g.do("show crate")["position"]["y"]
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
    if not g.hold("the page has its eighteen pieces of code", len(code) == 18, len(code)): return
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
    g.do("step 420 --to 0,4.6"); g.do("step 20 --use-it"); g.do("step 420"); high = g.do("show tub")["position"]["y"]
    g.hold("with the gate open the trough fills, and the tub floats up in it", high > low + 0.35, (low, high))
    # ---- a scene, and sounds
    sounds(g.at / "sounds")
    put((10, "game", above), (11, "game", state), (12, "game", instead(r"^    kit\.walk\(mut g\.me, PACE\)\n")), (13, "door", instead(r"^    fn fresh\(.*\n")), (14, "door", table), (15, "level", level), (16, "game", end_of("after")))
    g.edit("game.blood", lambda t: t.replace("sees: 0.5, hears: 0.0", "sees: 9.0")); g.taken("restarted")
    s = g.do("step 60"); g.hold("the scene is on, and says its line", s["player"]["line"] == "They lock up at ten.", s["player"])
    g.do("step 330"); s = g.do("step 90 --walk forward"); g.hold("then the player walks", any(m["name"].endswith("/player") for m in s["moved"]), s["moved"])
    heard = g.do("listen --ticks 120"); g.hold("the rain is heard, and nothing is wrong with it", heard.get("findings") == [] and heard["lufs"] > -60, heard.get("findings"))
    # ---- the questions of the page's table, as a game would ask them
    asks = """    let from = kit.player()
    let _ = kit.between(LEVEL, from, kit.at(0.0, 1.0, 20.0))
    let _ = kit.is_seen(from, kit.ahead(), 60.0, 12.0, kit.at(0.0, 1.0, 0.0)) || kit.torch_on(g.me) || kit.torch_shines_on(g.me, LEVEL, "gate") || kit.torch_shines_at(g.me, from)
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


def pad(g):
    """The window's own loop with no window, by a pad script: the scene watched, and skipped; then a walk in. The same world, and its tape plays again."""
    for f in (YARD / "game/src").glob("*.blood"): shutil.copy2(f, g.at / "game/src" / f.name)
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
    todo = [(n, f) for n, f in (("yard", yard), ("pages", piece), ("pad", pad)) if not only or n == only]
    for n, _ in todo:
        if (base / n).exists(): shutil.rmtree(base / n)
    runs = [threading.Thread(target=half, args=(base, n, f)) for n, f in todo]
    for t in runs: t.start()
    for t in runs: t.join()
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    if "--keep" not in a: shutil.rmtree(base)
    print("GREEN: people, water, a scene, sounds and lamps, as a new game has them"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
