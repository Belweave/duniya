#!/usr/bin/env python3
"""A plain MCP client over standard input and output: what an agent that knows nothing of the engine sees.

It knows nothing of Duniya: it starts the server it is given, says hello as the protocol asks,
makes one request, prints the answer, and ends. Everything else an agent learns from the server.

    tools/mcp-client.py hello                     what the server says of itself, and its instructions
    tools/mcp-client.py list                      the tools, each with its description and input schema
    tools/mcp-client.py call NAME ['{"json": "arguments"}']

    --server "bin/duniya mcp"    the server's command line (the default; MCP_SERVER overrides it)
    --log FILE                   append every line sent and received, with the time (MCP_LOG)
    --raw                        print the whole JSON-RPC answer and nothing else

A picture in an answer is written to a file beside the log, or in the temporary folder, and its
path is printed: a terminal cannot show it, an agent can open the file.
Exit status: 0 an answer, 1 the server answered with an error, 2 no answer or wrong use.
Python's standard library only.
"""
import base64, json, os, shlex, subprocess, sys, tempfile, time


def main():
    args = sys.argv[1:]
    server = os.environ.get("MCP_SERVER", "bin/duniya mcp")
    log = os.environ.get("MCP_LOG", "")
    raw = False
    rest = []
    while args:
        a = args.pop(0)
        if a == "--server" and args: server = args.pop(0)
        elif a == "--log" and args: log = args.pop(0)
        elif a == "--raw": raw = True
        elif a in ("-h", "--help"): print(__doc__); return 0
        else: rest.append(a)
    if not rest or rest[0] not in ("hello", "list", "call") or (rest[0] == "call" and len(rest) not in (2, 3)):
        print(__doc__, file=sys.stderr); return 2

    def note(way, line):
        if log:
            with open(log, "a") as f: f.write("%s %s %s\n" % (time.strftime("%H:%M:%S"), way, line))

    hello = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "mcp-client.py", "version": "0"}}}
    ready = {"jsonrpc": "2.0", "method": "notifications/initialized"}
    if rest[0] == "list": ask = {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}
    elif rest[0] == "call":
        try: given = json.loads(rest[2]) if len(rest) == 3 else {}
        except ValueError as e:
            print("the arguments are not JSON: %s" % e, file=sys.stderr); return 2
        ask = {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": rest[1], "arguments": given}}
    else: ask = None

    lines = [json.dumps(m, separators=(",", ":")) for m in (hello, ready, ask) if m]
    for l in lines: note(">", l)
    try:
        done = subprocess.run(shlex.split(server), input="\n".join(lines) + "\n", capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired) as e:
        print("the server could not be asked: %s" % e, file=sys.stderr); return 2
    answers = {}
    for l in done.stdout.splitlines():
        note("<", l)
        try: m = json.loads(l)
        except ValueError: continue
        if isinstance(m, dict) and "id" in m: answers[m["id"]] = m
    if done.stderr.strip(): note("!", done.stderr.strip().replace("\n", " | "))
    want = 2 if ask else 1
    if want not in answers:
        print("no answer from the server (exit %d): %s" % (done.returncode, done.stderr.strip()[:500]), file=sys.stderr); return 2
    answer = answers[want]
    if raw: print(json.dumps(answer)); return 1 if "error" in answer else 0
    if "error" in answer:
        print("error %s: %s" % (answer["error"].get("code"), answer["error"].get("message")))
        if "data" in answer["error"]: print(json.dumps(answer["error"]["data"], indent=2))
        return 1
    result = answer.get("result", {})
    if rest[0] == "hello":
        print(json.dumps(result.get("serverInfo", {})))
        print(result.get("instructions", "(the server gives no instructions)"))
        return 0
    if rest[0] == "list":
        for t in result.get("tools", []):
            print("== %s" % t.get("name")); print(t.get("description", ""))
            print("input: %s" % json.dumps(t.get("inputSchema", {})))
        return 0
    seen = 0
    for part in result.get("content", []):
        kind = part.get("type")
        if kind == "text": print(part.get("text", ""))
        elif kind == "image":
            where = os.path.dirname(os.path.abspath(log)) if log else tempfile.gettempdir()
            ext = {"image/png": "png", "image/jpeg": "jpg"}.get(part.get("mimeType", ""), "bin")
            path = os.path.join(where, "mcp-picture-%d-%d.%s" % (int(time.time() * 1000), seen, ext)); seen += 1
            with open(path, "wb") as f: f.write(base64.b64decode(part.get("data", "")))
            print("(a picture, %s: %s)" % (part.get("mimeType"), path))
        else: print("(content of kind %s)" % kind)
    if "structuredContent" in result and not result.get("content"): print(json.dumps(result["structuredContent"], indent=2))
    return 1 if result.get("isError") else 0


if __name__ == "__main__":
    sys.exit(main())
