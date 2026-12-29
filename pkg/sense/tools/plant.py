#!/usr/bin/env python3
"""Plant one fault at a time in pkg/sense and show that the named check catches it (AGENTS.md rule 3).

Run from the repository root:  python3 pkg/sense/tools/plant.py [WORD]
With WORD, only the plants whose name contains it are run. Each plant edits one file under pkg/sense/src, runs
`blood test pkg/sense` (or, for a fault in the try program, builds sense.try.main and runs it with one of its own
plants, which it must end RED on by the check named for that plant), and puts the file back. A plant counts as caught only when the test it names is among the
failures AND the words given for it are in that test's own failure text or in the source line of the assert that
fired: a test that goes red for another reason does not count.
The script exits 1 if any fault survives, and leaves the tree as it found it either way.

Three of the tests draw on the chip, off screen. No window is opened and nothing makes a sound.
"""
import os, re, shutil, subprocess, sys

SRC = "pkg/sense/src/"
ENV = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")

RAYS = "a ray enters a ball, a box and a capsule where the sums say, and misses beside them"
ENTERED = "a thing is entered where it stands and as it is turned, between near and far, and a ground from above only"
CAST = "a picture by rays holds each thing's number where it stands, its distance in metres, and nothing elsewhere"
TEXT = "a view's text reads back as the same view, and what is no view is not read"
FIT = "fit, above, front and side hold every thing in the picture with little to spare, whatever its shape"
WAYS = "the same things give the same camera; x runs right from above and from the front, z runs down from above and left from the side"
BEHIND = "behind a thing is behind and above it, looking the way it faces; it is found by name or by number, and by nothing else"
AGAIN = "the camera a report names takes the same look again, as text and as a camera"
OPEN = "a thing in the open is seen: its dots, its box, its middle and how far it is"
HIDDEN = "a thing behind a bigger one is hidden, and the report names what hides it, whichever is given first"
SLIVER = "a thing behind another but for a dot or two is hidden, and the report says where the dots are"
PARTLY = "a thing half behind another is partly hidden: how much is seen and what covers the rest; a sliver covered is not worth the word"
HIDERS = "things that hide one thing are named by how much they cover, three at most, and the rest are counted"
TOUCH = "things that touch do not hide one another: a crate on the ground is seen, and so is the ground"
OUTSIDE = "a thing outside the view is said to be outside, and on which side"
SMALL = "a thing too small for a dot is too small, with a dot or without: not hidden and not outside; one the picture lost is not drawn"
VERDICT = "the verdict is by numbers: black with the light out, empty with no thing seen, flat with one colour, ok for the room"
ROOM = "the room: every thing is accounted for, in the order given, and each view says what is hidden from it"
SCREEN = "the report reads as one screen of text, and says how many rows it left out"
JSON = "the report and a dot are plain data: they go to JSON and come back the same, and fit what a command may answer with"
DOT = "asking a dot says which thing is there, how far and what colour; sky is nothing and beyond the edge is off"
FONT = "every digit of the font is five by seven and its own shape"
MARKED = "the marked picture has a white box in a black one round each seen thing and its number readable beside it; elsewhere it is the picture"
APART = "numbers that would lie on one another are written apart, and every plate is on the picture and reads back"
STACK = "in a stack no number is written over another thing's middle, and a number that finds every place taken is moved down"
MOVING = "the view of what can move shows each such thing past the walls that hide it from fit, and is fit when nothing can"
INSIDE = "no camera of what can move stands inside a thing"
SHOWING = "a view that shows a hidden thing is named only when it does, and it is text a look reads"
REFUSED = "a look is refused by a code: two things with one number, the number of nothing, a picture of no dots, a place or a camera that is none"
BOX = "look through the test box: the report is of the picture the Gpu gave, by the chip the Gpu names, and its refusals come back as gpu"
WITHIN = "the tolerances: what is within them between a chip and the rays is no difference, and what is over them is said"
HELD = "the line held equal on every chip: each thing's state, partly hidden under seen, and what hides a hidden thing first"
CHIP = "the chip and the rays say the same of the room from six views, within the tolerances"
LIT = "on the chip the room is lit and varied, the coin is hidden by the wall, and with the light out the picture is black"
DEVICE = "one device, many looks: the same look again is the same picture, by the camera the report names, and after other looks"

