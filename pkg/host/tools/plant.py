#!/usr/bin/env python3
"""Plant one fault at a time in pkg/host and show that the named test catches it (AGENTS.md rule 3).

Run from the repository root:  python3 pkg/host/tools/plant.py [WORD]
With WORD, only the plants whose name contains it are run. Each plant edits one file under pkg/host/src, runs
`blood test pkg/host`, and puts the file back. A plant counts as caught only when the test it names is among the
failures AND the words given for it are in the source line of the assert that fired: a test that goes red for
another reason does not count. The script exits 1 if any fault survives, and leaves the tree as it found it.

No plant opens a window: the tests drive the loop with made-up events and a Gpu that has no chip, and ask the menu with no window there. Nothing makes a sound.
"""
import os, re, subprocess, sys

SRC = "pkg/host/src/"
ENV = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")

REPEAT = "a key that goes down is held and pressed once, however often the system repeats it"
TAP = "a key that goes down and up between two looks is in pressed and in released, and no longer held"
SETTLE = "settle forgets the changes and keeps what is held and where the pointer is"
POINTER = "the pointer's first place is no movement, and what it is told after that adds up"
BUTTON = "a mouse button has its bit while it is down, and going down and coming up are both kept"
CLOSE = "a request to close is never forgotten, and it and a new size are not counted as input"
SUMMARY = "a summary moves by keys held or tapped, lets opposites cancel, and puts each button on its bit"
ADDS_UP = "summaries add up to the whole way the pointer went, however slowly it goes"
BYTES = "a summary is eight bytes that give the same summary back, and other bytes are refused"
SAYS = "what the window says is what the input gets: every kind of event and every named key"
ASKS = "the loop asks for a scene a turn, numbers them from nothing, and counts what reached the window"
ENDS = "closing the window ends the loop, and so does the quit key, before another scene is asked for"
QUIT = "when the caller says quit the loop is over as asked, and that turn shows nothing"
SIZE = "a new size reaches the caller, and a window with no dots is shown nothing: the frame is skipped"
KEPT = "a frame that is kept is in the next frame's seen, whole and from the scene given, and in no frame after"
STAYS = "input reaches the caller and stays until the caller settles it"
COMMAND_Q = "Command-Q asks the program to quit once, and the window never hears of a Q"
DOCK = "the quit event of the Dock and of a log-out is taken with no error, and the program is asked to quit"
SAME_LOOP = "the deferred path has the same loop: numbered, sized, skipped with no dots, kept when asked, and over in the same three ways"
NOT_ITSELF = "the system is told not to end the program itself: the loop does"
MENU = "the menu has Hide, full screen and Quit, each with the key that every program of macOS has for it"

TIME = "the time a press came goes with the next event and no other, and a settle forgets it with the letters"
SCRIPT = "a script has keys, a pointer, letters and a second pad, and each reaches the frame as a window would tell it, once"

# (what the fault is, file, text to find, text to put, what must catch it, words the assert that fired must hold)
AXES = "a device's axes become those of the picture, whichever way it was turned"
OF_PAGE = "what a page says of its device is taken as it is meant"
HELD_FROM = "hands that are fingers anywhere in a list hold a phone from the first look on, and a shake alone is one of a device that says how it is held"

NOTHING = "a caller who shows nothing goes on, and that it is put away is told in one frame"

