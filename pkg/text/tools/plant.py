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
READ = "a subtitle, a prompt and the pause menu can be read at every size, in English and in French"
OVER = "planted: words that lie over each other, or under a plate, are found"
CUT = "planted: a line with no room, a word longer than its line and words off the picture are found"
FAINT = "planted: faint words are found, over the worst picture that could lie behind them"
LETTER = "planted: a letter that the face lacks, and words that are too small, are found"
BRIEF = "planted: lines that are gone before they are read, or talk over each other, are found"
QUIET = "a frame whose words have not changed asks for no memory"
FULL = "new words take the place of old ones, and a full atlas is emptied and filled anew"
SAME = "the same words give the same picture, byte for byte, and other words another"
CHIP = "the chip draws what the software painter draws, at 1280 by 720"
LINES = "words break into lines no wider than their room, of even length when asked, and no more of them"

PLANTS = [
    ("a subtitle stands one tick too long", "story.blood", "tick < l.until }", "tick <= l.until }", "test", TICK),
    ("the press that opens the menu closes it", "pause.blood", "        return .Opened\n", "", "test", MENU),
    ("the prompt stands where the subtitle does", "story.blood", "let foot = c.h * (1.0 - SUBTITLE_HIGH) - (MARGIN + 12.0) * u", "let foot = c.h - (MARGIN + 12.0) * u", "test", READ),
    ("the plate covers less", "story.blood", "b: 0.028, a: 0.9 }", "b: 0.028, a: 0.8 }", "test", READ),
    ("lines are not made even", "layout.blood", "if s.even && width", "if false && s.even && width", "test", LINES),
    ("the judge is blind to words over words", "check.blood", "for k in n + 1..c.marks.len()", "for k in c.marks.len()..c.marks.len()", "test", OVER),
    ("the judge is blind to a plate over words", "check.blood", "for i in m.last..c.items.len()", "for i in c.items.len()..c.items.len()", "test", OVER),
    ("the judge is blind to words with no room", "check.blood", "if m.at.h > room.h + 1.0", "if m.at.h > room.h + 100000.0", "test", CUT),
    ("the judge is blind to a broken word", "check.blood", "if l.broken { out", "if false && l.broken { out", "test", CUT),
    ("the judge is blind to words off the picture", "check.blood", "if !picture.holds(m.at)", "if false && !picture.holds(m.at)", "test", CUT),
    ("the judge asks for less contrast", "check.blood", "LEAST_CONTRAST: f32 = 4.5", "LEAST_CONTRAST: f32 = 1.5", "test", FAINT),
    ("a plate under some of the words counts for all", "check.blood", "        if r.holds(at) {", "        if common.w > 0.0 {", "test", FAINT),
    ("a missing letter is not noted", "layout.blood", "if g == 0 && !missing", "if false && g == 0 && !missing", "test", LETTER),
    ("the judge is blind to small words", "check.blood", "if m.size < LEAST_DOTS", "if false && m.size < LEAST_DOTS", "test", LETTER),
    ("a line may go before it is read", "check.blood", "if has < needs", "if false && has < needs", "test", BRIEF),
    ("words are laid out anew in every frame", "canvas.blood", "if c.kept[i].key == key &&", "if false && c.kept[i].key == key &&", "test", QUIET),
    ("a full atlas stays full", "atlas.blood", "if a.full && a.kept", "if false && a.full && a.kept", "test", FULL),
    ("the picture hangs on the time of day", "paint.blood", "let c = unpack(i.fill)", "let c = unpack(i.fill ^ (std.perf.now_ns() / 100 % 8).to_u32())", "test", SAME),
    ("the shader takes the nearest texel", "shader.blood", "let f = b - floor(b);", "let f = round(b - floor(b));", "test", CHIP),
    ("the shader blends bytes and not light", "shader.blood", "vec4<f32>(light_of(c.rgb) * c.a, c.a)", "vec4<f32>(c.rgb * c.a, c.a)", "test", CHIP),
    ("the shader is a little softer with small letters", "shader.blood", "it.reach) * 1.6) * 0.25", "it.reach) * 1.4) * 0.25", "test", CHIP),
]

planting.main("text", PLANTS)
