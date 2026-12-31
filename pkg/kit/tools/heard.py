#!/usr/bin/env python3
"""Three games that share no sound and no file of one: a race, whose motors are made of their revolutions and their pull; a dark cave that is played by ear alone; and a tune that the player's hands complete.
And a new game, given sounds of its own as its own SOUND.md says.
`heard/` beside this holds the games. Each is played through the window's own loop with no window and no loudspeaker, held by its tape, and then `duniya listen` says what was heard, voice by voice.

  heard.py [--only race|cave|beat|author] [--keep DIR]
    --keep DIR   the sounds (WAV), their pictures and the tapes go there (else to a scratch folder that is removed when all held)

DUNIYA_BIN names a program that is built already; without it bin/duniya of this folder is taken. No window, no sound.
The last line is GREEN or RED. Exit: 0 all held, 1 not, 2 it could not be begun."""
import concurrent.futures, json, math, os, re, shlex, shutil, signal, subprocess, sys, tempfile, threading, time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from touch import PROGRAM, Game, Stopped, _lock, hold, red, warm_cache

# Only a Mac draws the game's own picture so far: elsewhere `look` has a stand-in with no light and no words, and what one sees is not held there.
DRAWS = sys.platform == "darwin"


class Heard(Game):
    def __init__(self, name, base, kept, extra_env=None): super().__init__(name, base, kept, "heard", extra_env=extra_env)

    def listen(self, name, ticks, session="again", *words):
        """What the last ticks sound like: the receipt, with every voice in numbers under `voices` and every group under `groups`."""
        q = self.do("listen", "--ticks", ticks, "--session", session, *words)
        if "all" not in q: raise Stopped("nothing was listened to")
        for of, to in ((q["wav"], f"{self.name}-{name}.wav"), (q["picture"], f"{self.name}-{name}.png")): shutil.copy2(self.at / of, self.kept / to)
        self.lines = q["voices"]
        return dict(q, **{k: v for k, v in json.loads((self.at / q["all"]).read_text()).items() if k in ("voices", "groups", "sounds")})
    def field(self, name, session="main"):
        """One field of the game's state, however long it is."""
        fields = self.do("game-state", "--only", name, "--session", session).get("fields", [])
        return {f["name"]: json.loads(f["value"]) for f in fields if not f["left_out"]}
    def swap(self):
        """The files as they are now. One that is refused changes nothing, and what is heard then is the old game."""
        q = self.do("swap")
        if q.get("how") == "refused": hold("the change is taken", False, q.get("line")); raise Stopped("a change was refused")
    def held_up(self, script):
        """The same hands again while the player stands still for 90 ms four times a second, as on a machine with too much to do. How often it was held, and whether its tape is the very same."""
        at = self.at / ".duniya/play/session.tape"; was, over, held = at.read_bytes(), threading.Event(), [0]
        def holds():
            while not over.wait(0.16):
                for p in map(int, subprocess.run(["pgrep", "-f", f"play-window={self.at} "], capture_output=True, text=True).stdout.split()):
                    try: os.kill(p, signal.SIGSTOP); time.sleep(0.09); os.kill(p, signal.SIGCONT); held[0] += 1
                    except ProcessLookupError: pass
        t = threading.Thread(target=holds); t.start()
        try: self.do("play", "--unseen", script)
        finally: over.set(); t.join()
        return held[0], at.read_bytes() == was
    def of(self, q, what, **more): return [v for v in q["voices"] if v["what"] == what and all(v[k] == x for k, x in more.items())]


def near(a, b, by): return abs(a - b) <= by


