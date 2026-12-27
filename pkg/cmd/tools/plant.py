#!/usr/bin/env python3
"""Plant one fault at a time in pkg/cmd and show that the named check catches it (AGENTS.md rule 3).

Run from the repository root:  python3 pkg/cmd/tools/plant.py [WORD]
With WORD, only the plants whose name contains it are run. Each plant edits one file, runs
`blood test pkg/cmd` (or `blood check pkg/cmd` for a fault the compiler must refuse, or builds
and runs `cmd.selfcheck.main` for a fault the built program must report), and puts the file back. A plant passes when the check it names is among the failures. The script exits
1 if any fault survives, and leaves the tree as it found it either way.
"""
import os, subprocess, sys, tempfile

SRC = "pkg/cmd/src/"
ENV = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")
ENV["PATH"] = os.path.expanduser("~/.blood/bin") + ":" + ENV["PATH"]
SAID = "a registry for a caller that sends JSON says each line and each flag between backticks as that caller sends it"
SENT = "a receipt is said to a caller that sends JSON: its next steps can be sent, and what was given stays as it was"
MORE = "a receipt can say more than its command's definition does: a session, a page, a next of its own"
OBJECT = "an argument that is one JSON object is taken as the object or as its text, and its schema says both"

# (what the fault is, file, text to find, text to put, "test" or "check", what must catch it)
PLANTS = [
    ("JSON drops the first key it was sent", "settle.blood",
     "    let bag = cmd.Bag.new()\n    for i in 0..keys.len() {", "    let bag = cmd.Bag.new()\n    for i in 1..keys.len() {",
     "test", "words and JSON build the same struct from the same input"),
    ("the command line loses the point in a number", "settle.blood",
     "if is_number(word) { number(command, f, word)? }", "if is_number(word) { number(command, f, word.replace(\".\", \"\"))? }",
     "test", "the structs themselves are equal, field for field"),
    ("JSON values skip the shared check of kind and limits", "settle.blood",
     "hold(mut bag, s.name, f, json_value(s.name, f, values[i])?)?", "bag.set(f.name, json_value(s.name, f, values[i])?)",
     "test", "the same mistake has the same code on the command line and in JSON"),
    ("a flag without its value is reported as a missing argument", "settle.blood",
     "fail cmd.refusal(.MissingValue, \"${f.flag()} is the last word and has no value after it\", describe(s.name))", "fail cmd.refusal(.MissingArgument, \"${f.flag()} is the last word and has no value after it\", describe(s.name))",
     "test", "what only one surface can get wrong has its own code"),
    ("the parser answers --help by itself", "settle.blood",
     "            let inline = cut < body.len()\n", "            let inline = cut < body.len()\n            if head == \"help\" { continue }\n",
     "test", "flags nobody described are refused, not answered"),
    ("given echoes what the caller sent, not what the struct holds", "turn.blood",
     "t.given = cmd.Command.given<A>(a)", "t.given = t.bag.clone()",
     "test", "given echoes the defaults the caller did not send"),
    ("a blank reason passes for a reason", "receipt.blood",
     "if text.trim().is_empty() { blank.clone() } else { text.clone() }", "if false { blank.clone() } else { text.clone() }",
     "test", "not_checked is never empty by omission"),
    ("the JSON receipt drops the reason for an empty not_checked", "receipt.blood",
     "if done.not_checked.items.is_empty() {\n                out.push(\",\\\"all_checked_because\\\"", "if false {\n                out.push(\",\\\"all_checked_because\\\"",
     "test", "not_checked is never empty by omission"),
    ("code outside the package builds an empty Unchecked", "receipt_tests.blood",
     "    let none = cmd.Unchecked.nothing(\"the hash of the pack was compared\")", "    let none = cmd.Unchecked { items: [], because: \"\" }",
     "check", "privacy_violation"),
    ("code outside the package builds a Done without an Unchecked", "sample_tests.blood",
     "    cmd.Done.new(cmd.Unchecked.nothing(\"it never runs\"))", "    cmd.Done { changed: [], proof: [], result: \"\" }",
     "check", "privacy_violation"),
    ("the receipt renames took_us", "receipt.blood",
     "\"$notes\\\"took_us\\\":${s.took_us}", "\"$notes\\\"ms\\\":${s.took_us}",
     "test", "the JSON receipt has the envelope of the design, and parses"),
    ("the text receipt cuts rows without saying so", "receipt.blood",
     "    if total > TEXT_ROWS {", "    if total > 100 {",
     "test", "the text receipt is one screen and says what it left out"),
    ("an undeclared code leaves as it came", "turn.blood",
     "    for c in t.errors {\n        if c.code == refusal.code {", "    for c in t.errors {\n        if true {",
     "test", "a command can refuse only with a code its definition lists"),
    ("the schema reads <= as <", "spec.blood",
     "out.high_open = !closed", "out.high_open = closed",
     "test", "one line of source puts the range into the help, the schema, the guide and the refusal"),
    ("the schema leaves out a command's first argument", "surface.blood",
     "    for i in 0..s.fields.len() {\n        let f = s.fields[i]\n        if i > 0 { out.push(\",\") }", "    for i in 1..s.fields.len() {\n        let f = s.fields[i]\n        if i > 1 { out.push(\",\") }",
     "test", "every field of every command is on every surface, with its default"),
    ("the help shows a default that is not the struct's", "surface.blood",
     "        out.push(\"default: ${default_text(s, f)}\")", "        out.push(\"default: 1\")",
     "test", "every field of every command is on every surface, with its default"),
    ("the guide page drops when not to use a command", "surface.blood",
     "    out.push(\"not when: ${s.when_not}\\n\")\n", "",
     "test", "the guide page says what, when, when not, what next, and each argument"),
    ("the guide prints an example that is not the definition's", "surface.blood",
     "    out.push(\"\\nexample\\n  ${v.example}\\n\")", "    out.push(\"\\nexample\\n  ${v.example.replace(\"--\", \"-\")}\\n\")",
     "test", "the guide's example is run word for word"),
    ("a definition's example no longer fits its rule", "sample_tests.blood",
     "example: \"look --aov depth --scale 0.25\",", "example: \"look --aov depth --scale 2.5\",",
     "test", "the guide's example is run word for word"),
    ("a field is renamed and the example is left behind", "sample_tests.blood",
     "    aov: Aov = .Colour,", "    pass: Aov = .Colour,",
     "test", "the guide's example is run word for word"),
    ("the derive drops the function's needs row", "derive.blood",
     "    for d in sig.needs { paths.push(", "    for d in sig.needs { if true { continue }; paths.push(",
     "test", "the reach on every surface is the function's needs row, and the hints follow from it"),
    ("the reach comes out against the order of the names", "derive.blood",
     "    paths.sort()\n", "    paths.sort()\n    paths.reverse()\n",
     "test", "a command's reach is in name order on every machine, whatever order its needs row was written in"),
    ("every command is hinted read-only", "spec.blood",
     "        read_only: !writes,", "        read_only: true,",
     "test", "the reach on every surface is the function's needs row, and the hints follow from it"),
    ("describe --errors leaves out one of the package's codes", "receipt.blood",
     "for o in std.Variants.values<cmd.Own>()]", "for o in std.Variants.values<cmd.Own>() if !(o is .OutOfRange)]",
     "test", "describe --errors lists every code a caller can be sent"),
    ("the first command answers every call", "turn.blood",
     "    if t.outcome is .Some(_) || t.name != cmd.Command.header<A>().name { return false }", "    if t.outcome is .Some(_) { return false }",
     "test", "a thin front answers describe, call and plain words from the one registry"),
    ("a broken definition runs anyway", "turn.blood",
     "    if !spec.faults.is_empty() {\n        t.outcome", "    if false {\n        t.outcome",
     "test", "a definition that does not hold together is a fault, and does not run"),
    ("two low limits in one rule are read as a range", "spec.blood",
     "            if !out.low.is_empty() { return .None }\n", "",
     "test", "a rule is read as a range only when all of it is understood"),
    ("u8 takes 256", "value.blood",
     "        if n > 255 { .None } else { .Some(n.to_u8()) }", "        if n > 256 { .None } else { .Some(n.to_u8()) }",
     "test", "values keep the spelling and the limits of their types"),
    ("a proof handed to Done is dropped", "receipt.blood",
     "    d.proof.push(cmd.Proof { kind: kind.clone(), path: path.clone(), hash: hash.clone() })\n", "",
     "test", "the command's function is also the Blood API, with the struct's own defaults"),
    # the built program
    ("given echoes what the caller sent, in the built program", "turn.blood",
     "t.given = cmd.Command.given<A>(a)", "t.given = t.bag.clone()",
     "run", "exit 4"),
    ("a refinement rule is not held, in the built program", "selfcheck.blood",
     "pub type Share = f32 where self > 0.0 && self <= 1.0", "pub type Share = f32 where self > 0.0 && self <= 3.0",
     "run", "exit 5"),
    # what the derives refuse at compile time
    ("a command without when_not", "sample_tests.blood",
     "    when_not: \"a person is playing: use play\",\n", "",
     "check", "a command says `when_not`"),
    ("a command without a doc comment", "sample_tests.blood",
     "/// Advance the world by whole ticks.\n", "",
     "check", "a command has a doc comment saying what it does"),
    ("a command without an area", "sample_tests.blood",
     "@cmd.Command(area: .Run, undo: .Undoable,", "@cmd.Command(undo: .Undoable,",
     "check", "a command says its `area`"),
    ("an example that is another command's", "sample_tests.blood",
     "    example: \"step 3\")", "    example: \"walk 3\")",
     "check", "starts with the command's name, `step`"),
    ("a command function that returns a number", "sample_tests.blood",
     "pub fn show(a: Show) -> cmd.Done {", "pub fn show(a: Show) -> u64 {",
     "check", "a command's function returns cmd.Done"),
    ("a command function that fails with something that has no code", "sample_tests.blood",
     "pub fn look(a: Look) -> cmd.Done needs { Gpu } fails { cmd.Refusal } {", "pub fn look(a: Look) -> cmd.Done needs { Gpu } fails { cmd.Refusal, std.Malformed } {",
     "check", "a command fails only with cmd.Refusal"),
    ("a command's key written on a field", "sample_tests.blood",
     "    @cmd.Command(unit: \"ticks\", positional: true)", "    @cmd.Command(unit: \"ticks\", when: \"x\")",
     "check", "belongs on the command, not on a field"),
    ("a command whose needs row leaves out a service it uses", "sample_tests.blood",
     "pub fn step(a: Step) -> cmd.Did<Stepped> needs { World } {", "pub fn step(a: Step) -> cmd.Did<Stepped> {",
     "check", "World"),
    ("a registry whose needs row leaves out a command's service", "sample_tests.blood",
     "pub fn commands(mut t: cmd.Turn) needs { Gpu, World } {", "pub fn commands(mut t: cmd.Turn) needs { Gpu } {",
     "check", "World"),
    # ---- types with a text form of their own
    ("a hand-written type's text is echoed as nothing", "value.blood",
     "pub fn Value.from_text(text: str) -> cmd.Value { cmd.Value.Text { value: text.clone() } }", "pub fn Value.from_text(text: str) -> cmd.Value { cmd.Value.Null }",
     "test", "a type with a text form of its own is read by its own code on both surfaces"),
    ("a text its own type refuses is called a wrong type", "derive.blood",
     "fail cmd.refusal(.BadText,", "fail cmd.refusal(.WrongType,",
     "test", "a text its type does not take is refused with bad_text and the type's grammar"),
    ("the refusal of a text leaves out the type's grammar", "derive.blood",
     "which does not read as ${w.0}: write ${w.1}\"", "which does not read as ${w.0}\"",
     "test", "a text its type does not take is refused with bad_text and the type's grammar"),
    ("JSON hands a number to a type that is written as a string", "settle.blood",
     "        .Text | .Written { .. } | .Object => if !(v is .Text { .. }) { fail wrong(command, f, v.to_json()) },",
     "        .Text | .Object => if !(v is .Text { .. }) { fail wrong(command, f, v.to_json()) },\n        .Written { .. } => {},",
     "test", "a text its type does not take is refused with bad_text and the type's grammar"),
    # ---- lists
    ("a flag said again replaces the list", "settle.blood",
     "        bag.push_item(f.name, move v)", "        bag.set(f.name, cmd.Value.List { items: [v] })",
     "test", "a list is a flag said again on the command line and an array in JSON"),
    ("JSON takes one value for a list", "settle.blood",
     "            return .List { items: out }\n        }\n    }\n", "            return .List { items: out }\n        }\n        return .List { items: [json_one(command, f, v)?] }\n    }\n",
     "test", "a list is a flag said again on the command line and an array in JSON"),
    ("an item of a list skips the limits of its type", "settle.blood",
     "        for item in items { fit_one(command, f, f.element(), item)? }\n", "",
     "test", "a list is a flag said again on the command line and an array in JSON"),
    ("the command line cuts an item at its commas", "settle.blood",
     "    let v = word_value(command, f, word)?\n    if f.many() {\n        fit_one(command, f, f.element(), v)?\n        bag.push_item(f.name, move v)\n",
     "    let v = word_value(command, f, word)?\n    if f.many() {\n        for part in word.split(\",\") {\n            let item = word_value(command, f, part)?\n            fit_one(command, f, f.element(), item)?\n            bag.push_item(f.name, move item)\n        }\n",
     "test", "there is no comma form: a comma is part of the item"),
    ("an empty list is echoed as nothing", "value.blood",
     "        .List { items: [cmd.Arg.to_value<T>(x) for x in xs] }", "        if xs.is_empty() { return .Null }\n        .List { items: [cmd.Arg.to_value<T>(x) for x in xs] }",
     "test", "a list left out is its default, and given echoes it"),
    ("a list with too few items passes", "settle.blood",
     "if count < f.least || (f.most > 0 && count > f.most) {", "if f.most > 0 && count > f.most {",
     "test", "a list holds its least and most on both surfaces"),
    ("a list with too many items passes", "settle.blood",
     "if count < f.least || (f.most > 0 && count > f.most) {", "if count < f.least {",
     "test", "a list holds its least and most on both surfaces"),
    ("the lists of a call are not counted", "turn.blood",
     "    cmd.hold_counts(t.name, t.fields, t.given)?\n", "",
     "test", "a list holds its least and most on both surfaces"),
    ("a list that must hold an item may be left out", "derive.blood",
     "&& !(kind is .Many { .. } && least == 0)", "&& !(kind is .Many { .. })",
     "test", "a list holds its least and most on both surfaces"),
    ("the lists of an example are not counted", "turn.blood",
     "        cmd.hold_counts(spec.name, spec.fields, cmd.Command.given<A>(shown))?\n", "",
     "test", "a list declared wrongly is a fault of the definition"),
    ("a bare word after a list of bare words passes", "spec.blood",
     "            if list_positional {", "            if false {",
     "test", "a list declared wrongly is a fault of the definition"),
    ("a list of lists passes", "spec.blood",
     "        if f.element() is .Many { .. } | .Maybe { .. } {", "        if false {",
     "test", "a list declared wrongly is a fault of the definition"),
    ("a count on what is not a list passes", "spec.blood",
     "        if (f.least > 0 || f.most > 0) && !f.many() {", "        if false {",
     "test", "a list declared wrongly is a fault of the definition"),
    ("a least above the most passes", "spec.blood",
     "        if f.most > 0 && f.least > f.most {", "        if false {",
     "test", "a list declared wrongly is a fault of the definition"),
    ("the schema leaves out how many items a list takes", "surface.blood",
     "        if f.most > 0 { out.push(\",\\\"maxItems\\\":${f.most}\") }\n", "",
     "test", "a list and a written type are on the help, the schema and the guide"),
    ("the schema says nothing of what a list holds", "surface.blood",
     ",\\\"items\\\":{${value_schema(f.element(), false, .None)}}\")", "\")",
     "test", "a list and a written type are on the help, the schema and the guide"),
    ("the help leaves out the form of a written type", "surface.blood",
     "    if !grammar.is_empty() { out.push(\"form: $grammar\") }", "    if false { out.push(\"form: $grammar\") }",
     "test", "a list and a written type are on the help, the schema and the guide"),
    ("the schema leaves out the form of a written type", "surface.blood",
     "    if !grammar.is_empty() { about.push(\" Form: $grammar.\") }", "    if false { about.push(\" Form: $grammar.\") }",
     "test", "a list and a written type are on the help, the schema and the guide"),
    ("the usage shows a list as one value", "surface.blood",
     "        if f.many() && !f.positional { out.push(\"...\") }", "        if false { out.push(\"...\") }",
     "test", "a list and a written type are on the help, the schema and the guide"),
    ("a list with too many items passes, in the built program", "settle.blood",
     "if count < f.least || (f.most > 0 && count > f.most) {", "if count < f.least {",
     "run", "exit 6"),
    # ---- a result with a schema
    ("the receipt drops the typed answer", "receipt.blood",
     "    done.with_result(result)\n}", "    done\n}",
     "test", "the design's look runs its example word for word and answers with its typed result"),
    ("the listing forgets the type of the answer", "turn.blood",
     "    cmd.Spec { result: std.JsonSchema.json_schema<R>().encode(), ..cmd.spec_of<A>(needs) }", "    cmd.spec_of<A>(needs)",
     "test", "a command that names its result type shows the result's fields; one that does not says so"),
    ("the guide page leaves out the result", "surface.blood",
     "    out.push(\"\\n${s.result_text()}\")\n", "",
     "test", "a command that names its result type shows the result's fields; one that does not says so"),
    ("a command without a result type says nothing about its result", "surface.blood",
     "    if s.result.is_empty() { return \"result: not described\\n\" }", "    if s.result.is_empty() { return \"\" }",
     "test", "a command that names its result type shows the result's fields; one that does not says so"),
    ("describe --json leaves out the result", "surface.blood",
     "if s.result.is_empty() { \"null\" } else { s.result.clone() }", "if true { \"null\" } else { s.result.clone() }",
     "test", "a command that names its result type shows the result's fields; one that does not says so"),
    ("the receipt's schema leaves out the reason for an empty not_checked", "surface.blood",
     "    out.push(\",\\\"not_checked\\\":$texts_schema,\\\"all_checked_because\\\":$text\")", "    out.push(\",\\\"not_checked\\\":$texts_schema\")",
     "test", "the schema of a receipt describes the receipts the command sends"),
    ("the receipt's schema describes no refusal", "surface.blood",
     "    out.push(\",\\\"error\\\":{\\\"type\\\":\\\"object\\\"", "    out.push(\",\\\"refusal\\\":{\\\"type\\\":\\\"object\\\"",
     "test", "the schema of a receipt describes the receipts the command sends"),
    ("the receipt's schema requires what a refusal does not carry", "surface.blood",
     "    out.push(\",\\\"required\\\":[\\\"ok\\\",\\\"command\\\",", "    out.push(\",\\\"required\\\":[\\\"ok\\\",\\\"given\\\",\\\"command\\\",",
     "test", "the schema of a receipt describes the receipts the command sends"),
    ("the receipt's schema leaves out the command's result", "surface.blood",
     "    if !s.result.is_empty() { out.push(\",\\\"result\\\":${s.result}\") }", "    if false { out.push(\",\\\"result\\\":${s.result}\") }",
     "test", "the schema of a receipt describes the receipts the command sends"),
    ("every tool list carries an outputSchema, asked for or not", "surface.blood",
     "    for s in r.specs { parts.push(s.tool_json(reaches)?) }", "    for s in r.specs { parts.push(s.tool_json_with_output(reaches)?) }",
     "test", "an MCP tool gets an outputSchema only when the front asks for one"),
    ("the outputSchema is the result's schema, not the receipt's", "surface.blood",
     ",\\\"outputSchema\\\":${s.receipt_schema()}}\"", ",\\\"outputSchema\\\":${if s.result.is_empty() { \"{}\" } else { s.result.clone() }}}\"",
     "test", "an MCP tool gets an outputSchema only when the front asks for one"),
    # ---- describing without the layers
    ("the list that only describes forgets what a command needs", "turn.blood",
     "        t.specs.push(cmd.spec_of<A>(needs))\n    } else {\n        only_lists(", "        t.specs.push(cmd.spec_of<A>([]))\n    } else {\n        only_lists(",
     "test", "the commands are described without providing what they need"),
    ("the list that only describes forgets the type of an answer", "turn.blood",
     "        t.specs.push(cmd.spec_answering<A, R>(needs))\n    } else {\n        only_lists(", "        t.specs.push(cmd.spec_of<A>(needs))\n    } else {\n        only_lists(",
     "test", "the commands are described without providing what they need"),
    ("two lists that hold different commands pass as the same", "surface.blood",
     "        if !theirs.contains(s.name) {\n", "        if false {\n",
     "test", "the commands are described without providing what they need"),
    ("two lists in a different order pass as the same", "surface.blood",
     "    if out.is_empty() && ours != theirs {", "    if false {",
     "test", "the commands are described without providing what they need"),
    ("a call through the list that only describes is answered as unknown", "turn.blood",
     "    if t.outcome is .None && t.name == name {", "    if false {",
     "test", "a call through the list that only describes is refused, not run"),
    ("the list that only describes runs a command", "design_tests.blood",
     "pub fn listed(mut t: cmd.Turn) {\n    List_for_look(mut t)", "pub fn listed(mut t: cmd.Turn) {\n    Run_for_look(mut t)",
     "check", "Gpu"),
    ("a describing derive on a function that returns a number", "design_tests.blood",
     "pub fn full_example(a: FullExample) -> cmd.Done { cmd.Done.new(cmd.Unchecked.nothing(\"it never runs\")) }", "pub fn full_example(a: FullExample) -> u8 { 1 }",
     "check", "returns cmd.Done, or cmd.Did<R>"),
    ("a typed answer built without a Done", "design_tests.blood",
     "        .answer(Looked { picture: \"out/look/0412.png\", moments, width: (a.scale * 1920.0).to_u32() })\n}",
     "        .answer(Looked { picture: \"out/look/0412.png\", moments, width: (a.scale * 1920.0).to_u32() })\n}\n\npub fn forged() -> cmd.Did<Looked> { cmd.Did { result: Looked { picture: \"\", moments: 0, width: 0 } } }",
     "check", "privacy_violation"),
    # ---- what a front needs beyond one call
    ("a receipt read back loses its proof", "receipt.blood",
     "                done.proof.push(cmd.Proof { kind: json_text(p, \"kind\")", "                done.proof.push(cmd.Proof { kind: json_text(p, \"path\")",
     "test", "a receipt read back from its JSON says the same, as JSON and as text"),
    ("a line brings in a receipt with nothing unchecked and no reason", "receipt.blood",
     "    if items.is_empty() && because.is_empty() {", "    if false {",
     "test", "a receipt read back from its JSON says the same, as JSON and as text"),
    ("a whole number comes back from JSON as a fraction", "receipt.blood",
     "                .Some(size) => .Int { negative: negative && size != 0, size },", "                .Some(size) => .Num { value: size.to_f64() + 0.5 },",
     "test", "a receipt read back from its JSON says the same, as JSON and as text"),
    ("the front's note is left out of the text", "receipt.blood",
     "    for note in s.notes { out.push(\"note: $note\\n\") }\n", "",
     "test", "what the front has to say is a note on the receipt, and most receipts have none"),
    ("every receipt carries an empty list of notes", "receipt.blood",
     "    let notes = if s.notes.is_empty() { \"\" } else {", "    let notes = if false { \"\" } else {",
     "test", "what the front has to say is a note on the receipt, and most receipts have none"),
    ("a page is shown as a JSON string full of \\n", "receipt.blood",
     "    if raw.starts_with(\"\\\"\") {", "    if false {",
     "test", "a result that is one piece of text is shown as that text"),
    ("an option every command takes reaches no surface", "surface.blood",
     "            s.fields.push(cmd.Field { everywhere: true, ..f.clone() })", "            let _ = f.clone()",
     "test", "the options every command takes are on every surface, once defined"),
    ("an option every command takes is shown as the command's own", "surface.blood",
     "            s.fields.push(cmd.Field { everywhere: true, ..f.clone() })", "            s.fields.push(f.clone())",
     "test", "the options every command takes are on every surface, once defined"),
    ("a command's own argument hides an option every command takes", "surface.blood",
     "            if s.field(f.name) is .Some(_) {\n                s.faults.push(\"argument", "            if false {\n                s.faults.push(\"argument",
     "test", "the options every command takes are on every surface, once defined"),
    ("lift reads an option and leaves it in the call", "settle.blood",
     "                            hold(mut bag, command, f, json_value(command, f, values[i])?)?\n                            continue\n", "                            hold(mut bag, command, f, json_value(command, f, values[i])?)?\n",
     "test", "the options every command takes are taken off a call before the command sees it"),
    ("lift reads past the bare --", "settle.blood",
     "                if ours && w == \"--\" { ours = false }", "                if false { ours = false }",
     "test", "the options every command takes are taken off a call before the command sees it"),
    ("a choice that may be left out refuses null, its own default", "surface.blood",
     "        out.push(\",\\\"enum\\\":${if nullable {", "        out.push(\",\\\"enum\\\":${if false {",
     "test", "a choice that may be left out takes null in its schema, as its own default does"),
    ("every choice takes null", "surface.blood",
     "        out.push(\",\\\"enum\\\":${if nullable {", "        out.push(\",\\\"enum\\\":${if true {",
     "test", "a choice that may be left out takes null in its schema, as its own default does"),
    ("an option every command takes, last on the line with no value, is a missing argument", "settle.blood",
     "fail cmd.refusal(.MissingValue, \"${f.flag()} is the last word and has no value after it\", describe(command))", "fail cmd.refusal(.MissingArgument, \"${f.flag()} is the last word and has no value after it\", describe(command))",
     "test", "the options every command takes are taken off a call before the command sees it"),
    ("a meaning in `errors` holds a `;`", "sample_tests.blood",
     "busy (retry): the renderer is in the middle of a frame\")", "busy (retry): the renderer is busy; send it again\")",
     "check", "is not `code: meaning`"),
    # what a front adds to a receipt, and an argument that is one JSON object
    ("the session a front says is put after what the command was given", "receipt.blood",
     "            let first = cmd.Bag.new()\n            first.set(name, move value)\n            for i in 0..given.names.len() {\n                if given.names[i] != name { first.set(given.names[i], given.values[i].clone()) }\n            }",
     "            let first = cmd.Bag.new()\n            for i in 0..given.names.len() {\n                if given.names[i] != name { first.set(given.names[i], given.values[i].clone()) }\n            }\n            first.set(name, move value)",
     "test", MORE),
    ("the text form shows the result's JSON and not its page", "receipt.blood",
     "            if !done.page.is_empty() {\n                out.push(\"result:", "            if false {\n                out.push(\"result:",
     "test", MORE),
    ("an answer's own next is not said", "turn.blood",
     "    let next = if done.next.is_empty() { t.next.clone() } else { done.next.clone() }", "    let next = t.next.clone()",
     "test", MORE),
    ("7 microseconds are written as 0.7 ms", "receipt.blood",
     "priv fn thousandth(n: u64) -> str { if n < 10 { \"00$n\" } else if n < 100 { \"0$n\" } else { \"$n\" } }", "priv fn thousandth(n: u64) -> str { \"$n\" }",
     "test", "what the front has to say is a note on the receipt, and most receipts have none"),
    ("an object sent for an object argument is refused", "settle.blood",
     "        .Object { .. } => if f.element() is .Object { .Text { value: v.encode() } } else { fail wrong(command, f, v.encode()) },", "        .Object { .. } => fail wrong(command, f, v.encode()),",
     "test", OBJECT),
    ("an object is taken where plain text is asked for", "settle.blood",
     "        .Object { .. } => if f.element() is .Object { .Text { value: v.encode() } } else { fail wrong(command, f, v.encode()) },", "        .Object { .. } => .Text { value: v.encode() },",
     "test", OBJECT),
    ("the schema of an object argument says text only", "surface.blood",
     "    let out = if kind is .Object {", "    let out = if false {",
     "test", OBJECT),
    ("a code in `errors` with a space in it", "sample_tests.blood",
     "    errors: \"no_camera: no camera has that name;", "    errors: \"no camera: no camera has that name;",
     "check", "is not `code: meaning`"),
    # said to a caller that sends JSON
    ("a command that is no tool is told as one", "spoken.blood",
     "    if tools.names.contains(s.name) { return", "    if true { return",
     "test", SAID),
    ("a refusal's own words are taken for a command", "spoken.blood",
     "pub fn Registry.say_what(r: cmd.Registry, text: str) -> str { said_as(r, text, false) }", "pub fn Registry.say_what(r: cmd.Registry, text: str) -> str { said_as(r, text, true) }",
     "test", SAID),
    ("a call that is JSON already is made into one again", "spoken.blood",
     "    if words.len() > 1 && words[1].starts_with(\"{\") { return .None }\n", "",
     "test", SAID),
    ("a page for a caller that sends JSON shows flags", "surface.blood",
     "            out.push(if v.json { \"  ${f.name}\\n\" } else", "            out.push(if false { \"  ${f.name}\\n\" } else",
     "test", SAID),
    ("a next step that cannot be sent is told by its name alone", "spoken.blood",
     "after.push(if tools.names.contains(n) {", "after.push(if true {",
     "test", SENT),
    ("a result is not said another way", "spoken.blood",
     "result: registry.say_json(result)", "result",
     "test", SENT),
]


