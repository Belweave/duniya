#!/usr/bin/env python3
"""Plant one fault at a time in pkg/text and show that the named test catches it.

Run from the repository root:  tools/turn.py python3 pkg/text/tools/plant.py [WORD]
The runner is pkg/cli/tools/planting.py. Exit 1 if a fault survives; the tree is left as it was.
"""
import os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cli", "tools"))
import planting

TICK = "a subtitle stands from its first tick to before its last, and nothing else says when"
MENU = "the pause menu opens, moves round, takes and closes, one press a step"
OVER = "planted: words that lie over each other, or under a plate, are found"
CUT = "planted: a line with no room, a word longer than its line and words off the picture are found"
FAINT = "planted: faint words are found, over the worst picture that could lie behind them"
LETTER = "planted: a letter that the face lacks, and words that are too small, are found"
BRIEF = "planted: lines that are gone before they are read, or talk over each other, are found"
QUIET = "a frame whose words have not changed asks for no memory"
FULL = "new words take the place of old ones, and a full atlas is emptied and filled anew"
SAME = "the same words give the same picture, byte for byte, and other words another"
CHIP = "the chip draws what the software painter draws, at 1280 by 720"
THINGS = "a thing that lies over the player, over what it is about, on another or outside the safe picture is named"
DIGITS = "a number that counts keeps its width, and letters stand further apart when asked"
TURNED = "words and plates that are turned lie over each other only where they do"
NOTHING = "what has no size leaves nothing in the picture"
EDGED = "an edge or a shadow of their own makes words readable with no plate, and one that lies off to a side does not"
LINES = "words break into lines no wider than their room, of even length when asked, and no more of them"

PLANTS = [
    ("a subtitle stands one tick too long", "story.blood", "tick < l.until }", "tick <= l.until }", "test", TICK),
    ("the press that opens the menu closes it", "pause.blood", "        return .Opened\n", "", "test", MENU),
    ("lines are not made even", "layout.blood", "if s.even && width", "if false && s.even && width", "test", LINES),
    ("the judge is blind to words over words", "check.blood", "for k in n + 1..c.marks.len()", "for k in c.marks.len()..c.marks.len()", "test", OVER),
    ("the judge is blind to a plate over words", "check.blood", "for i in m.last..c.items.len()", "for i in c.items.len()..c.items.len()", "test", OVER),
    ("the judge is blind to words with no room", "check.blood", "if m.at.h > room.h + 1.0", "if m.at.h > room.h + 100000.0", "test", CUT),
    ("the judge is blind to a broken word", "check.blood", "if l.broken { out", "if false && l.broken { out", "test", CUT),
    ("the judge is blind to words off the picture", "check.blood", "if !picture.holds(box)", "if false && !picture.holds(box)", "test", CUT),
    ("the judge asks for less contrast", "check.blood", "LEAST_CONTRAST: f32 = 4.5", "LEAST_CONTRAST: f32 = 1.5", "test", FAINT),
    ("a plate under some of the words counts for all", "check.blood", "        if p.under(m.at, m.way) {", "        if common.w > 0.0 {", "test", FAINT),
    ("a missing letter is not noted", "layout.blood", "if g == 0 && !missing", "if false && g == 0 && !missing", "test", LETTER),
    ("the judge is blind to small words", "check.blood", "if m.size < LEAST_DOTS", "if false && m.size < LEAST_DOTS", "test", LETTER),
    ("a line may go before it is read", "check.blood", "if has < needs", "if false && has < needs", "test", BRIEF),
    ("words are laid out anew in every frame", "canvas.blood", "if c.kept[i].key == key &&", "if false && c.kept[i].key == key &&", "test", QUIET),
    ("a full atlas stays full", "atlas.blood", "if a.full && a.kept", "if false && a.full && a.kept", "test", FULL),
    ("the picture hangs on the time of day", "paint.blood", "let c = unpack(packed)", "let c = unpack(packed ^ (std.perf.now_ns() / 100 % 8).to_u32())", "test", SAME),
    ("the shader takes the nearest texel", "shader.blood", "let f = b - floor(b);", "let f = round(b - floor(b));", "test", CHIP),
    ("the shader blends bytes and not light", "shader.blood", "vec4<f32>(light_of(c.rgb) * c.a, c.a)", "vec4<f32>(c.rgb * c.a, c.a)", "test", CHIP),
    ("the shader is a little softer with small letters", "shader.blood", "it.edge) * 1.6) * 0.25", "it.edge) * 1.4) * 0.25", "test", CHIP),
    ("the judge is blind to the player's figure", "check.blood", "if k > FIGURE_COVERED {", "if k > 9.0 {", "test", THINGS),
    ("the judge is blind to the player's head", "check.blood", "if head > HEAD_COVERED {", "if head > 9.0 {", "test", THINGS),
    ("the judge is blind to a thing that is hidden by its own mark", "check.blood", "if k > THING_COVERED {", "if k > 9.0 {", "test", THINGS),
    ("the judge is blind to what a phone hides", "check.blood", "if !c.safe.holds(box) {", "if false && !c.safe.holds(box) {", "test", THINGS),
    ("the judge is blind to two on one place", "check.blood", "for k in n + 1..c.groups.len()", "for k in c.groups.len()..c.groups.len()", "test", THINGS),
    ("a card that is meant to cover is a fault", "check.blood", "        if g.covers { continue }\n", "", "test", THINGS),
    ("a shadow off to a side counts for the letters", "check.blood", "lo + (light - lo) * m.around.a, hi + (light - hi) * m.around.a", "lo + (light - lo) * 0.0, hi + (light - hi) * 0.0", "test", EDGED),
    ("digits have the widths of the face", "layout.blood", "let level = s.digits &&", "let level = false && s.digits &&", "test", DIGITS),
    ("the judge takes what is turned for its upright box", "check.blood", "    px > r.x + 1.0 && py > r.y + 1.0 && px < r.right() - 1.0 && py < r.bottom() - 1.0", "    let _ = (px, py)\n    w.box(r).w > 0.0", "test", TURNED),
    ("a disc of no size leaves a speck", "canvas.blood", "if part <= 0.0 || r.w <= 0.0 { return }", "if part <= 0.0 { return }", "test", NOTHING),
    ("the shader cuts a tail that is wider than its plate", "shader.blood", "max(abs(it.texels.xy), select(vec2<f32>(0.0, it.texels.z), vec2<f32>(it.texels.z, 0.0), up))", "abs(it.texels.xy)", "test", CHIP),
]

planting.main("text", PLANTS)
