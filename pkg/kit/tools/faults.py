#!/usr/bin/env python3
"""What a receipt says is what is there: faults that builders of real games met, each played as they met it, in new games. No window, no sound.

  faults.py [--keep DIR] [--only light[,...]]
    --keep DIR   the games, answers and pictures stay there (else in a scratch folder that is removed when all held)
    --only       some of the parts, by name: light, heard, signs, post, lantern, asked, round, back, kept, told, screen, shown, long, tapes

The program is DUNIYA_BIN, or bin/duniya of this checkout. The parts need nothing of each other and run side by side. The last line is GREEN or RED.
Exit: 0 all held, 1 not, 2 it could not be begun."""
import concurrent.futures, json, shutil, struct, subprocess, sys, tempfile, threading, time, traceback, os, zlib
from pathlib import Path
from life import ENV, Half, red, says, sounds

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


def lantern(g):
    """A lamp to all sides throws shadows when its light file asks for it, and `look` says who has none, what shuts one in, and what cannot be asked."""
    if not MAC: return
    crate = '    all.push(kit.box(kit.at(-4.6, 0.6, 1.2), kit.at(0.4, 1.2, 1.2), kit.WOOD).named("crate"))\n'
    lid = "".join(f"    all.push(kit.box(kit.at({x}, {y}, {z}), kit.at({a}, {b}, {c}), DARK_IRON).air())\n" for x, y, z, a, b, c in (
        (-2.4, 1.92, 1.2, 0.3, 0.02, 0.3), (-2.4, 1.48, 1.2, 0.3, 0.02, 0.3), (-2.26, 1.7, 1.2, 0.02, 0.44, 0.3), (-2.4, 1.7, 1.34, 0.3, 0.44, 0.02), (-2.4, 1.7, 1.06, 0.3, 0.44, 0.02)))
    lamp = '        kit.Lamp { name: "post", at: kit.at(-2.4, 1.7, 1.2), colour: kit.rgb(30.0, 20.0, 9.0), reach: 9.0 }\n'
    g.edit("level.blood", lambda t: t.replace("    kit.Level {\n", crate + "    kit.Level {\n", 1))
    g.edit("light.blood", lambda t: t.replace("    lamps: [\n", "    lamps: [\n" + lamp))
    # The wall behind the crate, from beside it.
    view = "look --view from:-4.9,1.9,-1.6:at:-7.0,0.5,1.2"
    g.do("load"); through = g.do(view)
    g.edit("light.blood", lambda t: t.replace("reach: 9.0 }", "reach: 9.0, round_shadow: true }")); g.taken("kept"); behind = g.do(view)
    g.hold("the light goes through a crate until the light file says `round_shadow`, and then no more", mean(behind) < mean(through) - 8, (mean(through), mean(behind)))
    g.hold("and a lantern that hangs free is found no fault with", behind["lit"]["asks"] == [] and behind["lit"]["cut_short"] == [], behind["lit"])
    g.edit("light.blood", lambda t: t.replace("    look: NIGHT\n", "    look: NIGHT\n    lamp_maps: kit.LampMaps { many: 3 }\n")); g.taken("kept"); a = g.do(view)
    g.hold("a lantern for which there are too few maps is named, and that is no secret", len(a["lit"]["asks"]) == 1 and all(w in a["lit"]["asks"][0] for w in ("`post`", "there are 3", "lamp_maps")), a["lit"]["asks"])
    g.hold("and it shines through again", mean(a) > mean(behind) + 8, (mean(behind), mean(a)))
    g.edit("light.blood", lambda t: t.replace("LampMaps { many: 3 }", "LampMaps { dots: 512 }")); g.taken("kept"); a = g.do(view)
    g.hold("maps of another size take effect at once", a["lit"]["asks"] == [] and abs(mean(a) - mean(behind)) < 3, (mean(behind), mean(a), a["lit"]["asks"]))
    g.edit("level.blood", lambda t: t.replace("    kit.Level {\n", lid + "    kit.Level {\n", 1)); g.taken("restarted"); shut = g.do("look")
    g.hold("a lantern whose own frame shuts it in is told of, with what to do", len(shut["lit"]["cut_short"]) == 1 and '.with("post")' in shut["lit"]["cut_short"][0], shut["lit"]["cut_short"])
    g.edit("level.blood", lambda t: "".join(l.replace(".air()", '.air().with("post")') if "kit.box(kit.at(-2." in l else l for l in t.splitlines(True)))
    g.taken("restarted"); free = g.do("look")
    g.hold("a frame that is `.with` it lets all of it out", free["lit"]["cut_short"] == [] and mean(free) > mean(shut) + 2, (mean(shut), mean(free), free["lit"]["cut_short"]))
    g.edit("light.blood", lambda t: t.replace("round_shadow: true }", 'round_shadow: true, moves: .Carried { by: "player" } }')); g.taken("kept")
    g.do("step 30 --walk forward"); a = g.do("look"); f = g.do("film --ticks 30")
    g.hold("one in the player's hand is drawn as they walk", a["lit"]["asks"] == [] and f.get("frame_ms", 99) < 40, (a["lit"]["asks"], f.get("frame_ms")))
    g.edit("light.blood", lambda t: t.replace("round_shadow: true, moves", "round_shadow: true, to: .Some(kit.at(0.0, 0.0, 0.0)), moves"))
    s = g.do("swap"); g.hold("`round_shadow` for a cone is refused in words", s.get("how") == "refused" and "`shadow` is its word" in (s.get("why") or ""), s.get("why") or s)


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