def race(g):
    """Eight motors that are what their revolutions and their pull make of them, and seven of them go past one's ears."""
    # The ten seconds in which the player goes from the last place through the field.
    g.played(); end = 700; g.do("rewind", "--to", end, "--session", "again"); q = g.listen("a-lap", 600)
    hold(f"ten seconds of a lap, {q['lufs']:.1f} LUFS, {len(q['voices'])} voices, and the judge has nothing against them", q["findings"] == [] and -26 < q["lufs"] < -12, q["findings"])
    def turns(tick): g.do("rewind", "--to", tick, "--session", "again"); return g.field("karts.0.motor", "again")["turns"] / 60
    mine = g.of(q, "motor", id="0")[0]; first, last = (turns(k) for k in (end - 599, end))
    hold(f"one's own motor is as high as it turns: {mine['pitch'][0]:.1f} and {mine['pitch'][1]:.1f} firings a second, where the wheels say {max(first, 15):.1f} and {max(last, 15):.1f}",
         near(mine["pitch"][0], max(first, 15), 0.02 * first + 1) and near(mine["pitch"][1], max(last, 15), 0.02 * last + 1), mine)
    others = [v for v in g.of(q, "motor") if v["id"] != "0"]; passes = [v for v in others if v["metres"][0] < 3.5]
    hold(f"{len(passes)} of the seven came nearer than 3.5 m and went as far as {max(v['metres'][1] for v in passes or others):.0f} m", len(others) == 7 and len(passes) == 7, [v["metres"] for v in others])
    kinds = {v["what"] for v in q["voices"]}
    hold(f"what else a race is made of: {', '.join(sorted(kinds))}", {"motor", "wind", "road", "scrub", "clack"} <= kinds, kinds)
    names = {x["name"]: x for x in q["groups"]}; hold("its three groups are told", {"mine", "karts", "air"} <= set(names), names)
    g.do("rewind", "--to", 700, "--session", "again"); g.listen("horn", 120); hold("the horn, while the key was down", bool([v for v in g.lines if v.startswith("horn")]), g.lines)
    # The same samples when one goes back and comes forward again.
    a = g.listen("once", 300); g.do("rewind", "--to", 350, "--session", "again"); g.do("rewind", "--to", 700, "--session", "again"); b = g.listen("twice", 300)
    hold("gone back and come again: the same samples", (g.at / a["wav"]).read_bytes()[44:] == (g.kept / "race-once.wav").read_bytes()[44:] == (g.kept / "race-twice.wav").read_bytes()[44:], (a["wav"], b["wav"]))
    for x in ("once", "twice"): [(g.kept / f"race-{x}.{e}").unlink() for e in ("wav", "png")]
    # What a game can say wrong is refused or silenced in words, and never the whole.
    g.do("load", "--replace"); g.do("step", 30)
    g.edit("sound.blood", 'kit.voice("horn", 0)', 'kit.voice("hoot", 0)'); g.edit("sound.blood", "if g.honks", "if true"); g.swap(); r = g.do("step", 60); say = json.dumps(r) + g.unsure
    hold("a voice of a sound that the level has not is named, with those it has", "`hoot`" in say and "horn" in say, say[-900:])
    g.edit("sound.blood", 'kit.voice("hoot", 0)', 'kit.voice("horn", 0).loud(0.0 / (g.laps.to_f32() * 0.0))'); g.swap(); r = g.do("step", 60); say = json.dumps(r) + g.unsure
    q = g.listen("one-bad-number", 60, "main"); hold("a number that is none silences that one voice, and the others go on", "`horn`" in say and "none" in say and q["lufs"] > -40 and not g.of(q, "horn"), (say[-600:], q["lufs"]))
    g.edit("sound.blood", ".turn(\"load\", k.pulls())", ".turn(\"laod\", k.pulls())"); g.swap(); r = g.do("step", 60); say = json.dumps(r) + g.unsure
    hold("a knob that no layer has is named, with those there are", "`laod`" in say and "load" in say, say[-900:])