def run(args):
    p = subprocess.run(["blood"] + args, env=ENV, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    survived = 0
    ran = 0
    for what, name, find, put, kind, catcher in PLANTS:
        if not any(word in what for word in only.split("|")):
            continue
        path = SRC + name
        clean = open(path).read()
        if clean.count(find) != 1:
            print(f"STALE  {what}: the text to change occurs {clean.count(find)} times in {name}")
            survived += 1
            continue
        if os.environ.get("PLANT_STALE"):
            continue
        ran += 1
        try:
            open(path, "w").write(clean.replace(find, put))
            if kind == "check":
                code, out = run(["check", "pkg/cmd"])
                caught = code != 0 and catcher in out
                others = ""
            elif kind == "run":
                # Never under ~/.cache by itself: XDG_CACHE_HOME when set, else TMPDIR, else the system's temporary folder.
                exe = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.environ.get("TMPDIR") or tempfile.gettempdir(), "cmd-selfcheck-planted")
                code, out = run(["build", "cmd.selfcheck.main", "-o", exe])
                if code == 0:
                    code = subprocess.run([exe]).returncode
                    out = f"exit {code}"
                    os.remove(exe)
                caught = out == catcher
                others = ""
            else:
                code, out = run(["test", "pkg/cmd"])
                failed = [l.split(" (depth")[0].replace("cmd_tests.", "").replace("cmd_design.", "") for l, n in zip(out.splitlines(), out.splitlines()[1:]) if n.lstrip().startswith("fail ")]
                refused = "refused" in out and "definition(s) refused" in out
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


main()