def back(g):
    """Gone back to a tick, everybody stands as they stood there: in the middle of the same step, the player and who else is there, dot for dot."""
    if not MAC: return
    g.edit("level.blood", lambda t: t.replace("    kit.Level {\n", """    kit.Level {
        people: [kit.person("guard", kit.at(-3.6, 0.0, 1.0), 90.0)]
""", 1))
    g.edit("game.blood", lambda t: t.replace("/// All that this game remembers.", """const GUARD: kit.Hunter = kit.Hunter { round: [kit.at(-3.6, 0.0, 1.0), kit.at(2.0, 0.0, 1.0)], waits: 0.5, sees: 0.1, near: 0.1, hears: 0.0 }

/// All that this game remembers.""", 1).replace("    gate: f32 = 0.0,\n", "    gate: f32 = 0.0,\n    folk: kit.Folk = kit.Folk {},\n", 1).replace(AFTER, """fn after(mut g: State) needs { api.World } {
    g.folk.begin(LEVEL, g.torch)
    let _ = g.folk.hunts(LEVEL, "guard", GUARD)
}""", 1))
    n = iter(range(99))
    def seen():
        a = g.do("look"); f = g.at / f"seen-{next(n)}.png"; shutil.copy2(a["lit"]["full"], f); return a["hash"], f
    # Now and then a few dots of a look are not what they were, by some 17 of 255 at most, on a busy chip. A figure in another step is 187 off.
    def same(a, b): return a[0] == b[0] or max(abs(x - y) for x, y in zip(dots(a[1])[0], dots(b[1])[0])) < 40
    g.do("load"); g.do("step 130 --walk forward"); g.do("step 27 --walk right"); at_157 = seen(); g.do("step 23 --walk right"); at_180 = seen(); g.do("step 40 --walk left"); at_220 = seen(); g.do("step 60")
    g.do("rewind --to 180"); g.hold("where a snapshot was kept", same(seen(), at_180))
    g.do("rewind --to 157"); g.hold("and between two of them", same(seen(), at_157))
    g.do("step 63"); g.hold("and come forward again from there", same(seen(), at_220))
    g.do("move yard/player --to -2,1.2,3"); g.do("look"); g.do("rewind --to 220"); g.hold("and when an edit was taken back that no tick had taken", same(seen(), at_220))
    # Another way on from there: what was kept of the ticks after it is of no use any more.
    g.do("rewind --to 170"); g.do("step 90 --walk back"); other = seen(); g.do("step 20 --walk back"); g.do("rewind --to 260"); g.hold("and in another future", same(seen(), other) and not same(other, at_220))
    # What makes everything again from the first tick knows it too.
    g.do("step 2100"); g.do("rewind --to 100"); far = seen(); g.do("rewind --to 90"); g.do("step 10"); g.hold("and further back than any snapshot reaches", same(seen(), far))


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


def long(g):
    """A session whose tape is over 64 MB is there again in the next daemon, tick for tick, and its file is there whatever happens."""
    tape = g.at / ".duniya/sessions/main.tape"
    g.do("load"); g.do("step 60"); g.do("push yard/piece-25 --by 0,0.001,0"); was = g.do("step 1")["hash"]; g.end()
    # As long as one of some twenty hours: a push of nothing after the last thing an agent did, said two and a half million times.
    raw = tape.read_bytes(); at, n = raw.index(b"DUNTAPE"), 2500000
    ticks, edits = struct.unpack("<II", raw[at + 8:at + 16])
    g.hold("the tape is of 61 ticks and one push", (ticks, edits) == (61, 1), (ticks, edits))
    big = raw[:at + 12] + struct.pack("<I", 1 + n) + raw[at + 16:] + (raw[-29:-16] + bytes(16)) * n; tape.write_bytes(big)
    g.do("session-new b"); g.end()
    g.hold("a daemon that never came to use it leaves it as it was", tape.exists() and tape.read_bytes() == big, f"{tape.stat().st_size if tape.exists() else 0} bytes of {len(big)}")
    if not tape.exists(): tape.write_bytes(big)
    now = g.do("rewind --to 61")
    g.hold("the next daemon has made it again, to the same state", now.get("hash") == was, (now, was))
    g.do("tape-save tapes/long.tape"); played = g.do("tape-run tapes/long.tape --replace")
    g.hold("and a tape of that length is one that tape-run plays", played.get("hash") == was, (played, was))