def cave(g):
    """Nothing is seen. A clap comes back from each wall as late as it is far; what stands behind stone is quiet; and one finds a stone by its note."""
    g.played(); q = g.listen("blind", 600)
    hold(f"ten seconds of the dark, {q['lufs']:.1f} LUFS, and the judge has nothing against them", q["findings"] == [] and -45 < q["lufs"] < -18, (q["lufs"], q["findings"]))
    g.do("load", "--replace"); g.do("step", 400); lit = g.look("seen"); DRAWS and hold("and there is nothing to see", lit.get("black", 0) > 0.99, lit); g.do("step", 2, "--press", "clap"); c = g.field("claps.0"); g.do("step", 40); q = g.listen("a-clap", 60, "main")
    at = lambda v: math.dist((v["x"], v["y"], v["z"]), (c["from"]["x"], c["from"]["y"], c["from"]["z"]))
    said = sorted((at(w) / 343 for w in c["walls"])); heard = sorted(v["from"] for v in g.of(q, "clap")); own, back = heard[0], [x - heard[0] for x in heard[1:]]
    hold(f"a clap and {len(back)} of it from the walls, each as late as its wall is far, from {1000 * min(said):.0f} to {1000 * max(said):.0f} ms", len(back) == len(said) and all(near(a, b, 0.018) for a, b in zip(back, said)), (said, back))
    beast = lambda: g.of(g.listen("beast", 60, "main"), "breath")[0]
    # The same thing at the same distance, with the wall between the halls before it and without.
    g.do("rewind", "--to", 0); g.do("step", 90); here = beast(); r = g.do("step", 500, "--to", "0,14")
    g.do("step", 200, "--to", "-9,14"); there = beast()
    hold(f"what sleeps is {here['level_db']:.0f} dB from {here['metres'][0]:.0f} m in the open and {there['level_db']:.0f} dB from {there['metres'][0]:.0f} m behind the stone", there["level_db"] < here["level_db"] - 9, (here, there))
    g.do("rewind", "--to", 0); g.do("step", 520, "--to", "-4.4,5.7"); g.do("step", 2, "--press", "take"); s = g.state(); g.do("step", 100); q = g.listen("a-stone-taken", 180, "main")
    steps = g.of(q, "heel"); hold("the first stone is taken, and it is told by three notes", s["has"] == [True, False, False] and len(g.of(q, "taken")) == 1, (s["has"], g.lines))
    q = g.listen("steps", 360, "main"); steps = g.of(q, "heel"); hold(f"each step is a voice of the game's: {len(steps)} heels", 4 <= len(steps) <= 40 and not [x for x in q["sounds"] if "step" in x["what"]], q["sounds"][:4])


BEATS = [8, 9, 10, 11, 12, 13, 14, 15.5, 16, 17, 17.5, 18, 19.5, 20, 21, 22, 23, 24, 24.5, 25, 26, 27, 28, 28.5, 29, 30, 31, 32]
HANDS = [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1]


def pad(presses, ends):
    """Hands that press each key at its look, counted from 0, for four looks."""
    out, at = [], 0
    for look, key in presses: out += [str(look - at)] * (look > at) + [f"4 key={key}"]; at = look + 4
    return "\n".join(out + [str(ends - at)]) + "\n"
def tune(late_ms, began=0.5, many=28, at=0): return [(at + round(60 * (began + b * 60 / 118) + late_ms * 0.06), "FJ"[h]) for b, h in list(zip(BEATS, HANDS))[:many]]


def beat(g):
    """The music is made while it plays, each note begins at the sample of its beat, and a hand is judged by when it was heard."""
    (g.at / "hands.pad").write_text(pad(tune(0), 1100)); s = g.played(); q = g.state("again")
    hold(f"each note at its moment: {q['best']} of 28 right on it", q["best"] == 28 and q["lost"] == 0, q)
    q = g.listen("the-tune", 600, "again", "--groups"); hold(f"ten seconds of it, {q['lufs']:.1f} LUFS, and the judge has nothing against them", q["findings"] == [] and -22 < q["lufs"] < -9, (q["lufs"], q["findings"]))
    for f in q["alone"]: shutil.copy2(g.at / f, g.kept / ("beat-" + Path(f).name.split("-", 3)[3]))
    drums = [v for v in q["voices"] if v["what"] in ("kick", "snare", "hat", "hat-open", "bass", "pad") and v["from"] > 0]; worst = max(abs(v["off_beat"] or 0) for v in drums)
    hold(f"{len(drums)} voices of the band, each on its sixteenth: the farthest is {worst:.3f} ms off", len(drums) > 80 and worst < 0.03 and all(v["off_beat"] is not None for v in drums), [v for v in drums if v["off_beat"] is None][:3])
    names = {x["name"]: x for x in q["groups"]}; hold(f"the chords go down under the drums by {names.get('pads', {}).get('ducked_db', 0):.1f} dB", names.get("pads", {}).get("ducked_db", 0) > 5, names)
    (g.at / "hands.pad").write_text(pad(tune(55), 1100)); g.do("play", "--unseen", "hands.pad"); g.tape(".duniya/play/session.tape", "late"); q = g.state("late")
    hold(f"55 ms after each it is near and not right on it: {q['best']}, {q['good']} and {q['lost']}, the last by {1000 * q['off']:.0f} ms", q["good"] == 28 and 0.036 < q["off"] < 0.09, q)
    # Headphones that nobody told of: 120 ms. First the small screen, seven taps, and then the tune, as late as before.
    clicks = [(20 + 36 + 36 * k + 7, "F") for k in range(1, 8)]; again = 360
    (g.at / "hands.pad").write_text(pad([(20, "O"), *clicks, (again, "O"), *tune(117, 0.6, 12, again)], again + 700)); g.do("play", "--unseen", "hands.pad"); g.tape(".duniya/play/session.tape", "far"); q = g.state("far")
    hold(f"who hears 117 ms late taps seven times, the game says {1000 * q['delay']:.0f} ms, and then they are right on it: {q['best']} of 12", near(q["delay"], 0.117, 0.012) and q["best"] == 12, q)
    held, same = g.held_up("hands.pad"); hold(f"held up {held} times on the way, the hands do the same at the same ticks", held > 20 and same, (held, same))
    mid = g.then(300, "far"); lit = g.do("look", "--session", "far"); shutil.copy2(g.at / lit["lit"]["full"], g.kept / "beat-sets-the-delay.png") if (lit.get("lit") or {}).get("full") else None
    hold("the small screen is there while it is set", mid["sets"] is True and len(mid["taps"]) >= 6, mid)