PLANTS = [
    ("put away: it is told in every frame from then on", "run.blood", "    l.frame.put_away = false\n", "", NOTHING, "told =="),
    ("put away: a script holds it as a key is held", "script.blood", "if since == 0 && now.away && now.looks > 0", "if now.away && now.looks > 0", NOTHING, "away =="),
    ("fingers: a device lying on its side is held upright", "glass.blood", "{ 1 => [0.0 - v[1], v[0], v[2]],", "{ 1 => v,", AXES, "[1] == -1.0"),
    ("fingers: a page's left edge is its lower one", "glass.blood", "left: dots_of(x[1]), bottom: dots_of(x[2])", "left: dots_of(x[2]), bottom: dots_of(x[1])", OF_PAGE, "f.edges == "),
    ("fingers: made-up ones hold a phone only while they are down", "script.blood", "    for p in s.parts { if !p.fingers.is_empty() { f.by_fingers = true } }\n", "    if !now.fingers.is_empty() { f.by_fingers = true }\n", HELD_FROM, "f.by_fingers && "),
    ("the time of one press is given to the next as well", "input.blood",
     "let ago = std.mem.take(mut i.ago)", "let ago = i.ago", TIME, "i.key_ages == "),
    ("letters stay after they were used", "input.blood", "    i.typed.clear()\n", "", TIME, "i.typed.is_empty()"),
    ("a script types its word again in every look", "script.blood", "    if since == 0 && now.looks > 0 {", "    if now.looks > 0 {", SCRIPT, "f.input.typed.is_empty()"),
    ("a script's second pad is the first one", "script.blood", "PadOne { id: i + 1, kind: i + 1, state }", "PadOne { id: 1, kind: 1, state }", SCRIPT, "f.pads[0].id != f.pads[1].id"),
    ("an input change dropped: a key that came up is no longer in pressed", "input.blood",
     "                i.held = without(i.held, key)\n", "                i.held = without(i.held, key)\n                i.pressed = without(i.pressed, key)\n",
     TAP, "assert i.pressed == [W]"),
    ("an input change dropped: a key coming up is not kept", "input.blood",
     "                if !has(i.released, key) { i.released.push(key) }\n", "",
     TAP, "assert i.released == [W]"),
    ("the system's repeats of a held key count as the key going down again", "input.blood",
     "                if has(i.held, key) { return }\n", "",
     REPEAT, "assert i.held == [W] && i.pressed == [W] && i.released.len() == 0"),
    ("settle lets go of the keys that are held", "input.blood",
     "    i.pressed = []\n    i.released = []\n", "    i.pressed = []\n    i.released = []\n    i.held = []\n",
     SETTLE, "assert i.held == [W]"),
    ("settle lets go of the mouse buttons that are held", "input.blood",
     "    i.buttons_pressed = 0\n    i.buttons_released = 0\n", "    i.buttons_pressed = 0\n    i.buttons_released = 0\n    i.buttons = 0\n",
     SETTLE, "assert i.buttons == Button.Left.bit()"),
    ("the pointer's first place counts as a jump from the corner", "input.blood",
     "            if i.pointer_known {\n", "            if true {\n",
     POINTER, "assert i.look_dx == 0.0 && i.look_dy == 0.0"),
    ("a mouse button coming up is not kept", "input.blood",
     "                i.buttons_released = i.buttons_released | bit\n", "",
     BUTTON, "assert i.buttons_released == 2"),
    ("a mouse button coming up lets go of every button", "input.blood",
     "                i.buttons = i.buttons & (7 - bit)\n", "                i.buttons = 0\n",
     BUTTON, "assert i.buttons == 4"),
    ("a new size is counted as input", "input.blood",
     "    if !(e is .CloseAsked) && !(e is .Resized { .. }) && !(e is .Ago(_)) { i.events += 1 }\n", "    if !(e is .CloseAsked) { i.events += 1 }\n",
     CLOSE, "assert i.close_asked && i.events == 0"),
    ("a summary drops a key that was tapped between two ticks", "input.blood",
     "pub fn Input.is_active(i: Input, key: Key) -> bool { has(i.held, key) || has(i.pressed, key) }", "pub fn Input.is_active(i: Input, key: Key) -> bool { has(i.held, key) }",
     SUMMARY, "assert first.move_y == 1"),
    ("a summary drops a click that began and ended between two ticks", "input.blood",
     "    s.buttons = (i.buttons | i.buttons_pressed).to_u16()\n", "    s.buttons = i.buttons.to_u16()\n",
     SUMMARY, "assert first.buttons == 1 | 8"),
    ("a summary does not settle: a tap is told again the next tick", "input.blood",
     "    i.settle()\n    s\n", "    s\n",
     SUMMARY, "assert second.move_x == 1 && second.move_y == 0"),
    ("a summary's bound keys start one bit too low, on the mouse's bits", "input.blood",
     "s.buttons = s.buttons | (8u16 << k.to_u16())", "s.buttons = s.buttons | (4u16 << k.to_u16())",
     SUMMARY, "assert first.buttons == 1 | 8"),
    ("a summary's look is rounded tick by tick, and the rest is lost", "input.blood",
     "            s.look_dx = clamp_i16(x - i.summed_x)\n", "            s.look_dx = clamp_i16(quarters(i.look_dx))\n",
     ADDS_UP, "assert gone_x == 4 * LOOK_PER_DOT"),
    ("a look too long for a tick wraps round instead of being cut", "input.blood",
     "fn clamp_i16(v: i64) -> i16 { std.num.max(std.num.min(v, 32767), -32768).to_i16() }", "@overflow(wrap)\nfn clamp_i16(v: i64) -> i16 { ((v + 32768) % 65536 - 32768).to_i16() }",
     ADDS_UP, "assert i.summary(map).look_dx == 32767"),
    ("a summary's bytes are read back with look dy from look dx's place", "input.blood",
     "    let dy = b[6].to_i32() | b[7].to_i32() << 8\n", "    let dy = b[4].to_i32() | b[5].to_i32() << 8\n",
     BYTES, "assert Summary.from_bytes(b) == .Some(s)"),
    ("a summary's buttons are written high byte first", "input.blood",
     "    out.push((s.buttons & 255).to_u8())\n    out.push((s.buttons >> 8).to_u8())\n", "    out.push((s.buttons >> 8).to_u8())\n    out.push((s.buttons & 255).to_u8())\n",
     BYTES, "assert b == [0u8, 2, 0x21, 0x84, 0xD4, 0x7E, 0x39, 0xB0]"),
    ("bytes that no summary makes are taken for one", "input.blood",
     "    if b.len() != SUMMARY_BYTES || b[0] > 2 || b[1] > 2 { return .None }\n", "    if b.len() != SUMMARY_BYTES || b[0] > 2 { return .None }\n",
     BYTES, "assert Summary.from_bytes([0u8, 9, 0, 0, 0, 0, 0, 0]) is .None"),
    ("a key the window says went down reaches the input as having come up", "window.blood",
     ".Key { key, pressed } => Event.Key { key: key_of(key), down: pressed },", ".Key { key, pressed } => Event.Key { key: key_of(key), down: !pressed },",
     SAYS, "assert event_of(.Key { key: .Char(87), pressed: true }) == down(W)"),
    ("the left and right arrows are swapped", "window.blood",
     "        .Left => .Left, .Right => .Right, .Up => .Up, .Down => .Down,\n", "        .Left => .Right, .Right => .Left, .Up => .Up, .Down => .Down,\n",
     SAYS, "for k in 0..theirs.len() { assert key_of(theirs[k]) == ours[k] }"),
    ("closing the window does not end the loop", "run.blood",
     "    if l.frame.input.close_asked { return .Some(.Closed) }\n", "",
     ENDS, "== .Some(Stopped.Closed)"),
    ("the quit key does not end the loop", "run.blood",
     "&& key == quit { l.quit_pressed = true }", "&& key == quit { l.quit_pressed = false }",
     ENDS, "== .Some(Stopped.QuitKey)"),
    ("the quit key coming up ends the loop too", "run.blood",
     "    if e is .Key { key, down } && down && l.quit_key", "    if e is .Key { key, down } && (down || !down) && l.quit_key",
     ENDS, "assert up_only.stopped() is .None"),
    ("frames are numbered from one", "run.blood",
     "Frame { number: 0, size, input: Input {}, seen: .None }", "Frame { number: 1, size, input: Input {}, seen: .None }",
     ASKS, "assert numbers == [0u64, 1, 2]"),
    ("a frame the window did not take is counted as shown", "run.blood",
     "l.missed = !shown; if shown { l.frames += 1 }", "l.missed = !shown; if shown || true { l.frames += 1 }",
     SIZE, "assert l.frames == 1"),
    ("a new size does not reach the caller", "run.blood",
     "    if e is .Resized { width, height } { l.frame.size = gfx.Size { width, height } }\n", "",
     SIZE, "assert seen == gfx.Size { width: 16, height: 6 }"),
    ("what the window was given is kept for every frame after, not only the next", "run.blood",
     "    l.frame.number += 1\n    l.frame.seen = .None\n", "    l.frame.number += 1\n",
     KEPT, "assert !still"),
    ("a frame asked to be kept is shown and not kept", "run.blood",
     "        .ShowAndKeep(scene) => l.keep(size,", "        .ShowAndKeep(scene) => l.keep(gfx.Size { width: 0, height: 0 },",
     KEPT, "assert bytes == SMALL.dots() * 4 && size == SMALL"),
    ("the loop settles the input itself: a frame that takes no tick loses the changes", "run.blood",
     "    l.frame.number += 1\n", "    l.frame.number += 1\n    l.frame.input.settle()\n",
     STAYS, "assert pressed && look == 3.0"),
    ("a picture that a window with no dots cannot show is counted", "run.blood",
     ".Show(f) => l.count(gfx.Frames.present(f, size)? is .Presented)", ".Show(f) => l.count(gfx.Frames.present(f, size)? is .Presented || true)",
     SAME_LOOP, "assert l.frames == 3 && l.skipped == 2"),
    ("a frame of the deferred path asked to be kept is not", "run.blood",
     "l.keep(size, gfx.Frames.present_and_read(f, size)?)", "l.keep(size, if gfx.Frames.present(f, size)? is .Skipped { gfx.Frames.present_and_read(f, size)? } else { .None })",
     SAME_LOOP, "assert kept == [0u64, 0, 1600 * 1000 * 4, 0, 0]"),
    ("Command-Q reaches the game as Q", "bgpu_window/appkit.blood",
     "        s.set(s.get(app, c\"mainMenu\"), c\"performKeyEquivalent:\", event)\n        return\n", "        s.set(s.get(app, c\"mainMenu\"), c\"performKeyEquivalent:\", event)\n",
     COMMAND_Q, "key_event(m, 10, c\"q\", 12, COMMAND)) == 0"),
    ("a key with Command is dropped and the menu never asked", "bgpu_window/appkit.blood",
     "        s.set(s.get(app, c\"mainMenu\"), c\"performKeyEquivalent:\", event)\n", "",
     COMMAND_Q, "assert m.next() == .Some(Event.CloseAsked)"),
    ("a key that comes up with Command is dropped too: it stays held", "bgpu_window/appkit.blood",
     "if events != 0 && kind == KEY_DOWN && s.get(event", "if events != 0 && (kind == KEY_DOWN || kind == KEY_UP) && s.get(event",
     COMMAND_Q, "key_event(m, 11, c\"q\", 12, COMMAND)) == 1"),
    ("one quit is told for ever", "app_menu.blood",
     "    m.set_note(m.delegate, 0)\n", "",
     COMMAND_Q, "assert m.next() is .None"),
    ("the quit event is left to AppKit, which gives up a log-out", "app_menu.blood",
     "m.selector(c\"quit:withReply:\"), CORE_EVENT, QUIT_EVENT)", "m.selector(c\"quit:withReply:\"), CORE_EVENT, QUIT_EVENT + 1)",
     DOCK, "assert "),
    ("being asked to quit leaves no note", "app_menu.blood",
     "AppMenu.found().set_note(delegate, delegate)", "AppMenu.found().set_note(delegate, 0)",
     NOT_ITSELF, "assert m.next() == .Some(Event.CloseAsked)"),
    ("Quit is on another key", "app_menu.blood",
     "c\"terminate:\", c\"q\", COMMAND)", "c\"terminate:\", c\"w\", COMMAND)",
     MENU, "isEqualToString:"),
    ("full screen has the key of a search", "app_menu.blood",
     "c\"f\", COMMAND | CONTROL)", "c\"f\", COMMAND)",
     MENU, "keyEquivalentModifierMask"),
]