# (what the fault is, file, text to find, text to put, "test" or "try", what must catch it, words its failure must hold)
# For "try" the catcher is the try program's own plant to run, and the words are what its last line must hold when
# the program is sound: the fault is caught when that line is no longer `try RED ... <words> ...` with exit 3.
DRAWN = "of a picture that was drawn with true shapes, a thing hides what its surface hides and not what the box round it does"
FIGURE = "a figure is as wide as it is drawn, and the ground at its feet is not its own"
PLANTS = [
    ("a drum has no ends for a ray", "rays.blood", "        first = std.f32.min(a, b)\n        last = std.f32.max(a, b)\n", "", "test", ENTERED, "is_at(enters(drum, lens, straight), 9.75)"),
    ("a ray is said to enter a ball at its far side", "rays.blood",
     "    let t = (0.0 - b - core.maths.sqrt(under)) / a\n    if t <= 0.0 { .None } else { .Some(t) }", "    let t = (0.0 - b + core.maths.sqrt(under)) / a\n    if t <= 0.0 { .None } else { .Some(t) }",
     "test", RAYS, "assert is_at(enters_ball(from, ahead, origin(), 1.0), 9.0)"),
    ("a box is as deep as it is wide to a ray", "rays.blood",
     "(from.z, step.z, half.z)]", "(from.z, step.z, half.x)]",
     "test", RAYS, "assert is_at(enters_box(from, ahead, half), 7.0)"),
    ("a capsule has no round ends", "rays.blood",
     "    for end in [half_height, 0.0 - half_height] {", "    for end in [half_height, 0.0 - half_height][0..0] {",
     "test", RAYS, "assert is_at(enters_capsule(gfx.v3(0.0, 10.0, 0.0), down, 0.5, 1.0), 8.5)"),
    ("a thing's turn is left out of the ray", "rays.blood",
     "            enters_box(back.turn(lens.eye.sub(s.position)), back.turn(step), half)", "            enters_box(lens.eye.sub(s.position), step, half)",
     "test", ENTERED, "assert is_at(enters(turned, lens, straight), 9.0)"),
    ("what is beyond far is still entered", "rays.blood",
     "    if t < lens.near || t > lens.far { .None } else { .Some(t) }", "    if t < lens.near { .None } else { .Some(t) }",
     "test", ENTERED, "assert enters(plain, short, straight) is .None"),
    ("a ground is entered from below as well", "rays.blood",
     "            if height <= 0.0 || fall >= 0.0 { return .None }", "            if fall == 0.0 || (0.0 - height) / fall <= 0.0 { return .None }",
     "test", ENTERED, "assert enters(ground, below, below.through(size, 100.0, 100.0)) is .None"),
    ("of two things on a ray the farther is kept", "rays.blood",
     "                if id != gfx.NOTHING && t >= nearest { continue }", "                if id != gfx.NOTHING && t <= nearest { continue }",
     "test", CAST, "assert one.id_at(100, 100) == .Some(1) && other.id_at(100, 100) == .Some(1)"),
    ("the rays' depth is along the ray, not ahead", "rays.blood",
     "                nearest = t\n", "                nearest = t * step.length()\n",
     "test", CHIP, "m ahead on the chip and"),

    ("`above` reads back as `front`", "thing.blood",
     '        "above" => return .Some(.Above),', '        "above" => return .Some(.Front),',
     "test", TEXT, "assert back.to_text() == text"),
    ("a camera's text leaves out how far it sees", "thing.blood",
     ":${number_text(c.near)}:${number_text(c.far)}\"", ":${number_text(c.near)}:${number_text(c.near * 2000.0)}\"",
     "test", TEXT, "if again is .Exact(c) { assert c == camera }"),
    ("any text after `from:` is a view", "thing.blood",
     '        if parts.len() != 4 || parts[2] != "at" { return .None }', '        if parts.len() < 3 { return .None }',
     "test", TEXT, "assert View.from_text(bad) is .None"),

    ("fit stands behind the things instead of in front", "frame.blood",
     "        .Fit => framed(things, gfx.v3(0.7, 0.5, 1.0).unit(), upright, size),", "        .Fit => framed(things, gfx.v3(0.7, 0.5, -1.0).unit(), upright, size),",
     "test", WAYS, "assert close(way.x, want.x, 0.0001) && close(way.y, want.y, 0.0001) && close(way.z, want.z, 0.0001)"),
    ("from above the picture is turned upside down", "frame.blood",
     "        .Above => framed(things, upright, gfx.v3(0.0, 0.0, -1.0), size),", "        .Above => framed(things, upright, gfx.v3(0.0, 0.0, 1.0), size),",
     "test", WAYS, "assert ax.x > a.x + 1.0 && close(ax.y, a.y, 0.01)"),
    ("side stands on the other side", "frame.blood",
     "        .Side => framed(things, gfx.v3(1.0, 0.0, 0.0), upright, size),", "        .Side => framed(things, gfx.v3(-1.0, 0.0, 0.0), upright, size),",
     "test", WAYS, "assert sz.x < s.x - 1.0 && close(sz.y, s.y, 0.01)"),
    ("the fitting views stand as far off as a ball round everything needs", "frame.blood",
     "        if holds(all, camera_from(middle, way, up, between, radius), size) { enough = between } else { too_near = between }", "        if between < 0.0 { enough = between } else { too_near = between }",
     "test", FIT, "dots to spare at the nearest edge"),
    ("the fitting views leave no room at the edges", "frame.blood",
     "    let spare = std.f32.min(w, h) * 0.04", "    let spare = std.f32.min(w, h) * -0.04",
     "test", FIT, "if t.state == \"outside\" || t.at_edge"),
    ("behind a thing is in front of it", "frame.blood",
     "            let eye = t.position.sub(way.scale(reach * 3.0 + 2.0)).add(gfx.v3(0.0, reach * 1.5 + 1.0, 0.0))", "            let eye = t.position.add(way.scale(reach * 3.0 + 2.0)).add(gfx.v3(0.0, reach * 1.5 + 1.0, 0.0))",
     "test", BEHIND, "assert by_name.eye.sub(walker).dot(forwards) < -1.0"),
    ("a thing is not found by its number", "frame.blood",
     '        if things[i].name == text || "#${things[i].number}" == text {', '        if things[i].name == text {',
     "test", BEHIND, "no_such_thing"),
    ("two things of one name: the last is taken", "frame.blood",
     '    if found > 1 { fail Error { code: "two_such_things"', '    if found > 99 { fail Error { code: "two_such_things"',
     "test", BEHIND, 'assert code_for(twins.clone(), .Behind { thing: "twin" }) == "two_such_things"'),
    ("a camera with no angle is taken", "frame.blood",
     "    if c.fov_y <= 0.001 || c.fov_y >= 3.1 || c.near <= 0.0 || c.far <= c.near {", "    if c.fov_y >= 3.1 || c.near <= 0.0 || c.far <= c.near {",
     "test", REFUSED, "fov_y: 0.0 })) == \"bad_view\""),
    ("a ball's outline is taken to be its middle", "frame.blood",
     "        let (x0, x1) = outline(c.x, c.z, r)\n", "        let (x0, x1) = outline(c.x, c.z, r * 0.5)\n",
     "test", OPEN, "assert t.would_dots == t.dots && t.covered_dots == 0 && t.share == 1.0"),

    ("a thing's box does not reach left", "report.blood",
     "                    left: std.num.min(t.left, x.to_u32())", "                    left: t.left",
     "test", OPEN, "assert t.left == 83 && t.right == 116 && t.top == 83 && t.bottom == 116"),
    ("the farthest dot is given as the nearest", "report.blood",
     "                    nearest: std.f32.min(t.nearest, ahead)", "                    nearest: std.f32.max(t.nearest, ahead)",
     "test", OPEN, "assert t.nearest >= 9.0 && t.nearest < 9.001"),
    ("the middle's column and row are changed about", "report.blood",
     "            middle_x: if on { t.sum_x.to_f32() / t.dots.to_f32() } else { 0.0 }", "            middle_x: if on { t.sum_y.to_f32() / t.dots.to_f32() } else { 0.0 }",
     "test", OPEN, "assert close(aside.middle_x, 134.2, 1.0) && close(aside.middle_y, 82.2, 1.0)"),
    ("how far a thing is, is measured from nowhere", "report.blood",
     "        let distance = s.position.sub(lens.eye).length()", "        let distance = s.position.length()",
     "test", OPEN, "assert close(t.distance, 10.0, 0.0001)"),
    ("a box at the edge is not said to be", "report.blood",
     "            at_edge: on && (t.left == 0 || t.top == 0 || t.right + 1 == size.width || t.bottom + 1 == size.height)", "            at_edge: false",
     "test", OPEN, "assert big.state == \"seen\" && big.at_edge && big.left == 0 && big.right == 199"),
    ("things that touch hide one another", "report.blood",
     "                    if picture.depth[y * w + x] < ahead - clear_of(ahead) {", "                    if picture.depth[y * w + x] < ahead + 0.05 {",
     "test", TOUCH, "assert under_sheet.dots < under_sheet.would_dots - 1000 && under_sheet.covered_dots == 0"),
    ("what is behind a thing is said to hide it", "report.blood",
     "                    if picture.depth[y * w + x] < ahead - clear_of(ahead) {", "                    if true {",
     "test", SMALL, "assert over.state == \"not-drawn\" && over.covered_dots == 0"),
    ("the one that covers least is named first", "report.blood",
     "if a.dots != b.dots { b.dots.cmp(a.dots) } else { a.number.cmp(b.number) }", "if a.dots != b.dots { a.dots.cmp(b.dots) } else { a.number.cmp(b.number) }",
     "test", HIDERS, "assert t.hidden_by[0].number == 11 && t.hidden_by[1].number == 14 && t.hidden_by[2].number == 12"),
    ("the hiders left out are not counted", "report.blood",
     "        let more = if by.len() > HIDDEN_BY_ROWS { (by.len() - HIDDEN_BY_ROWS).to_u32() } else { 0 }", "        let more: u32 = 0",
     "test", HIDERS, "assert t.hidden_by.len() == 3 && t.hidden_by_more == 2"),
    ("a single covered dot makes a thing partly hidden", "report.blood",
     "            if covered > PART_DOTS && covered * PART_SHARE > would {", "            if covered > 0 {",
     "test", PARTLY, "assert p.state == \"seen\" && p.covered_dots >= 9 && p.covered_dots <= 16"),
    ("a thing half covered is called seen", "report.blood",
     "            if covered > PART_DOTS && covered * PART_SHARE > would {", "            if covered * 2 > would * 3 {",
     "test", PARTLY, "assert t.state == \"partly-hidden\""),
    ("a thing with two dots in the open is called partly hidden", "report.blood",
     "        } else if t.dots < SMALL_DOTS && would > 0 && covered * 2 >= would {", "        } else if t.dots == 0 && would > 0 && covered * 2 >= would {",
     "test", SLIVER, "assert t.state == \"hidden\" && t.covered_dots + t.dots == t.would_dots && t.would_dots > 70"),
    ("a ground under a crate is called partly hidden", "report.blood",
     "        if t.dots > 0 && s.shape is .Ground {", "        if false {",
     "test", TOUCH, "assert g.state == \"seen\" && g.covered_dots > 0"),
    ("left and right are changed about for a thing outside", "report.blood",
     '    if r.right < 0.0 { words.push("left of") }', '    if r.right < 0.0 { words.push("right of") }',
     "test", OUTSIDE, "#1 left: outside:"),
    ("a thing beyond far is called too small", "report.blood",
     "        } else if t.dots == 0 && reach.beyond {", "        } else if false {",
     "test", OUTSIDE, "assert far.state == \"outside\" && far.why == \"farther ahead than the camera sees (20 m)\""),
    ("a thing of one dot is called seen", "report.blood",
     "pub const SMALL_DOTS: u64 = 4", "pub const SMALL_DOTS: u64 = 1",
     "test", SMALL, "assert m.state == \"too-small\" && m.dots == 1"),
    ("a thing the picture lost is called seen", "report.blood",
     "        } else if t.dots == 0 {\n            lost += 1", "        } else if false {\n            lost += 1",
     "test", SMALL, "assert l.state == \"not-drawn\""),
    ("a black picture is called lit", "report.blood",
     "        lit: looked.brightest >= 16,", "        lit: true,",
     "test", VERDICT, "assert black.verdict == \"black\" && !black.lit && black.luma_max < 16"),
    ("a black picture is called ok", "report.blood",
     'let verdict = if looked.brightest < 16 { "black" } else if', 'let verdict = if false { "black" } else if',
     "test", VERDICT, "assert black.verdict == \"black\" && !black.lit && black.luma_max < 16"),
    ("a picture with no thing on it is called ok", "report.blood",
     '} else if any == 0 { "empty" } else if', '} else if false { "empty" } else if',
     "test", VERDICT, "assert nothing.verdict == \"empty\""),
    ("a flat picture is called ok", "report.blood",
     '} else if !(looked.verdict() is .Ok) { "flat" } else { "ok" }', '} else { "ok" }',
     "test", VERDICT, "assert wall.verdict == \"flat\""),
    ("the rows carry other numbers than the things were given", "report.blood",
     "            number: s.number, name: things[i].name.clone(), state, why", "            number: s.number + 1, name: things[i].name.clone(), state, why",
     "test", ROOM, "assert numbers == [1u32, 2, 3, 4, 5, 6, 7, 8, 12]"),
    ("the text does not say that rows were left out", "report.blood",
     "    if r.things.len() > rows { out.push(", "    if r.things.len() > rows + 99 { out.push(",
     "test", SCREEN, "more rows left out: the JSON holds every thing"),
    ("the text lists every row whatever was asked", "report.blood",
     "    for k in 0..std.num.min(r.things.len(), rows) {\n        let t = r.things[k]", "    for k in 0..r.things.len() {\n        let t = r.things[k]",
     "test", SCREEN, "assert std.text.split(few, \"\\n\").len() == 13"),
    ("the report's camera is not the camera looked through", "report.blood",
     "camera: CameraUsed { eye: place(c.eye), target: place(c.target),", "camera: CameraUsed { eye: place(c.eye), target: place(c.eye.add(c.target).scale(0.5)),",
     "test", AGAIN, "assert third.hash == first.hash && third.things == first.things"),

    ("the comparison takes any number of dots for the same", "held.blood",
     "    let slack = std.num.max(12, most * 3 / 100)", "    let slack = std.num.max(12, most * 300 / 100)",
     "test", WITHIN, "assert differs(most, half).contains("),
    ("the comparison does not look at the state", "held.blood",
     "        if !either || std.num.max(c, r) - std.num.min(c, r) > slack {", "        if false {",
     "test", WITHIN, "assert differs(covered, crate).contains("),
    ("the comparison does not look at the box", "held.blood",
     "        if apart(chip.left, by_rays.left) || apart(chip.top, by_rays.top) || apart(chip.right, by_rays.right) || apart(chip.bottom, by_rays.bottom) {", "        if false {",
     "test", WITHIN, "assert differs(side, half) == \"\" && differs(sides, half).contains(\"has the box\")"),
    ("the comparison does not look at how far", "held.blood",
     "        if std.f32.abs(chip.nearest - by_rays.nearest) > 0.02 + by_rays.nearest * 0.01 {", "        if false {",
     "test", WITHIN, "assert differs(nearer, half) == \"\" && differs(much, half).contains(\"m ahead on the chip\")"),
    ("the held line tells seen from partly hidden", "held.blood",
     '${if t.state == "partly-hidden" { "seen" } else { t.state.clone() }}', '${t.state}',
     "test", HELD, "assert r.held() == "),
    ("the held line does not say what hides", "held.blood",
     '        if t.state == "hidden" && !t.hidden_by.is_empty() { out.push("<${t.hidden_by[0].number}") }', '',
     "test", HELD, "assert r.held() == "),

    ("the seven of the font has lost the left end of its bar", "mark.blood",
     "    31, 1, 2, 4, 8, 8, 8,", "    15, 1, 2, 4, 8, 8, 8,",
     "test", FONT, "for x in 0..5u32 { assert digit_dot(7, x, 0) }"),
    ("the font is read from the right", "mark.blood",
     ">> (DIGIT_WIDTH - 1 - x)) & 1 == 1", ">> x) & 1 == 1",
     "test", FONT, "for y in 1..7u32 { assert !digit_dot(7, 0, y) }"),
    ("a number is written last digit first", "mark.blood",
     "    for i in 0..back.len() { out.push(back[back.len() - 1 - i]) }", "    for i in 0..back.len() { out.push(back[i]) }",
     "test", MARKED, "assert read_plate(marked, size, p) == .Some(t.number)"),
    ("the white box is drawn on the thing's own edge", "mark.blood",
     "        ring(mut out, size, l - 1, u - 1, r + 1, d + 1, 255)", "        ring(mut out, size, l, u, r, d, 255)",
     "test", MARKED, "assert dot_grey(marked, size, t.left - 1, my) == 255"),
    ("no black box outside the white", "mark.blood",
     "        ring(mut out, size, l - 2, u - 2, r + 2, d + 2, 0)\n", "",
     "test", MARKED, "assert dot_grey(marked, size, t.left - 1, my) == 255 && dot_grey(marked, size, t.left - 2, my) == 0"),
    ("the digits are always small", "mark.blood",
     "pub fn mark_scale(size: gfx.Size) -> u32 { if size.height >= 300 && size.width >= 300 { 2 } else { 1 } }", "pub fn mark_scale(size: gfx.Size) -> u32 { if size.height >= 30000 && size.width >= 300 { 2 } else { 1 } }",
     "test", MARKED, "assert mark_scale(size) == (if size.height >= 300 { 2u32 } else { 1u32 })"),
    ("numbers are written on top of one another", "mark.blood",
     "                for earlier in out { if overlap(p, earlier) { clear = false } }\n                for other", "                for other",
     "test", APART, "assert plates[0].x == r.things[0].left && plates[1].x + plates[1].width == r.things[0].right + 1"),
    ("a number that finds no free place is written on an earlier one", "mark.blood",
     "            for earlier in out { if overlap(p, earlier) { clear = false } }\n            if clear { break }", "            if clear { break }",
     "test", STACK, "assert !overlap(all[i], all[j])"),
    ("a number is written over another thing's middle", "mark.blood",
     "                    if on_middle(p, other) || (strict && !round_it(other, t) && on_box(p, other)) { clear = false }", "                    if false { clear = false }",
     "test", STACK, "assert !on_middle(plates[i], r.things[j])"),

    ("the view of what can move takes the first way, whatever stands before it", "frame.blood",
     "        if worst >= CLEAR { break }", "        break",
     "test", MOVING, " is hidden: "),
    ("the view of what can move frames every thing", "frame.blood",
     "        let camera = framed(moving, way, upright, size)", "        let camera = framed(things, way, upright, size)",
     "test", MOVING, "assert near.eye.sub(near.target).length() < far.eye.sub(far.target).length() * 0.8"),
    ("with nothing that can move the view is not fit", "frame.blood",
     "    if moving.is_empty() { return framed(things, gfx.v3(0.7, 0.5, 1.0).unit(), upright, size) }", "    if moving.is_empty() { return framed(things, ways()[0], upright, size) }",
     "test", MOVING, "assert camera_of(yard(false), .Moving, size) == far"),
    ("the camera of what can move may stand inside a thing", "frame.blood",
     "        for s in all { if holds_place(s, camera.eye) { worst = 0.0 } }\n", "",
     "test", INSIDE, "assert !holds_place(all[1], camera.eye)"),
    ("a view is named that was not tried", "frame.blood",
     "            if share >= CLEAR && would >= SMALL_DOTS { return .Some(view) }", "            return .Some(view)",
     "test", SHOWING, "assert t.state == \"seen\" || t.state == \"partly-hidden\""),
    ("the view of what can move is named though it does not show the thing", "frame.blood",
     "            if share < CLEAR || would < SMALL_DOTS { every = false }", "            if false { every = false }",
     "test", SHOWING, "assert view_showing(sunk, [8], size) is .None"),
    ("a number runs off the right edge", "mark.blood",
     "    let x = std.num.min(t.left, size.width - width)", "    let x = t.left",
     "test", APART, "assert plate.width == 74 && plate.x == 400 - 74 && plate.y == c.top"),
    ("the marked picture is the plain one", "look.blood",
     "pub fn Seen.marked_png(s: Seen) -> Vec<u8> { gfx.png(s.marked(), s.picture.size) }", "pub fn Seen.marked_png(s: Seen) -> Vec<u8> { gfx.png(s.picture.colour, s.picture.size) }",
     "test", MARKED, "assert png[1] == 80 && png[2] == 78 && png[3] == 71 && png != seen.colour_png()"),

    ("two things with one number are looked at", "look.blood",
     "        if numbers.contains(t.number) { fail Error", "        if false { fail Error",
     "test", REFUSED, '== "same_number"'),
    ("the number of nothing is taken for a thing's", "look.blood",
     "        if t.number == gfx.NOTHING { fail Error", "        if false { fail Error",
     "test", REFUSED, '== "bad_number"'),
    ("a picture of no dots is asked of the renderer", "look.blood",
     "    if ask.size.width == 0 || ask.size.height == 0 || ask.size.width > MOST_DOTS || ask.size.height > MOST_DOTS {", "    if ask.size.width > MOST_DOTS || ask.size.height > MOST_DOTS {",
     "test", REFUSED, 'assert code_of(move ask) == "bad_size"'),
    ("a thing at no place is looked at", "look.blood",
     "        if !is_place(t.position) { fail Error", "        if false { fail Error",
     "test", REFUSED, '== "bad_thing"'),
    ("the renderer's refusal comes back under another code", "look.blood",
     'catch { gfx.GpuError { why } => fail Error { code: "gpu", why } }', 'catch { gfx.GpuError { why } => fail Error { code: "bad_view", why } }',
     "test", BOX, '.Err(e) => assert e.code == "gpu" && e.why.contains("4097")'),
    ("the things are drawn under other numbers than their own", "look.blood",
     "colour: t.colour, id: t.number })", "colour: t.colour, id: t.number + 1000 })",
     "test", BOX, "assert r.verdict == \"flat\" && r.lit && r.seen == 1"),
    ("the report names another chip than the Gpu's", "look.blood",
     "    Seen { report: read(ask.things, ask.view, camera, picture, gfx.Gpu.chip()), picture }", "    Seen { report: read(ask.things, ask.view, camera, picture, RAYS), picture }",
     "test", BOX, 'assert r.chip == "test box (no chip)"'),
    ("a dot off the picture is asked of the picture's bytes", "look.blood",
     '    if x >= size.width || y >= size.height { return Dot { x, y, what: "off"', '    if x >= size.width * 99 || y >= size.height * 99 { return Dot { x, y, what: "off"',
     "test", DOT, 'assert off.what == "off"'),
    ("a dot of sky is called a thing", "look.blood",
     '    if id == gfx.NOTHING { return Dot { x, y, what: "nothing"', '    if false { return Dot { x, y, what: "nothing"',
     "test", DOT, 'assert sky.what == "nothing"'),
    ("a dot's thing has no name", "look.blood",
     "    for t in s.report.things { if t.number == id { name = t.name.clone() } }", "    for t in s.report.things { if t.number == id + 1 { name = t.name.clone() } }",
     "test", DOT, 'assert dot.what == "thing" && dot.number == 7 && dot.name == "ball"'),

    ("the chip draws every thing a tenth of a metre from where it is", "look.blood",
     "position: t.position, rotation: t.rotation, colour: t.colour, id: t.number })", "position: t.position.add(gfx.v3(0.1, 0.0, 0.0)), rotation: t.rotation, colour: t.colour, id: t.number })",
     "test", CHIP, "on the chip and"),
    ("the chip is given no light", "look.blood",
     "    gfx.Scene { camera, sun: ask.light.sun, ambient: ask.light.ambient, sky: ask.light.sky, instances }", "    gfx.Scene { camera, sun: ask.light.sun, ambient: ask.light.ambient, sky: ask.light.sky, instances }.without_light()",
     "test", LIT, 'assert r.verdict == "ok" && r.lit && r.luma_spread > 10.0 && r.colours > 100'),
    ("the chip looks through another camera than the report names", "look.blood",
     "    let picture = try { gfx.render(scene_of(ask, camera), ask.size)? }", "    let picture = try { gfx.render(scene_of(ask, gfx.Camera { eye: camera.eye, target: camera.target, up: camera.up, fov_y: camera.fov_y * 1.05, near: camera.near, far: camera.far }), ask.size)? }",
     "test", CHIP, "on the chip and"),

    ("a hollow thing hides what the box round it hides", "report.blood",
     "if open && !things[i].clear { hollow += 1; continue }", "if false { continue }",
     "test", DRAWN, ""),
    ("glass hides what is behind it", "report.blood",
     "if things[i].clear || figures !=", "if figures !=",
     "test", DRAWN, ""),
    ("the ground at somebody's feet is theirs", "report.blood",
     "if figures && ids[at] != NO_THING { 0.0 - ROUND_A_THING }", "if false { 0.0 }",
     "test", FIGURE, ""),
    ("the try program ends green though a check failed", "../program/src/try.blood",
     "    let red = !failed.is_empty()", "    let red = false",
     "try", "no-light", "by=lit"),
    ("the try program's check of the light never fails", "../program/src/try.blood",
     '        if r.verdict == "black" { black.push(', '        if false { black.push(',
     "try", "no-light", "by=lit"),
    ("the try program's check against the rays never fails", "../program/src/try.blood",
     "        apart.push(sense.differences(r, s.by_rays))", "        apart.push(\"\")",
     "try", "ball-nudged", "by=chip-agrees-with-rays"),
    ("the try program looks again through the same camera whatever it is told", "../program/src/try.blood",
     "        let second = sense.look(ask_for(a, sense.camera_text(camera))?)?.report", "        let second = sense.look(ask_for(a, \"fit\")?)?.report",
     "try", "camera-nudged", "by=same-again"),
]

