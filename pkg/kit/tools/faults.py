#!/usr/bin/env python3
"""What a receipt says is what is there: faults that builders of real games met, each played as they met it, in new games. No window, no sound.

  faults.py [--keep DIR] [--only light[,...]]
    --keep DIR   the games, answers and pictures stay there (else in a scratch folder that is removed when all held)
    --only       some of the parts, by name: light, heard, signs, post, asked, round, kept, told, screen

The program is DUNIYA_BIN, or bin/duniya of this checkout. The parts need nothing of each other and run side by side. The last line is GREEN or RED.
Exit: 0 all held, 1 not, 2 it could not be begun."""
import shutil, struct, sys, tempfile, threading, traceback, os, zlib
from pathlib import Path
from life import Half, red, says, sounds

MAC = sys.platform == "darwin"


def item(receipt, what): return next((t for t in receipt.get("took", []) if t["what"] == what), {"now": "NOTHING IS SAID OF IT", "said": ""})
def mean(look): return (look.get("lit") or {}).get("mean", 0.0)


def dots(file):
    """A picture's bytes, three to a dot, and how wide and high it is."""
    raw, at, data = Path(file).read_bytes(), 8, b""
    while at < len(raw):
        n, kind = struct.unpack(">I4s", raw[at:at + 8])
        if kind == b"IHDR": w, h, _, form = struct.unpack(">IIBB", raw[at + 8:at + 18])
        if kind == b"IDAT": data += raw[at + 8:at + 8 + n]
        at += n + 12
    data, step, before, out = zlib.decompress(data), {2: 3, 6: 4}[form], None, bytearray()
    for y in range(h):
        how, row = data[y * (w * step + 1)], bytearray(data[y * (w * step + 1) + 1:(y + 1) * (w * step + 1)])
        up = before or bytearray(len(row))
        for i in range(len(row)) if how else ():
            a, b, c = row[i - step] if i >= step else 0, up[i], up[i - step] if i >= step else 0
            p = a + b - c
            row[i] = (row[i] + (0, a, b, (a + b) // 2, min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2])[how]) & 255
        before = row
        out += row if step == 3 else b"".join(row[i:i + 3] for i in range(0, len(row), 4))
    return bytes(out), w, h
def apart(a, b):
    """How far two pictures are from each other, 0 to 255 in the mean; every seventh byte is asked."""
    a, b = dots(a)[0][::7], dots(b)[0][::7]
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a)


def signs(g):
    """A surface shader for everything leaves signs, lit pictures and windows as they are."""
    if not MAC: return
    board = """    kit.add(mut all, kit.sign(kit.at(-2.6, 1.9, -0.6), 1.5, 0.5, 190.0, "OPEN\\nALL NIGHT", kit.rgb(2.0, 0.3, 0.2), kit.rgb(0.0, 0.05, 0.12), ""))
    all.push(kit.face(kit.at(-1.0, 1.9, -0.6), 0.8, 0.8, kit.PLASTER).turned(kit.at(0.0, 190.0, 0.0)).shows(kit.painted(8, 8, true, { (x: f32, y: f32) -> kit.Colour => if ((x * 8.0).floor() + (y * 8.0).floor()) % 2.0 < 0.5 { kit.rgb(0.1, 0.9, 0.3) } else { kit.rgb(0.0, 0.0, 0.0) } })))
"""
    g.edit("level.blood", lambda t: t.replace("    kit.Level {\n", board + "    kit.Level {\n", 1))
    g.do("load"); a = g.do("look")
    same = 'const SAME: str = "fn surface_of(at: Place, was: Made) -> Made { return was; }"\n\n'
    g.edit("light.blood", lambda t: t.replace("pub const LIGHT: kit.Light = kit.Light {\n", same + 'pub const LIGHT: kit.Light = kit.Light {\n    shaders: [kit.surface_shader("same", SAME)]\n    everything: "same"\n'))
    g.taken("kept"); b = g.do("look")
    d = apart(a["lit"]["full"], b["lit"]["full"])
    g.hold("with a shader for everything that changes nothing the picture is the one it was", d < 1.0 and b["lit"]["asks"] == [], f"{d:.2f} of 255 apart; {a['lit']['full']} {b['lit']['full']} {b['lit']['asks']}")


def post(g):
    """A lamp on a post, straight down and with no shadow: past its own post, and `look` says what cuts another one off."""
    if not MAC: return
    g.edit("level.blood", lambda t: t.replace("    kit.Level {\n", '    all.push(kit.pillar(kit.at(-1.6, 0.0, 1.4), 0.05, 3.2, DARK_IRON).named("lamp-post"))\n    kit.Level {\n', 1))
    dark = g.do("load") and g.do("look")
    g.edit("light.blood", lambda t: t.replace("    lamps: [\n", '    lamps: [\n        kit.Lamp { name: "street", at: kit.at(-1.6, 3.4, 1.4), to: .Some(kit.at(-1.6, 0.0, 1.4)), colour: kit.rgb(60.0, 40.0, 18.0), wide: 130.0, reach: 9.0, shadow: false }\n'))
    g.taken("kept"); a = g.do("look"); said = a["lit"].get("cut_short", "NOTHING IS SAID")
    g.hold("a look says which lamp is cut off, by what and after how far", len(said) == 1 and all(w in said[0] for w in ("`street`", "`lamp-post`", "0.4 of 3.4 m")), said)
    g.edit("level.blood", lambda t: t.replace('.named("lamp-post")', '.named("lamp-post").with("street")'))
    g.taken("restarted"); b = g.do("look")
    g.hold("a lamp goes past the post that is `.with` it, and lights the ground", mean(b) > mean(dark) + 5, (mean(dark), mean(a), mean(b)))
    g.hold("and nothing is said to cut it off", b["lit"].get("cut_short") == [], b["lit"].get("cut_short"))


def light(g):
    """A changed light is drawn at once, for every tick, and every receipt says whose light a picture has."""
    lamp = '        kit.Lamp { name: "extra", at: kit.at(0.0, 4.5, 0.0), colour: kit.rgb(160.0, 150.0, 120.0), reach: 30.0, shadow: false }\n'
    g.do("load"); g.do("step 60 --walk forward"); g.do("tape-save tapes/old.tape")
    old = g.do("look")
    if MAC: g.do("film --ticks 30")
    g.edit("light.blood", lambda t: t.replace("    lamps: [\n", "    lamps: [\n" + lamp))
    s = g.do("look")
    g.hold("a look at an older light says that the sources are newer", s.get("light", {}).get("newer") is True, s.get("light"))
    g.taken("kept"); s = g.do("swap"); g.hold("a swap of what runs already says so of every item", s.get("took") and all(t["now"] == "same" for t in s["took"]), s.get("took"))
    s = g.first
    g.hold("the swap says that the light is new, and what of it", item(s, "light")["now"] == "new" and "`extra`" in item(s, "light")["said"], s.get("took"))
    g.hold("and that level, scenes, sounds and motion are as they were", all(item(s, w)["now"] == "same" for w in ("level", "scenes", "sounds", "motion", "keys", "shaders", "pictures")), s.get("took"))
    g.hold("its first line says it too, and is no bare ok", "light" in s.get("line", ""), s.get("line"))
    new = g.do("look")
    if MAC: g.hold("after a swap the new light is seen at once", mean(new) > mean(old) + 10, (mean(old), mean(new)))
    g.hold("and the look names the image whose light it is", new.get("light", {}).get("image") == s["image"] and new["light"]["newer"] is False, new.get("light"))
    if MAC:
        f = g.do("film --ticks 40"); g.hold("a film over the swap is made, and says whose light it has", f.get("light", {}).get("image") == s["image"], f)
        g.hold("the daemon lives after it", g.do("look").get("tick") == 60)
    # A tick from before the swap.
    r = g.do("rewind --to 30"); back = g.do("look")
    if MAC: g.hold("a tick from before the swap is drawn with the new light as well", mean(back) > mean(old) + 10, (mean(old), mean(back)))
    g.hold("rewind says whose light is drawn", r.get("light", {}).get("image") == s["image"], r)
    g.do("step 30")
    # The tape was made with the old light.
    g.do("session-new t"); r = g.do("tape-run tapes/old.tape --session t"); a = g.do("look --session t")
    g.hold("tape-run says that it draws with the light of the tape's image, and that the sources are newer", r.get("light", {}).get("image") == s["image_before"] and r["light"]["newer"] is True, r.get("light"))
    if MAC: g.hold("and that is what is drawn", abs(mean(a) - mean(old)) < 1.0, (mean(old), mean(a)))
    r2 = g.do("tape-run tapes/old.tape --session t --replace --light now"); a = g.do("look --session t")
    g.hold("with `--light now` it is that of the sources", r2.get("light", {}).get("image") == s["image"] and r2["light"]["newer"] is False and r2["hash"] == r["hash"], r2.get("light"))
    if MAC: g.hold("and the picture is as bright as the new light makes it", mean(a) > mean(old) + 10, (mean(old), mean(a)))
    # What else a light file has, taken with no new beginning.
    ink = 'const INK: str = "fn last_look(at: ShownAt, colour: vec3<f32>) -> vec3<f32> { return vec3<f32>(0.9, 0.1, 0.1); }"\n\n'
    g.edit("light.blood", lambda t: t.replace("pub const LIGHT: kit.Light = kit.Light {\n", ink + 'pub const LIGHT: kit.Light = kit.Light {\n    shaders: [kit.last_look("ink", INK)]\n').replace("    exposure: 1.5\n", "    exposure: 1.5\n    last_is: 1\n"))
    g.taken("kept"); red_one = g.do("look")
    g.hold("a new shader is taken and the world stays", item(g.first, "shaders")["now"] == "new" and red_one.get("tick") == 60, g.first.get("took"))
    if MAC: g.hold("and it is on the picture", abs(mean(red_one) - mean(new)) > 10 and red_one["lit"]["asks"] == [], (mean(new), red_one.get("lit")))
    # A light that does not fit the level is refused in words.
    g.edit("light.blood", lambda t: t.replace('name: "lantern"', 'name: "lamp-of-old"'))
    s = g.do("swap"); g.hold("a light that lacks a lamp which the level names is refused, and says which", s.get("how") == "refused" and "no lamp of that name" in (s.get("why") or ""), s.get("why") or s)


def heard(g):
    """A sound file that was written again is taken by a swap, and said."""
    sounds(g.at / "sounds")
    g.edit("level.blood", lambda t: t.replace("    kit.Level {\n", '    kit.Level {\n        sounds: [kit.sound("rain", "sounds/rain.wav").everywhere()]\n', 1))
    g.do("load"); g.do("step 120"); a = g.do("listen --ticks 60")
    shutil.copy(g.at / "sounds/whistle.wav", g.at / "sounds/rain.wav")
    g.taken("kept"); g.hold("a sound file written again is said to be new", item(g.first, "sounds")["now"] == "new" and "rain" in item(g.first, "sounds")["said"], g.first.get("took"))
    b = g.do("listen --ticks 60"); g.hold("and it is what is heard", abs(a.get("lufs", 0) - b.get("lufs", 0)) > 0.5, (a.get("lufs"), b.get("lufs")))


AFTER = "fn after(mut _g: State) needs { api.World } {}"


def asked(g):
    """What a light falls on is so of a piece in a wall, one flat on the ground and one that is only seen; one stands in a bush; and what is in a hand has no name."""
    g.edit("level.blood", lambda t: t.replace("    kit.Level {\n", """    all.push(kit.box(kit.at(-7.0, 1.4, -1.0), kit.at(0.2, 0.6, 0.6), kit.WOOD).named("plaque"))
    all.push(kit.box(kit.at(-4.0, 0.0, -1.0), kit.at(1.0, 0.04, 1.0), kit.PLANKS).air().named("mat"))
    all.push(kit.box(kit.at(-2.3, 1.0, -4.1), kit.at(1.6, 2.0, 1.6), kit.PLANKS).air().named("bush"))
    all.push(kit.box(kit.at(-9.0, 1.0, -1.0), kit.at(0.6, 0.6, 0.6), kit.WOOD).named("outside"))
    kit.Level {
""", 1))
    g.edit("light.blood", lambda t: t.replace("    lamps: [\n", '    lamps: [\n        kit.Lamp { name: "over", at: kit.at(-4.0, 3.0, 0.5), colour: kit.rgb(9.0, 7.0, 5.0), reach: 9.0, shadow: false }\n', 1))
    g.edit("game.blood", lambda t: t.replace("    gate: f32 = 0.0,\n", "    gate: f32 = 0.0,\n    lit: Vec<str> = [],\n", 1).replace(AFTER, """fn after(mut g: State) needs { api.World } {
    g.lit = []
    for name in ["plaque", "mat", "outside"] {
        if kit.lamp_shines_on(LEVEL, LIGHT, g.say, "over", name) { g.lit.push("lamp:$name") }
        if (kit.Torch { wide: 360.0 }).shines_on(LEVEL, name) { g.lit.push("torch:$name") }
    }
    if kit.stands_in(LEVEL, "bush") { g.lit.push("in the bush") }
}""", 1))
    g.do("load"); g.do("step 5"); said = [f["value"].strip('"') for f in g.do("game-state lit").get("fields", [])]
    g.hold("lamp and torch fall on the plaque in the wall and the mat on the ground, not on what is outside; and one stands in the bush", said == ["lamp:plaque", "torch:plaque", "lamp:mat", "torch:mat", "in the bush"], said)
    g.edit("light.blood", lambda t: t.replace("    lamps: [\n", '    lamps: [\n        kit.Lamp { name: "hand", at: kit.at(0.0, 0.0, 0.0), to: .Some(kit.at(0.0, -0.4, 1.0)), colour: kit.rgb(9.0, 7.0, 5.0) }.carried("player")\n', 1))
    g.edit("level.blood", lambda t: t.replace("    kit.Level {\n", '    all.push(kit.ball(kit.at(0.0, 0.0, 0.0), 0.05, kit.WOOD).air().with("hand").named("glass"))\n    kit.Level {\n', 1))
    s = g.do("swap"); g.hold("a named glass in the hand is refused, and the words say what to ask instead", s.get("how") == "refused" and "kit.lamp_now(LEVEL, LIGHT, g.say" in (s.get("why") or ""), s.get("why") or s)


def round_(g):
    """A guard whose round has a stop on a loft, and the lift to it stands up there for ever: the game is told, and he goes on."""
    g.edit("level.blood", lambda t: t.replace("    kit.Level {\n", """    all.push(kit.slab(kit.at(-7.0, 2.2, -8.0), kit.at(-3.4, 2.4, -6.3), kit.PLANKS))
    all.push(kit.slab(kit.at(-3.36, 0.02, -7.9), kit.at(-2.0, 0.14, -6.4), kit.IRON).named("lift").goes().rests().rests_by(kit.at(0.0, 2.26, 0.0)))
    kit.Level {
        people: [kit.person("guard", kit.at(-5.0, 0.0, 3.0), 90.0)]
""", 1))
    g.edit("game.blood", lambda t: t.replace("/// All that this game remembers.", """const GUARD: kit.Hunter = kit.Hunter { round: [kit.at(-5.5, 0.0, 3.5), kit.at(-6.0, 2.4, -7.2), kit.at(3.0, 0.0, 3.5)], waits: 1.0, sees: 0.5, near: 0.1, hears: 0.0 }

/// All that this game remembers.""", 1).replace("    gate: f32 = 0.0,\n", "    gate: f32 = 0.0,\n    folk: kit.Folk = kit.Folk {},\n    lift: f32 = 1.0,\n    down: bool = false,\n    stops: Vec<u32> = [],\n    want: str = \"\",\n", 1)
        .replace("    kit.slide(mut g.gate,", '    kit.slide(mut g.lift, LEVEL, "lift", !g.down, kit.at(0.0, 2.26, 0.0), 2.0)\n    kit.slide(mut g.gate,', 1).replace(AFTER, """fn after(mut g: State) needs { api.World } {
    g.folk.begin(LEVEL, g.torch)
    let _ = g.folk.hunts(LEVEL, "guard", GUARD)
    if g.folk.souls[0].hunting is .Some(h) { if g.stops.is_empty() || g.stops[g.stops.len() - 1] != h.round.stop { g.stops.push(h.round.stop) } }
    if g.folk.souls[0].way is .Some(w) { if w.trip is .NoWay { g.want = w.waits_for(LEVEL) } }
}""", 1))
    g.do("load"); g.do("step 3000")
    stops = [f["value"] for f in g.do("game-state stops").get("fields", [])]
    g.hold("he goes on to the next stops of his round", len(stops) >= 4 and stops[:4] == ["0", "1", "2", "0"], stops)
    want = g.do("game-state want").get("fields", [])
    g.hold("and the game reads that there was no way, and for want of what", "lift" in str(want), want)


def kept(g):
    """The tape of a session that this engine cannot play is there after the daemon ends, and the receipt says where."""
    tape = g.at / ".duniya/sessions/main.tape"
    g.do("load"); g.do("step 60"); g.end()
    # As a tape of another engine is to this one: whole, and of a form it does not know.
    old = bytearray(tape.read_bytes()); old[8] ^= 0x55; old = bytes(old); tape.write_bytes(old)
    g.do("load"); said = sorted((g.at / "answers").iterdir())[-1].read_text()
    g.hold("the first call says that the session could not be made again", "could NOT be made again" in said, said[-600:])
    g.end()
    there = [f for f in (g.at / ".duniya").rglob("*.tape") if f.read_bytes() == old]
    g.hold("its tape is there when that daemon has ended", bool(there), f"main.tape has {tape.stat().st_size if tape.exists() else 0} bytes and had {len(old)}")
    g.hold("and the receipt names the file", any(str(f) in said for f in there), said[-600:])


def told(g):
    """What a look says is of the picture that it saved: how bright it is, and what hides what. A shape of a game's own hides what it covers and not what the box round it does, and glass hides nothing."""
    if not MAC: return
    g.edit("level.blood", lambda t: t.replace("    kit.Level {\n", """    all.push(kit.mesh(kit.at(0.0, 0.0, 3.0), kit.Mesh { points: [kit.at(-4.0, 0.0, 0.0), kit.at(-3.7, 0.0, 0.0), kit.at(-4.0, 0.3, 0.0), kit.at(4.0, 4.4, 0.0), kit.at(3.7, 4.4, 0.0), kit.at(4.0, 4.1, 0.3)], corners: [0, 1, 2, 3, 4, 5] }, DARK_IRON).named("rack").air())
    all.push(kit.slab(kit.at(-1.4, 0.0, 4.5), kit.at(1.4, 2.8, 4.52), kit.GLASS).named("pane"))
    kit.Level {
""", 1))
    g.do("load"); g.do("step 30"); a = g.do("look"); r = a["report"]
    row = {t["name"].split("/")[-1]: t for t in r["things"]}
    g.hold("a gate seen through a rack and a pane of glass is seen", row["gate"]["state"] in ("seen", "partly-hidden") and not {"yard/rack", "yard/pane"} & {h["name"] for h in row["gate"]["hidden_by"]}, (row["gate"]["why"], row["gate"]["hidden_by"]))
    g.hold("and the pane is seen, though one sees through it", row["pane"]["state"] in ("seen", "partly-hidden"), row["pane"].get("why"))
    rgb = dots(a["lit"]["full"])[0]; n = len(rgb) // 3
    file = sum((rgb[i] * 54 + rgb[i + 1] * 183 + rgb[i + 2] * 19) // 256 for i in range(0, len(rgb), 21)) / len(range(0, len(rgb), 21))
    g.hold("the brightness in its report is that of the file", abs(r["luma_mean"] - file) < 1.5, (r["luma_mean"], round(file, 1), a["lit"]["mean"], a["lit"]["full"]))


def screen(g):
    """A picture of the screen's own that was written again is taken by a swap, said, and is what stands there."""
    if not MAC: return
    def card(r, gr, b):
        part = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        (g.at / "art").mkdir(exist_ok=True)
        (g.at / "art/card.png").write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", 64, 64, 8, 6, 0, 0, 0)) + part(b"IDAT", zlib.compress((b"\0" + bytes((r, gr, b, 255)) * 64) * 64)) + part(b"IEND", b""))
    def middle(look):
        rgb, w, h = dots(look["lit"]["full"]); at = (h // 2 * w + w // 2) * 3; return tuple(rgb[at:at + 3])
    card(220, 20, 20)
    g.edit("words.blood", lambda t: t.replace("pub const FILES: Vec<str> = []", 'pub const FILES: Vec<str> = ["art/card.png"]').replace("    let out = kit.Screen {}\n", '    let out = kit.Screen {}\n    out.marks.push(kit.on_screen("card", 0.5, 0.5, kit.picture("art/card.png", 300.0, kit.Tone { hex: 0xffffff })))\n'))
    g.do("load"); g.do("step 30"); a = middle(g.do("look")); card(20, 20, 220)
    g.taken("kept"); b = g.do("look")
    g.hold("the picture is said to be new", item(g.first, "screen")["now"] == "new" and "art/card.png" in item(g.first, "screen")["said"], g.first.get("took"))
    g.hold("it is what stands on the screen, and the world went on", a[0] > a[2] + 80 and middle(b)[2] > middle(b)[0] + 80 and b["tick"] == 30, (a, middle(b), b["tick"]))


class Yard(Half):
    first = {}
    def taken(self, how):
        self.first = self.do("swap")
        return self.hold(f"the swap is taken: {how}", self.first.get("how") == how, self.first.get("why") or self.first.get("line") or self.first)


def part(base, name, play):
    g = Yard(base, name)
    try: play(g)
    except Exception: g.hold(f"{name} went to its end", False, traceback.format_exc()[-300:])
    finally: g.end()
    with says: print(f"== {name}: {play.__doc__}", *g.lines, sep="\n", flush=True)


PARTS = [("light", light), ("heard", heard), ("signs", signs), ("post", post), ("asked", asked), ("round", round_), ("kept", kept), ("told", told), ("screen", screen)]


def main(a):
    base = Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else Path(tempfile.mkdtemp(prefix="duniya-faults-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    base.mkdir(parents=True, exist_ok=True)
    only = a[a.index("--only") + 1].split(",") if "--only" in a else [n for n, _ in PARTS]
    todo = [(n, f) for n, f in PARTS if n in only]
    for n, _ in todo:
        if (base / n).exists(): shutil.rmtree(base / n)
    runs = [threading.Thread(target=part, args=(base, n, f)) for n, f in todo]
    for t in runs: t.start()
    for t in runs: t.join()
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    if "--keep" not in a: shutil.rmtree(base)
    print(f"GREEN: {', '.join(n for n, _ in todo)}: what the receipts say is what is there"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