# What a hand feels: the mixing is in pkg/felt, and a file there is written `felt/NAME`.
HOLDS = "a hum is there in the tick in which it is said, holds as long as it is said, and ends by itself"
SIDES = "each side has its own, and several at once add as squares do"
CEILING = "never over the ceiling, however much is said at once"
GRAINS = "grains at five speeds: one by one when slow, a hum when fast, finer still when faster"
BACK = "the knocks lie in the way: whoever goes back feels the same ones, also with disorder"
STOPS = "at a pause everything stops at once, and what goes on afterwards comes softly"
ONE_PATTERN = "a hum that changes sixty times a second for ten seconds is one pattern in each grip, and ends when it is said no more"
THREE = "knocks of one kind are made at most three times, however many there are"
WATCHED = "when no picture comes for half a second the pad falls silent, once, and the next picture has the hum again"
TRIGGER = "a trigger is told when its push changed and not before, by its own numbers; the lamp gets its colour back"
PLANTS += [
    ("hand: a hum that is said no more goes on", "felt/mix.blood", "let to = if h.said {", "let to = if h.said || true {", HOLDS, "ticks < 10"),
    ("hand: two hums add as they are", "felt/mix.blood", "    s.left += l * l\n", "    s.left += l * l * 1.3\n", SIDES, "0.5099"),
    ("hand: a knock does not ask what the hum leaves", "felt/mix.blood", "k.strength = std.f32.min(k.strength, core.maths.sqrt(std.f32.max(c * c - hum * hum, 0.0)))", "k.strength = std.f32.min(k.strength, c)", CEILING, "k.strength * k.strength"),
    ("hand: knocks never run together", "felt/mix.blood", "    share = share * share * (3.0 - 2.0 * share)\n", "    share = 0.0\n", GRAINS, "some"),
    ("hand: a knock lies elsewhere on the way back", "felt/mix.blood", "* chance(h.hum.name, k).to_f64())", "* chance(h.hum.name, k + if at < from { 1 } else { 0 }).to_f64())", BACK, "there.len() == back.len()"),
    ("hand: a pause forgets no row", "felt/mix.blood", "m.hums.clear(); m.rows.clear(); m.told.clear()", "m.hums.clear(); m.told.clear()", STOPS, "is_still()"),
    ("hand: a pattern is made anew at each change", "feels.blood", "        if l.player == 0 {\n            let pattern", "        if true {\n            let pattern", ONE_PATTERN, "createAdvancedPlayerWithPattern"),
    ("hand: the players of knocks are never let go", "feels.blood", "    for m in s.made { if m.place == place { let _ = g.get(m.player, c\"release\") } }\n", "", THREE, "release"),
    ("hand: connection before the start answers", "feels.blood", "answer_of(l.start) == BEGAN", "l.start != 0", "a late start admits neither a hum nor a knock until its own completion", "createAdvancedPlayer"),
    ("hand: connection after a failed start", "feels.blood", "answer_of(l.start) == BEGAN && !l.lost()", "answer_of(l.start) != 0", "a pad with one place, one that cannot shake and one whose engine died are no harm", "createAdvancedPlayer"),
    ("hand: connection after a stop", "feels.blood", "answer_of(l.stopped) != 0", "false", "stop and reset invalidate both kinds of player even after a successful start", "engine == 0"),
    ("hand: connection after a reset", "feels.blood", "answer_of(l.reset) != 0", "false", "stop and reset invalidate both kinds of player even after a successful start", "engine == 0"),
    ("hand: connection to both pads lost on unplug", "feels.blood", "f.all.retain { s => s.of != 0 }", "f.all.clear()", "unplug during a hum and a knock leaves the other pad running", "f.all.len()"),
    ("hand: connection leaks a hum player on unplug", "feels.blood", "    let _ = g.get(l.player, c\"release\")\n", "", "unplug during a hum and a knock leaves the other pad running", "many(a, \"release\")"),
    ("hand: nobody silences a pad whose picture stands", "watch.blood", "if l.for_ != LOOKS || now == 0 { return }", "return", WATCHED, "stopAtTime"),
    ("hand: a pad that was silenced stays so", "feels.blood", "for s in mut f.all { for i in 0..2u64 { s.grips[i].runs = false } } }", "for s in mut f.all { for i in 0..2u64 { s.grips[i].waits = 0 } } }", WATCHED, "begun + 2"),
    ("hand: a trigger is told in every picture", "feels.blood", "if s.push[1] != o.push_right {", "if s.push[1] != o.push_right || true {", TRIGGER, "setModeWeapon"),
]