ON_CHIP = 3


def run(args):
    done = subprocess.run(args, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return done.returncode, done.stdout


def failures(out):
    """Each failed test's name, with the text blood printed under it."""
    found, name, lines = {}, None, out.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("sense.") and " (depth" in line:
            name = line.split(" (depth")[0][len("sense."):]
            if i + 1 < len(lines) and lines[i + 1].lstrip().startswith("fail "):
                found[name] = ""
            else:
                name = None
        elif name is not None:
            found[name] += line + "\n"
    return found


def fired(text):
    """The failure text of one test, with the source line of the assert that fired put after it."""
    m = re.search(r"\((pkg/sense/src/[a-z_]+\.blood):(\d+)\)", text)
    if not m:
        return text, ""
    lines = open(m.group(1)).read().split("\n")
    n = int(m.group(2))
    line = lines[n - 1].strip() if 0 < n <= len(lines) else ""
    return text + line + "\n", f"{os.path.basename(m.group(1))}:{n}: {line}"


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    survived = 0
    ran = 0
    scratch = "pkg/sense/out/plant"
    for what, name, find, put, kind, catcher, words in PLANTS:
        if only not in what:
            continue
        path = SRC + name
        clean = open(path).read()
        if clean.count(find) != 1:
            print(f"STALE  {what}: the text to change occurs {clean.count(find)} times in {name}")
            survived += 1
            ran += 1
            continue
        ran += 1
        failed = {}
        try:
            open(path, "w").write(clean.replace(find, put))
            if kind == "try":
                os.makedirs(scratch, exist_ok=True)
                code, out = run(["blood", "build", "sense.try.main", "--release", "-o", scratch + "/try"])
                built = code == 0
                if built:
                    code, out = run([scratch + "/try", "--out", scratch, "--plant", catcher])
                    out = out.strip() + f" [exit {code}]"
                last = out.splitlines()[-1] if out else ""
                # try.sh's own proof is "--plant NAME ends RED by the check named for it, exit 3": a program that
                # no longer does that is caught by it. A program that was not built proves nothing.
                caught = built and not (last.startswith("try RED") and words in last and last.endswith("[exit 3]"))
                why = last[:170]
                others = ""
            else:
                code, out = run(["blood", "test", "pkg/sense"])
                failed = failures(out)
                at = {name: fired(text)[1] for name, text in failed.items()}
                failed = {name: fired(text)[0] for name, text in failed.items()}
                refused = "definition(s) refused" in out or " refused=0" not in out or " skipped=0" not in out
                caught = catcher in failed and words in failed[catcher] and not refused
                why = ""
                if catcher in failed:
                    said = next((l.strip() for l in failed[catcher].splitlines() if words and words in l and "blood failure" not in l), "")
                    why = (at[catcher] or said)[:200]
                    if said and said not in why:
                        why += "\n            " + said[:200]
                others = f"  (failed in all: {len(failed)})"
            if caught:
                print(f"caught {what}\n       by {kind}: {catcher}{others}\n       why: {why}")
            else:
                survived += 1
                print(f"SURVIVED {what}\n       expected {kind}: {catcher} with `{words}`\n       it failed at: {why or 'nowhere'}\n       failed: {sorted(failed) if kind == 'test' else ''}\n" + "\n".join("       | " + l[:300] for l in out.splitlines()[-6:]))
        finally:
            open(path, "w").write(clean)
            shutil.rmtree(scratch, ignore_errors=True)
        sys.stdout.flush()
    print(f"planted={ran} caught={ran - survived} survived={survived}")
    sys.exit(1 if survived else 0)


main()