def tapes(g):
    """No tape is written over by another: two saves under one name, two restarts to one image, two plays, and one that no daemon took."""
    def all_of(ticks): return [f for f in (g.at).rglob("*.tape") if struct.unpack("<I", f.read_bytes()[(b := f.read_bytes()).index(b"DUNTAPE") + 8:][:4])[0] == ticks]
    g.do("load"); g.do("step 11"); g.do("tape-save tapes/kept.tape"); g.do("step 1"); g.do("tape-save tapes/kept.tape")
    g.hold("the tape that was saved first is still there", len(all_of(11)) == 1, sorted(map(str, g.at.rglob("*.tape"))))
    level = (g.at / "game/src/level.blood").read_text(); wide = level.replace("    kit.Level {\n", '    all.push(kit.pillar(kit.at(-1.6, 0.0, 1.4), 0.05, 3.2, DARK_IRON))\n    kit.Level {\n', 1)
    for ticks, to in ((21, wide), (22, level), (23, wide), (24, level)):
        g.do("load --replace"); g.do(f"step {ticks}"); (g.at / "game/src/level.blood").write_text(to); g.taken("restarted")
    g.hold("what was played before each restart is still there", all(all_of(n) for n in (21, 22, 23, 24)), [len(all_of(n)) for n in (21, 22, 23, 24)])
    (g.at / "p.pad").write_text("31 left=0,1\n"); g.do("play --unseen p.pad"); first = (g.at / ".duniya/play/session.tape").read_bytes()
    (g.at / "p.pad").write_text("40 left=1,0\n"); g.do("play --unseen p.pad")
    g.hold("and the play before the last one", first in [f.read_bytes() for f in (g.at / ".duniya/play").glob("*.tape")] and first != (g.at / ".duniya/play/session.tape").read_bytes(), sorted(map(str, g.at.rglob("*.tape"))))
    # A file whose name is no session's: no daemon takes it, and none may take it away.
    g.end(); odd = g.at / ".duniya/sessions/Main copy.tape"; odd.write_bytes(b"somebody's own copy"); g.do("session-new b"); g.end()
    g.hold("a file that is no session's is left alone", odd.exists(), sorted(map(str, (g.at / ".duniya/sessions").iterdir())))
    # One that was dropped before anybody woke it was played by nobody here.
    main = g.at / ".duniya/sessions/main.tape"; whole = main.read_bytes(); (g.at / ".duniya/sessions/other.tape").write_bytes(whole)
    g.do("session-drop other"); g.end()
    g.hold("a session that was dropped asleep has its tape set aside", any(f.read_bytes() == whole and f.name.startswith("other") for f in g.at.rglob("*.tape")), sorted(map(str, g.at.rglob("*.tape"))))
    # A daemon that is killed, as one is whose game traps: what was played till shortly before is there.
    d = subprocess.Popen(["./duniya", "daemon", "--keep-ms", "200"], cwd=g.at, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        if g.do("status").get("running"): break
        time.sleep(0.1)
    g.do("load --replace"); g.do("step 77"); time.sleep(1.0); g.do("status"); time.sleep(0.6); d.kill(); d.wait()
    g.hold("a daemon that is killed has lost no more than its last half minute", g.do("rewind 0").get("tape_ticks") == 77, sorted(map(str, (g.at / ".duniya/sessions").iterdir())))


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



def shown(g):
    """What a game makes is seen: named by `list`, `show` and `look`, drawn from the swap on, no part of what is hashed, and a name that is not there is told at once."""
    game = '''
fn shown(g: State) -> Vec<kit.Shown> needs { api.World } {
    let k = g.gone.to_f32() / 60.0
    let out: Vec<kit.Shown> = [kit.shown("board", 7, kit.at(-1.6, 1.4 + k, 0.6)).turned(kit.at(0.0, 10.0, 0.0)).tinted(kit.rgb(1.0, 0.2, 0.1)).glows(1.0)]
    for i in 0u64..40 { out.push(kit.shown("spark", i, kit.at(-4.0 + 0.1 * i.to_f32(), 2.2, 1.0))) }
    out
}
'''
    forms = """        forms: [
            kit.box(kit.at(0.0, 0.0, 0.0), kit.at(1.6, 1.0, 0.1), kit.Stuff { colour: kit.rgb(0.0, 0.0, 0.0), glow: kit.rgb(3.0, 3.0, 3.0) }).named("board")
            kit.ball(kit.at(0.0, 0.0, 0.0), 0.05, kit.shining(kit.rgb(4.0, 3.0, 1.0))).named("spark")
        ]
"""
    g.edit("game.blood", lambda t: t.replace("    gate: f32 = 0.0,\n", "    gate: f32 = 0.0,\n    gone: u32 = 0,\n").replace("    g.say.begin()\n", "    g.say.begin()\n    g.gone += 1\n"))
    g.do("load"); plain = g.do("step 60"); a = g.do("look")
    g.edit("game.blood", lambda t: t + game)
    g.edit("level.blood", lambda t: t.replace("        halls: [", forms + "        halls: [", 1))
    g.edit("door.blood", lambda t: t.replace("    kit.draws<State>", "    kit.shows<State>(mut t) { g => shown(g) }\n    kit.draws<State>", 1))
    g.taken("kept"); b = g.do("look")
    g.hold("the swap names the new forms", all(w in json.dumps(g.first.get("took")) for w in ("board", "spark")), g.first.get("took"))
    if MAC: g.hold("what is shown is on the picture at once, in its tint", apart(a["lit"]["full"], b["lit"]["full"]) > 0.4, apart(a["lit"]["full"], b["lit"]["full"]))
    seen = json.dumps(b)
    g.hold("a look names what is shown, by form and number", "shown/board-7" in seen and "shown/spark-" in seen, b.get("things") or seen[:300])
    rows = {r["form"]: r for r in g.do("list").get("shown", [])}
    g.hold("list counts it by form", {k: v["there"] for k, v in rows.items()} == {"board": 1, "spark": 40}, rows)
    g.do("step 1"); s = g.do("show shown/board-7")
    g.hold("show says where one is and how fast it goes", abs(s["position"]["y"] - 2.417) < 0.01 and abs(s["velocity"]["y"] - 1.0) < 0.05, s)
    s = g.do("show shown/board-8", want="no_thing")
    g.hold("and of one that is not there what there is", "shown/board-7" in json.dumps(s), s)
    # A picture is no part of what happens.
    g.do("rewind --to 0"); again = g.do("step 60")
    g.hold("the world is the same with it and without", again.get("hash") == plain.get("hash"), (plain.get("hash"), again.get("hash")))
    # Wrong names. In the first list they are known before anything runs; later the step that met one says it.
    g.edit("game.blood", lambda t: t.replace('kit.shown("spark", i,', 'kit.shown(if g.gone > 70 { "sparc" } else { "spark" }, i,'))
    g.taken("kept"); s = g.do("step 5"); g.hold("nothing is wrong while the names are right", s.get("wrong") == [], s.get("wrong"))
    s = g.do("step 10"); g.hold("the step after which a form is not there says so, and what forms there are", all(w in json.dumps(s.get("wrong")) for w in ("sparc", "spark", "board")), s.get("wrong"))
    g.edit("game.blood", lambda t: t.replace("if g.gone > 70", "if true"))
    s = g.do("swap"); g.hold("a swap to a wrong name goes on, and its first line says what is wrong", s.get("how") == "kept" and "sparc" in json.dumps(s.get("wrong")) and "sparc" in s.get("line", ""), s)
    s = g.do("load --replace", want="game_refused"); g.hold("a load refuses it", "sparc" in json.dumps(s), s)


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


PARTS = [("light", light), ("heard", heard), ("signs", signs), ("post", post), ("lantern", lantern), ("asked", asked), ("round", round_), ("back", back), ("kept", kept), ("told", told), ("screen", screen), ("shown", shown), ("long", long), ("tapes", tapes)]


def main(a):
    base = Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else Path(tempfile.mkdtemp(prefix="duniya-faults-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    base.mkdir(parents=True, exist_ok=True)
    only = a[a.index("--only") + 1].split(",") if "--only" in a else [n for n, _ in PARTS]
    todo = [(n, f) for n, f in PARTS if n in only]
    for n, _ in todo:
        if (base / n).exists(): shutil.rmtree(base / n)
    workers = max(1, min(len(todo), int(os.environ.get("DUNIYA_WORKERS", "4"))))
    if workers <= 1:
        for n, f in todo: part(base, n, f)
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            for _ in pool.map(lambda item: part(base, item[0], item[1]), todo): pass
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    if "--keep" not in a: shutil.rmtree(base)
    print(f"GREEN: {', '.join(n for n, _ in todo)}: what the receipts say is what is there"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