def run(args):
    p = subprocess.run(args, env=ENV, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def failures(out):
    """Each failed test's name, with the text blood printed under it."""
    found, name, lines = {}, None, out.splitlines()
    for i, line in enumerate(lines):
        if re.match(r"(host|felt)\.", line) and " (depth" in line:
            name = line.split(" (depth")[0].split(".", 1)[1]
            if i + 1 < len(lines) and lines[i + 1].lstrip().startswith("fail "):
                found[name] = ""
            else:
                name = None
        elif name is not None:
            found[name] += line + "\n"
    return found


def fired(text):
    """The failure text of one test, with the source line of the assert that fired put after it."""
    m = re.search(r"\((pkg/(?:host|felt)/src/[a-z_/]+\.blood):(\d+)\)", text)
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
    for what, name, find, put, catcher, words in PLANTS:
        if only not in what:
            continue
        package, path = ("pkg/felt", "pkg/felt/src/" + name[5:]) if name.startswith("felt/") else ("pkg/host", SRC + name)
        clean = open(path).read()
        ran += 1
        if os.environ.get("PLANT_STALE") and clean.count(find) == 1:
            continue
        if clean.count(find) != 1:
            print(f"STALE  {what}: the text to change occurs {clean.count(find)} times in {name}")
            survived += 1
            continue
        try:
            open(path, "w").write(clean.replace(find, put))
            code, out = run(["blood", "test", package])
            failed = failures(out)
            at = {name: fired(text)[1] for name, text in failed.items()}
            refused = "definition(s) refused" in out or " refused=0" not in out or " skipped=0" not in out
            caught = catcher in failed and words in at[catcher] and not refused
            if caught:
                print(f"caught {what}\n       by: {catcher}  (failed in all: {len(failed)})\n       why: {at[catcher][:200]}")
            else:
                survived += 1
                print(f"SURVIVED {what}\n       expected: {catcher} with `{words}`\n       it failed at: {at.get(catcher) or 'nowhere'}\n       failed: {sorted(failed)}\n" + "\n".join("       | " + l[:300] for l in out.splitlines()[-6:]))
        finally:
            open(path, "w").write(clean)
        sys.stdout.flush()
    print(f"planted={ran} caught={ran - survived} survived={survived}")
    sys.exit(1 if survived else 0)


main()
