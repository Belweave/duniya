#!/usr/bin/env python3
"""Plant one fault at a time in pkg/mcp and show that the named check catches it (AGENTS.md rule 3).

Run from the repository root:  python3 pkg/mcp/tools/plant.py [WORD]
With WORD, only the plants whose name contains it are run. The runner, and what each kind of
check is, are in pkg/cli/tools/planting.py. The script exits 1 if any fault survives, and
leaves the tree as it found it either way.
"""
import os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cli", "tools"))
import planting

OFFERED = "every tool offered is a curated command, exactly as the registry generates it"
CATALOG = "the catalog a client is sent holds what the registry generated, and the hints follow the needs row"
TALK = "a whole conversation over stdio: initialize, tools/list, tools/call, done and refused"

# (what the fault is, file, text to find, text to put, kind, what must catch it)
PICTURES = "a picture a receipt names as proof is sent as image content beside the text"

PLANTS = [
    ("the tools a program names are not the ones offered", "server.blood",
     "    for name in names {\n        let found = false", "    for name in mcpd.curated() {\n        let found = false",
     "test", OFFERED),
    ("a tool is offered twice when two commands are asked for", "server.blood",
     "            if one.name == name {\n                out.push(one.clone())", "            if one.name == name || names.len() == 3 {\n                out.push(one.clone())",
     "test", OFFERED),
    ("every command is offered as a tool of its own", "server.blood",
     "    for name in names {\n        let found = false", "    for name in [g.name.clone() for g in all] {\n        let found = false",
     "test", OFFERED),
    ("a tool's description is written by hand", "server.blood",
     "        name, description, schema: schema.encode(),", "        name, description: \"Runs $name.\", schema: schema.encode(),",
     "test", OFFERED),
    ("a tool's schema is written by hand", "server.blood",
     "        name, description, schema: schema.encode(),", "        name, description, schema: \"{\\\"type\\\":\\\"object\\\"}\",",
     "test", OFFERED),
    ("every tool is hinted read-only, whatever its command needs", "server.blood",
     "        read_only: flag(entry, \"readOnlyHint\")?,", "        read_only: true,",
     "test", CATALOG),
    ("a tool that cannot be taken back is not hinted destructive", "server.blood",
     "        destructive: flag(entry, \"destructiveHint\")?,", "        destructive: false,",
     "test", CATALOG),
    ("the catalog a client is sent loses a hint", "server.blood",
     "            read_only_hint: .Some(t.read_only),", "            read_only_hint: .None,",
     "test", CATALOG),
    ("the catalog a client is sent has a description of its own", "server.blood",
     "        let tool = mcp.Tool.new(t.name.clone(), t.description.clone(), mcp.Schema.parse(t.schema)?)", "        let tool = mcp.Tool.new(t.name.clone(), \"A tool.\", mcp.Schema.parse(t.schema)?)",
     "test", CATALOG),
    ("a curated name with no command behind it is skipped", "server.blood",
     "        if !found { fail bad(\"the curated tool `$name` is no command of the registry\") }", "",
     "test", "a curated name with no command behind it is refused, not skipped"),
    ("the short guide is not sent as the server's instructions", "server.blood",
     "instructions: .Some(instructions.clone()),", "instructions: .None,",
     "test", TALK),
    ("the receipt is not sent as structured content", "server.blood",
     "        structured,\n", "        structured: .None,\n",
     "test", TALK),
    ("a refused call is not marked as an error", "server.blood",
     "        status: if reply.ok { .Ok } else { .Error },", "        status: .Ok,",
     "test", TALK),
    ("the text of an answer is not the receipt's", "server.blood",
     "    let content: Vec<mcp.Content> = [mcp.Content.Text { text: reply.text.clone() }]", "    let content: Vec<mcp.Content> = [mcp.Content.Text { text: \"done\" }]",
     "test", TALK),
    ("a call is answered without running the command", "server.blood",
     "                    let reply = call(one.name, one.arguments_raw)", "                    let reply = mcpd.Reply { ok: true, json: \"{}\", text: \"\" }",
     "test", TALK),
    ("mcp refuses with a code its definition does not list", "server.blood",
     "    fail cmd.Refusal { code: \"mode_only\", what: \"mcp is a way", "    fail cmd.Refusal { code: \"not_a_command\", what: \"mcp is a way",
     "test", "mcp is a way of starting the program: calling it is refused with its own code"),
    # what the compiler refuses
    ("the package provides the whole machine itself instead of asking for a service", "server.blood",
     "/// The answer to one tool call, as the front made it: the receipt as JSON and as text, and\n", "pub fn peek() -> bool { provide { std.sys.Host } { std.sys.Fs.exists(\".\") ?? false } }\n\n/// The answer to one tool call, as the front made it: the receipt as JSON and as text, and\n",
     "check", "only a program root grants it"),
    ("the server reads a file without saying so", "server.blood",
     "    try {\n        let config = mcp.Session.Config {", "    let _ = std.sys.Fs.exists(\".\") ?? false\n    try {\n        let config = mcp.Session.Config {",
     "check", "std.sys.Fs"),
    # a picture named as proof is sent as image content
    ("the plain picture is sent as well as the marked one", "server.blood",
     "        if (kind.as_str() ?? \"\") != PICTURE_PROOF { continue }", "        if !(kind.as_str() ?? \"\").starts_with(PICTURE_PROOF) { continue }",
     "test", PICTURES),
    ("a file that does not start as a PNG does is sent as one", "server.blood",
     "    for i in 0..8u64 { if bytes[i] != magic[i] { return .None } }", "",
     "test", PICTURES),
    ("a picture is left out of the answer", "server.blood",
     "    for p in reply.pictures { content.push(mcp.Content.Image { data_base64: p.base64.clone(), mime_type: p.mime.clone() }) }", "",
     "test", PICTURES),
    ("a picture is sent before the text", "server.blood",
     "    let content: Vec<mcp.Content> = [mcp.Content.Text { text: reply.text.clone() }]\n    for p in reply.pictures { content.push(mcp.Content.Image { data_base64: p.base64.clone(), mime_type: p.mime.clone() }) }\n", "    let content: Vec<mcp.Content> = []\n    for p in reply.pictures { content.push(mcp.Content.Image { data_base64: p.base64.clone(), mime_type: p.mime.clone() }) }\n    content.push(mcp.Content.Text { text: reply.text.clone() })\n",
     "test", PICTURES),
]

planting.main("mcp", PLANTS)