def author(g):
    """A new game made to sound as its own SOUND.md says: every piece of code of that page put in where it says, and the page's own lines typed."""
    page = (g.at / "SOUND.md").read_text(); code = dict(re.findall(r"^```blood ([\w-]+)\n(.*?)^```", page, re.M | re.S)); src = g.at / "game/src"
    want = ["delay-does", "delay-keys", "delay-made", "delay-screen", "delay-sound", "delay-state", "delay-tick", "door", "drums", "level", "lines", "motor", "noises", "radio", "sound", "tune"]
    if not hold("SOUND.md has its sixteen pieces of code", sorted(code) == want, sorted(code)): return
    g.do("load"); g.do("step", 120); q = g.listen("before", 120, "main"); hold("a new game says no voice, and nothing sounds in it while nobody walks", q["voices"] == [] and q["lufs"] < -60, (q["lufs"], g.lines))
    (src / "sound.blood").write_text(code["sound"])
    g.edit("door.blood", "g, f => screen(g, f) }\n", "g, f => screen(g, f) }\n" + code["door"]); g.edit("level.blood", "        steps: 1.0\n", code["level"])
    lines = [shlex.split(x, comments=True)[1:] for x in re.search(r"^```sh\n(.*?)^```", page, re.M | re.S).group(1).splitlines()]
    g.do("load", "--replace")
    for words in lines[:-1]: g.do(*words)
    hold("the page's own `listen` goes through", bool(g.do(*lines[-1]).get("alone")))
    q = g.listen("the-yard", 580, "main"); kinds = {v["what"] for v in q["voices"]}
    hold(f"the gutter, the wind, the feet and the bell of the gate, {q['lufs']:.1f} LUFS: nothing against them", q["findings"] == [] and {"drop", "wind", "heel", "bell"} <= kinds and not [x for x in q["sounds"] if "step" in x["what"]], (q["findings"], g.lines, q["sounds"][:3]))
    # The other pieces, each where the page says.
    into = 'pub const SOUNDS: Vec<kit.Sound> = [\n'; g.edit("sound.blood", into, into + "    MOTOR\n" + code["drums"] + code["delay-made"])
    f = src / "sound.blood"; f.write_text(f.read_text() + "\n" + code["motor"] + "\n" + code["tune"] + "\n" + code["lines"])
    g.edit("sound.blood", "    let now = kit.moment()\n", code["delay-sound"] + "    let now = kit.moment()\n")
    g.edit("game.blood", "    say: kit.Say = kit.Say {},\n", "    say: kit.Say = kit.Say {},\n" + code["delay-state"]); g.edit("game.blood", "    g.say.begin()\n", "    g.say.begin()\n" + code["delay-tick"])
    g.edit("feel.blood", 'kit.button("skip")]', code["delay-does"].strip() + ' kit.button("skip")]'); g.edit("feel.blood", 'kit.by("skip", "Enter")\n', 'kit.by("skip", "Enter")\n' + code["delay-keys"])
    g.edit("words.blood", "    out\n}", code["delay-screen"] + "    out\n}")
    (src / "noises.blood").write_text("namespace game\n\n" + code["noises"])
    g.do("load", "--replace"); g.do("step", 60); g.do("step", 2, "--press", "delay"); g.do("step", 41)
    # A tap 6 ticks after each click: a hundred thousandths of a second, and half a tick for when in its tick it was.
    for _ in range(6): g.do("step", 1, "--press", "tap"); g.do("step", 35)
    s = g.state(); hold(f"tapped with the clicks as somebody hears them who hears late: {1000 * s['delay']:.0f} ms", s["sets"] is True and 0.03 < s["delay"] < 0.16 and len(s["taps"]) == 6 and max(s["taps"]) - min(s["taps"]) < 0.004, s)
    lit = g.look("the-delay"); DRAWS and hold("the small screen for it can be read", any("thousandths" in str(x) for x in lit.get("words", []) + lit.get("screen", [])), lit)
    g.do("step", 2, "--press", "delay")
    # The motor, the tune and the noises are there to be copied: each is put in and heard.
    f.write_text(f.read_text().replace("    if g.opened {", '    out.push(motor(0, kit.at(0.0, 0.5, 0.0), kit.V3 {}, 5200.0, 0.7))\n    if g.opened {', 1)); g.swap(); g.do("step", 90); q = g.listen("motor", 60, "main")
    m = g.of(q, "motor"); hold("the motor of the page fires as often as it turns: 86.7 a second", len(m) == 1 and near(m[0]["pitch"][1], 5200 / 60, 0.5) and m[0]["level_db"] > -40, m)
    g.edit("sound.blood", "    out.push(motor(0, kit.at(0.0, 0.5, 0.0), kit.V3 {}, 5200.0, 0.7))\n", "    for v in tune(kit.Tempo { a_minute: 120.0, bar: 4, began: 0.0 }) { out.push(v.clone()) }\n"); g.edit("sound.blood", '.loud(0.9)]).loud(0.8) }', '.loud(0.9)]).loud(0.8).beat(kit.Tempo { a_minute: 120.0, bar: 4, began: 0.0 }) }')
    g.swap(); g.do("step", 300); q = g.listen("tune", 240, "main"); band = [v for v in q["voices"] if v["what"] in ("kick", "hat", "bass") and v["from"] > 0]
    hold(f"the tune of the page: {len(band)} voices, each on its beat", len(band) >= 20 and all(abs(v["off_beat"]) < 0.03 for v in band) and q["findings"] == [], (q["findings"], g.lines[:9], band[:3]))
    # The receiver: on the watch's place of the dial the watch is heard and hardly any hiss, far off it the hiss alone, and a little beside it the howl.
    g.edit("sound.blood", into, into + '    kit.made("watch", [kit.layer(.Sine).hz(500.0).loud(0.5)])\n    kit.made("ship", [kit.layer(.Sine).hz(700.0).loud(0.5)])\n    kit.made("static", [kit.layer(.White).loud(0.4)])\n    kit.made("howl", [kit.layer(.Sine).hz(1.0).by("hz").loud(0.5)])\n')
    f.write_text(f.read_text() + "\n" + code["radio"]); tuned = {}; was = "for v in tune(kit.Tempo { a_minute: 120.0, bar: 4, began: 0.0 }) { out.push(v.clone()) }"
    for dial in ("640.0", "641.5", "700.0"):
        now_ = f"for v in receiver(kit.at(0.0, 1.0, 0.0), {dial}, 0.0) {{ out.push(v.clone()) }}"; g.edit("sound.blood", was, now_); was = now_
        g.swap(); g.do("step", 120); q = g.listen(f"radio-{dial}", 60, "main"); tuned[dial] = {v["what"]: v["level_db"] for v in q["voices"] if v["what"] in ("watch", "static", "howl")}
    at, by, off = (tuned[d] for d in ("640.0", "641.5", "700.0"))
    hold(f"a receiver turned past a station: {tuned}", at.get("watch", -99) > at.get("static", -99) + 10 and "howl" not in at and by.get("howl", -99) > -45 and off.get("static", -99) > -36 and off.get("watch", -99) < off["static"] - 20, tuned)
    g.edit("sound.blood", was, "for v in tune(kit.Tempo { a_minute: 120.0, bar: 4, began: 0.0 }) { out.push(v.clone()) }")
    # The lines of the page, and its second section from the bar at beat 16 on: 8 seconds, and it was heard from 7 to 11.
    play = "for v in tune(kit.Tempo { a_minute: 120.0, bar: 4, began: 0.0 }) { out.push(v.clone()) }"; began = g.do("game-state")["tick"] / 60 + 1
    song = f"kit.Tempo {{ a_minute: 120.0, bar: 4, began: {began:.1f} }}"
    g.edit("sound.blood", play, "for v in band(kit.Tune {}.goes_at(" + f"{began + 5.2:.1f}, 1, {song}, 4.0), {song})" + " { out.push(v.clone()) }"); g.swap(); g.do("step", 560); q = g.listen("lines", 420, "main")
    low, high = ([v for v in q["voices"] if v["what"] == w] for w in ("bass", "hat"))
    # Seven seconds are fourteen beats: every note that is written for them, once, and none besides. The number of a note has its beat in it.
    at = sorted((int(v["id"]) >> 10) / 960 for v in low); written = [8 * r + b for r in range(4) for b in (0, 1.5, 2, 3, 4, 5.5, 6, 7)]; written = [b for b in written if at and at[0] <= b <= at[-1]]
    hold(f"the lines of the page: {len(low)} notes of the bass, each that is written and once, and the beat comes with its bar: {len(high)} blows", at == written and len(low) >= 13 and len(high) >= 6 and q["findings"] == [], (q["findings"], at, written, high[:2]))
    g.edit("sound.blood", "for v in band(kit.Tune {}.goes_at(" + f"{began + 5.2:.1f}, 1, {song}, 4.0), {song})" + " { out.push(v.clone()) }", play)
    names = re.findall(r'kit\.made\("(\w+)"', code["noises"]); hold("six noises to take apart", names == ["click", "thud", "chime", "creak", "hiss", "hum"], names)
    g.edit("sound.blood", into, into + "".join(x + "\n" for x in code["noises"].splitlines()[1:-1])); g.edit("sound.blood", "for v in tune(kit.Tempo { a_minute: 120.0, bar: 4, began: 0.0 }) { out.push(v.clone()) }", 'let k = (now / 2.0).floor().to_u64(); if k % 7 < 6 { out.push(kit.voice(["click", "thud", "chime", "creak", "hiss", "hum"][k % 7], 9000 + k)) }')
    g.swap(); g.do("step", 60 * 14); q = g.listen("noises", 600, "main"); got = {v["what"]: v["level_db"] for v in q["voices"] if v["what"] in names}
    hold(f"each is heard: {', '.join(f'{k} {x:.0f} dB' for k, x in got.items())}", len(got) >= 5 and min(got.values()) > -40 and not [x for x in q["findings"] if "CLICK" in x.upper() and "NOT" not in x], (got, q["findings"], g.lines[:9]))


PLAYS = {"author": author, "race": race, "cave": cave, "beat": beat}


def main(a):
    if not PROGRAM.is_file(): print(f"RED: there is no {PROGRAM}: build it, or name one in DUNIYA_BIN"); return 2
    base = Path(tempfile.mkdtemp(prefix="duniya-heard-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    kept = Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else base / "kept"
    kept.mkdir(parents=True, exist_ok=True)
    extra_env = warm_cache(base)
    jobs = [(name, plays) for name, plays in PLAYS.items() if "--only" not in a or a[a.index("--only") + 1] == name]
    def run_one(item):
        name, plays = item
        with _lock: print(name, flush=True)
        g = Heard(name, base, kept, extra_env=extra_env)
        try: plays(g)
        except Stopped as e: hold(f"{name} was heard to its end", False, e)
        finally: g.ends()
    workers = max(1, min(len(jobs), int(os.environ.get("DUNIYA_WORKERS", "4"))))
    if workers <= 1:
        for item in jobs: run_one(item)
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            for _ in pool.map(run_one, jobs): pass
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    shutil.rmtree(base)
    print(f"GREEN: a race, a cave and a tune, each heard voice by voice and with no loudspeaker{f'; kept in {kept}' if '--keep' in a else ''}"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
