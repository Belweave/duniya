# mcpd: the same commands over MCP

`duniya mcp` speaks MCP over standard input and output ([chapter 11](../../docs/design/11-agent-interface.md), section 7). This
package is its loop. The folder is `pkg/mcp`; the package is named `mcpd`, because Blood's own
package is named `mcp` and this one is built on it.

`caps: [.Stdio]`. The one capability is passed on to `mcp.stdio`, which reads and writes the
lines. `mcp` itself gets none. This package opens no socket and reads no file: it is handed a
function that answers one call, and `pkg/cli` is what makes that function reach the daemon.

## What a client is offered

The program names the tools, and this package holds the four every program has:
`mcpd.curated()` is `guide`, `describe`, `status` and `call`. `duniya` adds the commands its
guide's first page says to run first (`load`, `list`, `show`, `move`, `push`, `step`, `look`,
`rewind`; `duniya.tools()` in `pkg/cli` reads them from that page's definition) and two that
are tools for later (`session-new`, `swap`), so a client sees fourteen. Every other
command is reached through `call`, and the guide says the rule in one line and lists both
groups. A cold agent finds `load`, `step` and `look` in its tool list and not behind a second
call; the price is the size of the list, to look at again when there are more commands.

`call` takes `args` as a JSON object or as the text of one: its schema says
`"type":["object","string"]`. It runs any command but the two ways of starting the program:
`call` with `daemon` or `mcp` is refused with `mode_only` and nothing is started.

Each entry is the one `cmd` generates from the command's definition: `mcpd.offered` takes the
names it is given out of `Registry.tools_json`, name, description, input schema and hints,
in the order asked, and writes nothing of its own. A name with no command behind it is
refused, not skipped. The hints follow from the command's `needs` row and the program's
table of services.

Every tool's schema carries `session` (and `host`), because the program's registry puts the
options every command takes on each command (`cmd`'s `with_everywhere`). So one server works
in any session: `{"name":"step","arguments":{"n":600,"session":"a"}}`. Through `call` the
session may stand beside `name` or among `args`; the one among `args` wins.

An answer is the receipt: its JSON as `structuredContent`, its text form as the text content,
and `isError` set when the command was refused. The server's instructions are the guide's
first page as an MCP client needs it (`guide start-mcp`): every example is a tool call with
its arguments as JSON, generated from the same example the command line's page shows, and
commands that are no tool are shown as `call {"name":...,"args":{...}}`.

**Nothing has to be translated.** Every text an answer holds (the receipt, a refusal's `next`,
a description in a schema, a page of the guide) names a command as this client sends it:
`step {"n":600}`, not `step 600`, and an argument as `replace`, not `--replace`. No text is
written twice: the definitions hold the command line's form between backticks, and the
registry this server is given (`cmd`'s `Registry.for_tools`) says each through the command's
own argument table. `duniya lint` refuses a text it could not say (`said-over-mcp`).

**A picture comes back as image content.** The function that answers a call may hand back
pictures beside the receipt (`mcpd.Picture.png(bytes)`, which refuses bytes that do not begin
as a PNG), and the server sends each as an `image` content block, base64, after the text. `pkg/cli` hands back the file a receipt names
as its proof `picture`, and only when it is a PNG directly inside the project's
`.duniya/looks/`: so `look` over MCP shows the marked picture, and no other path a receipt
might name is ever read and sent. This package still reads no file.

A call that names no session is answered in the server's own: `duniya mcp --session NAME`,
`main` without it.

## No `outputSchema`, for now

`cmd` can generate one for each tool (`Registry.tools_json_with_output`): the schema of the
whole receipt, done or refused. The server does not offer it. What was found, on x86-64 Linux with
Blood 0.0.24:

- One schema does hold both. Real receipts from the built program, three done and four
  refused (`wrong_type`, `no_session`, `host_not_built`, and one sent over MCP with `isError`),
  were each accepted by python `jsonschema` 4.19.2 against the schema generated for their
  command. Tried once by hand; it is not a standing check.
- No MCP client was tried with it, so whether a real one accepts it is open.
- It costs context. When this was measured the server offered four tools in 2,618 bytes, and
  an `outputSchema` on each would have made that 6,574. With twelve tools, most of them with
  a typed result, it would be a good deal more; it has not been measured again. The server's
  instructions already show a receipt done and refused.

The structured content the server sends is already `receipt.to_json()`, for refusals too, so
offering the schema later is a change in `mcpd.generated` and `mcpd.catalog` and nothing else.
A typed result's schema is reached today with `describe NAME --full`, under `"result"`.

## Built on Blood's own packages

`mcp` (the session and the catalog, no input or output of its own), `mcp.stdio` (the line
loop) and `jsonrpc`, from Blood itself. They hold up: the handshake, `tools/list`,
`tools/call`, a line that is not JSON and a call to a tool that is not offered are each shown
by a test here and by `pkg/cli/tools/drive.sh` against the built program. Nothing had to be
worked around.

## Checks

```
BLOOD_NO_VERDICT_CACHE=1 blood test pkg/mcp
python3 pkg/mcp/tools/plant.py
```

The tests use test boxes that carry the curated tools' names; the real commands are tested in
`pkg/cli`, and `pkg/cli/tools/drive.sh` makes a session, loads the gym, moves a crate and
steps 600 ticks through the built server, and holds the state hash against the same done on
the command line; then looks, and holds the image content against the file the receipt names.
