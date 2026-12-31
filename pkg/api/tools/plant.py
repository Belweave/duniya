#!/usr/bin/env python3
"""Plant one fault at a time in pkg/api and show that the named check catches it
(AGENTS.md rule 3).

Run from the repository root:  python3 pkg/api/tools/plant.py [WORD]
With WORD, only the plants whose description contains it are run. Each plant edits one file,
runs `blood test pkg/api` (or `blood check pkg/api` for a definition the derivers must
refuse), and puts the file back. A plant is caught when the test it names is among the
failures, or the compiler refuses with the words it names. The last line is
`planted=N caught=N survived=M`; exit 1 if any fault survived. The tree is left as it was
found either way.

The faults in the generated shapes (derive.blood) are the ones the brief calls "a generated
service shape that disagrees with its definition": the definition is the service, the shapes
are the layer an image provides and the function a host serves with.
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SRC = "pkg/api/src/"
ENV = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")

ARRIVES = "a call made through the generated layer arrives at the host as it was made, and its answer comes back"
WORD_FOR_WORD = "the shape is the definition, word for word"
EVERY_KIND = "every kind of number, signed ones and a struct in a struct cross and come back"
REFUSES = "a host refuses, by name, a missing entry, a missing service, another definition and another door"
OLDER = "bytes an older state type packed are restored into a newer one, mended and counted; unmended they are refused"
STOPS = "a system that may stop the tick answers its code; a host reads go, a game's code, not run, and a code that is no game's"
CARRIED = "a changed state type does not fit the box, reads the old state from text, and mends the new column"

# (what the fault is, file, text to find, text to put, "test" or "check", what must catch it)
SETS = "settings: what a text says is taken by the fields' names, what it does not say stays, and what is wrong in it costs nothing else"
SETS_NONE = "settings: what is no text of settings changes nothing, however it is broken, and one that is far too long is not looked at"

PLANTS = [
    ("one setting that is wrong costs all the others", "settings.blood", "is .None { all[i] = was; left += 1 }", "is .None { return .None }", "test", SETS),
    ("nobody is told that a setting was not taken", "settings.blood", "{ all[i] = was; left += 1 }", "{ all[i] = was }", "test", SETS),
    ("settings that are far too long are read", "settings.blood", "    if text.len() > SETTINGS_MOST { return .None }\n", "", "test", SETS_NONE),
    ("a game that says nothing of a second call has its first one's systems there too", "half.blood",
     "    fn after(g: Self) -> Vec<str> { [] }", "    fn after(g: Self) -> Vec<str> { Half.systems<Self>(g) }",
     "test", "a host runs a game through the door without naming its type"),
    # ---- the generated shapes against their definition
    ("the generated image side numbers the operations from the other end", "derive.blood",
     "            let number = u32_lit(mut b, i.to_u32())", "            let number = u32_lit(mut b, (ops.len() - 1 - i).to_u32())",
     "test", ARRIVES),
    ("the generated host side numbers the operations from the other end", "derive.blood",
     "std.meta.PatNode.Lit { lit: .U32 { value: i.to_u32() } }", "std.meta.PatNode.Lit { lit: .U32 { value: (ops.len() - 1 - i).to_u32() } }",
     "test", ARRIVES),
    ("the generated host side puts its result after the arguments, not from word 0", "derive.blood",
     "                served.push(std.meta.Step.Let { name: \"r\", ty: op.sig.return_type, value: call })\n                served.push(std.meta.Step.Do { expr: again })\n",
     "                served.push(std.meta.Step.Let { name: \"r\", ty: op.sig.return_type, value: call })\n",
     "test", ARRIVES),
    ("the generated image side leaves out an operation's last argument", "derive.blood",
     "            let steps: Vec<std.meta.Step> = []\n            for k in 0..op.sig.params.len() {", "            let steps: Vec<std.meta.Step> = []\n            for k in 0..op.sig.params.len() - (if op.sig.params.len() > 1 { 1 } else { 0 }) {",
     "test", ARRIVES),
    ("a derived struct takes its fields from the words in another order than it puts them", "derive.blood",
     "        let take_body = std.meta.quote_record(mut b, s.target, inits)", "        inits.reverse()\n        let take_body = std.meta.quote_record(mut b, s.target, inits)",
     "test", "the words of a struct are its fields in order"),
    ("the shape leaves the operations' names out", "derive.blood",
     "            text.push(\"${op.sig.name}(\")", "            text.push(\"(\")",
     "test", WORD_FOR_WORD),
    ("the shape leaves the result types out", "derive.blood",
     "            text.push(\")->${layout(s, op.sig.return_type, at, mut back)?}\")", "            let _ = layout(s, op.sig.return_type, at, mut back)?\n            text.push(\")\")",
     "test", WORD_FOR_WORD),
    ("the shape leaves a struct's field names out", "derive.blood",
     "                out.push(\"${fields[i].name}:${layout(s, fields[i].ty, at, mut words)?}\")", "                out.push(\"${layout(s, fields[i].ty, at, mut words)?}\")",
     "test", WORD_FOR_WORD),
    ("the shape's hash is the hash of the service's name alone", "derive.blood",
     "        let shape_hash = api.name_hash(text)", "        let shape_hash = api.name_hash(info.path)",
     "test", WORD_FOR_WORD),
    # ---- the wire
    ("a u32 crosses with only its low half", "wire.blood",
     "    fn take(mut w: Words) -> u32 { w.pull().to_u32() }", "    fn take(mut w: Words) -> u32 { (w.pull() & 0xFFFF).to_u32() }",
     "test", EVERY_KIND),
    ("an i64 crosses as its low half", "wire.blood",
     "    fn put(x: i64, mut w: Words) { w.push(x.to_u64()) }", "    fn put(x: i64, mut w: Words) { w.push(x.to_u64() & 0xFFFF_FFFF) }",
     "test", EVERY_KIND),
    ("true crosses as false", "wire.blood",
     "    fn take(mut w: Words) -> bool { w.pull() != 0 }", "    fn take(mut w: Words) -> bool { w.pull() > 1 }",
     "test", EVERY_KIND),
    ("the answer is read from where the arguments ended", "wire.blood",
     "    if t.fp == 0 || Up.call(t.fp, t.ctx, op, mut w) != SERVED { w = Words.new() }\n    w.rewind()", "    if t.fp == 0 || Up.call(t.fp, t.ctx, op, mut w) != SERVED { w = Words.new() }\n    w.at = 2",
     "test", ARRIVES),
    ("an operation the host refused leaves its arguments to be read as the answer", "wire.blood",
     "!= SERVED { w = Words.new() }", "!= SERVED { }",
     "test", "an operation the host does not know is refused and reads as zeros"),
    ("a word past the last is written", "wire.blood",
     "    if w.at < WORDS { w.w[w.at] = x }", "    w.w[w.at] = x",
     "test", "a word past the sixteenth is dropped and reads as zero, whatever position the other side sent"),
    ("an image finds a service under any shape", "wire.blood",
     "        if h.t[i].name == name && h.t[i].shape == shape { return h.t[i] }", "        if h.t[i].name == name { return h.t[i] }",
     "test", "an image finds a service by name and shape, and none under another shape"),
    ("a host hands over a ninth service", "wire.blood",
     "    if h.n >= SERVICES { return false }", "    if h.n > SERVICES { return false }",
     "test", "an image finds a service by name and shape, and none under another shape"),
    # ---- the door
    ("the host accepts an image built against another definition of a service", "door.blood",
     "                if have.hash != need.shape {", "                if false && have.hash != need.shape {",
     "test", REFUSES),
    ("the host accepts an image that lacks an entry it calls", "door.blood",
     "        if !card.entries.contains(want) {", "        if false && !card.entries.contains(want) {",
     "test", REFUSES),
    ("the host accepts an image that asks for a service it does not offer", "door.blood",
     "        if !found {", "        if false && !found {",
     "test", REFUSES),
    ("the host accepts a door of another version", "door.blood",
     "    if card.door != DOOR {", "    if false && card.door != DOOR {",
     "test", REFUSES),
    ("an image runs its entries without the table it asked for", "door.blood",
     "    t.what == CALL && here == t.slot && !t.missing", "    t.what == CALL && here == t.slot",
     "test", "a system reaches the host's service through the door, and only with the host's table"),
    ("the card leaves out the services the door wires", "door.blood",
     "FILLED BELOW", "FILLED BELOW",
     "test", "the card lists every entry in slot order, and the services the door wires"),
    ("a door takes its state and its argument in the other order", "door_tests.blood",
     "pub fn door_before(what: u32, slot: u32, state: u64, arg: u64, hands: api.Hands) -> u64 {", "pub fn door_before(what: u32, slot: u32, arg: u64, state: u64, hands: api.Hands) -> u64 {",
     "test", "a host runs a game through the door without naming its type"),
    ("a host's C function takes the operation for the context", "port_tests.blood",
     "    provide { api.Bodies.Kept(ctx) } { api.Bodies_serve(op, mut w) }", "    provide { api.Bodies.Kept(op.to_u64()) } { api.Bodies_serve(ctx.to_u32(), mut w) }",
     "test", ARRIVES),
    # ---- the game's half
    ("a state of any type is said to fit the box", "half.blood",
     "        t.answer(if seen is .Some(_) { 1 } else { 0 })", "        t.answer(1)",
     "test", CARRIED),
    ("a state read from text is not mended", "half.blood",
     "    Half.mend<G>(mut g)\n    std.hot.box_new(g)", "    std.hot.box_new(g)",
     "test", CARRIED),
    ("the mending step fills one row too few", "half.blood",
     "    while column.len() < rows { column.push(with.clone()) }", "    while column.len() + 1 < rows { column.push(with.clone()) }",
     "test", CARRIED),
    ("bad bytes replace the state", "half.blood",
     "    let g: G = try { std.json.decode<G>(std.text.from_utf8(bytes[PACK_HEAD..bytes.len()].to_vec())?)? } catch { _ => return NONE }\n", "    let old0 = std.hot.try_box_take<G>(state) ?? return NONE\n    let _ = old0\n    let g: G = try { std.json.decode<G>(std.text.from_utf8(bytes[PACK_HEAD..bytes.len()].to_vec())?)? } catch { _ => return NONE }\n",
     "test", "packed bytes bring the same state back, and bad bytes change nothing"),
    ("bytes an older state packed are restored without their rows being counted", "half.blood",
     "    if Half.rows<G>(g) != rows { return NONE }\n", "",
     "test", OLDER),
    ("bytes an older state packed are restored without mending", "half.blood",
     "    Half.mend<G>(mut g)\n    if Half.rows<G>(g) != rows", "    if Half.rows<G>(g) != rows",
     "test", OLDER),
    ("a game's stop code is read as go", "half.blood",
     "    if answer >= STOP_HOST.to_u64() { return STOP_BAD_CODE }\n    answer.to_u32()", "    if answer >= STOP_HOST.to_u64() { return STOP_BAD_CODE }\n    GO",
     "test", STOPS),
    ("a system that could not run is read as go", "half.blood",
     "    if answer == NONE { return STOP_NOT_RUN }", "    if answer == NONE { return GO }",
     "test", STOPS),
    ("a host's code answered by a game is passed on as the game's", "half.blood",
     "    if answer >= STOP_HOST.to_u64() { return STOP_BAD_CODE }\n", "    if answer > 0xFFFF_FFFF { return STOP_BAD_CODE }\n",
     "test", STOPS),
    ("text that is no state makes a fresh one", "half.blood",
     "catch { std.json.Bad { .. } => return NONE }\n    Half.mend<G>(mut g)", "catch { std.json.Bad { .. } => Half.fresh<G>(0) }\n    Half.mend<G>(mut g)",
     "test", "text that is not a state is refused"),
    ("the door's symbol is renamed in one place", "door.blood",
     "pub const SYMBOL: str = \"duniya_image\"", "pub const SYMBOL: str = \"duniya_door\"",
     "test", "the door's symbol is the one written in the contract"),
    # ---- what the derivers refuse at compile time
    ("a service operation that takes text", "port_tests.blood",
     "    fn flag(on: bool) -> bool\n}", "    fn flag(on: bool) -> bool\n    fn say(what: str)\n}",
     "check", "cannot cross the line"),
    ("a service operation that can fail", "port_tests.blood",
     "    fn flag(on: bool) -> bool\n}", "    fn flag(on: bool) -> bool\n    fn risky(n: u32) -> u32 fails { std.Malformed }\n}",
     "check", "an operation that can fail does not cross the line yet"),
    ("a service operation with a mut argument", "port_tests.blood",
     "    fn flag(on: bool) -> bool\n}", "    fn flag(on: bool) -> bool\n    fn bump(mut n: u32)\n}",
     "check", "an argument crosses the line as a copy"),
    ("a service operation that takes more words than a call carries", "port_tests.blood",
     "    fn flag(on: bool) -> bool\n}", "    fn flag(on: bool) -> bool\n    fn many(a: Nest, b: Nest, c: Nest, d: Nest) -> u32\n}",
     "check", "one call carries 16"),
    ("a struct with an array in it derives Flat", "port_tests.blood",
     "pub struct Pair { a: u8, b: i64 }", "pub struct Pair { a: u8, b: i64, c: [u8; 2] }",
     "check", "cannot cross the line"),
]


def fill(what, find, put):
    for i, p in enumerate(PLANTS):
        if p[0] == what:
            PLANTS[i] = p[:2] + (find, put) + p[4:]
            return
    raise SystemExit(f"no plant: {what}")


def run(args):
    p = subprocess.run(["blood"] + args, env=ENV, capture_output=True, text=True, cwd=ROOT)
    return p.returncode, p.stdout + p.stderr


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    survived = 0
    ran = 0
    for what, name, find, put, kind, catcher in PLANTS:
        if only not in what:
            continue
        path = os.path.join(ROOT, SRC + name)
        clean = open(path).read()
        ran += 1
        if clean.count(find) != 1:
            print(f"STALE  {what}: the text to change occurs {clean.count(find)} times in {name}")
            survived += 1
            continue
        try:
            open(path, "w").write(clean.replace(find, put))
            if kind == "check":
                code, out = run(["check", "pkg/api"])
                caught = code != 0 and catcher in out
                others = ""
            else:
                code, out = run(["test", "pkg/api"])
                lines = out.splitlines()
                failed = [l.split(" (depth")[0].replace("api_tests.", "").removeprefix("api.") for l, n in zip(lines, lines[1:]) if n.lstrip().startswith("fail ")]
                refused = re.search(r"refused=[1-9]", out) is not None
                caught = catcher in failed and not refused
                others = "" if not caught else f"  (also failed: {len(failed) - 1})"
            if caught:
                print(f"caught {what}\n       by {kind}: {catcher}{others}")
            else:
                survived += 1
                print(f"SURVIVED {what}\n       expected {kind}: {catcher}\n" + "\n".join("       | " + l for l in out.splitlines()[-12:]))
        finally:
            open(path, "w").write(clean)
    print(f"planted={ran} caught={ran - survived} survived={survived}")
    sys.exit(1 if survived else 0)


fill("the card leaves out the services the door wires",
     "    if t.what == CARD { t.needs.push(Need { name: name.clone(), shape }) }\n", "")
main()
