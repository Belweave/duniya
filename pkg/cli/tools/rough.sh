#!/bin/sh
# The command port treated roughly, through the built program: broken lines, half a line, a
# huge line, fronts that vanish, two fronts at once, a daemon killed without warning, a second
# daemon for the same project. Exits non-zero on any hang, crash or crossing of sessions.
# Leaves nothing running.
#
#   pkg/cli/tools/rough.sh            build bin/duniya, then treat it roughly
#   DUNIYA_BIN=/path pkg/cli/tools/rough.sh   that program, without building
CALLER=$(pwd)
cd "$(dirname "$0")/../../.." || exit 1
ROOT=$(pwd)
export PATH="$HOME/.blood/bin:$PATH"
if [ -n "${DUNIYA_BIN:-}" ]; then
    # A path from the caller's folder works as well as a whole one.
    case "$DUNIYA_BIN" in /*) BIN="$DUNIYA_BIN" ;; *) BIN="$CALLER/$DUNIYA_BIN" ;; esac
    [ -x "$BIN" ] || { echo "RED: DUNIYA_BIN is $DUNIYA_BIN, and $BIN is no program"; exit 1; }
else
    # --export-rt: the program hosts the game's image, which finds the runtime in the program.
    echo "== blood build --export-rt duniya.main -o bin/duniya"
    mkdir -p bin
    blood build --export-rt duniya.main -o bin/duniya || { echo "RED: the program does not build"; exit 1; }
    BIN="$ROOT/bin/duniya"
fi
# Scratch goes where the machine says a cache or temporary files go, never under ~/.cache by
# itself: XDG_CACHE_HOME when set, else a folder under TMPDIR, else the system's temporary folder.
SCRATCH="${XDG_CACHE_HOME:-${TMPDIR:-/tmp}}"
mkdir -p "$SCRATCH" || exit 1
T=$(mktemp -d "$SCRATCH/duniya-rough.XXXXXX") || exit 1
T=$(cd "$T" && pwd -P)
# The scratch project must be a project of its own: no folder above it may hold duniya.project.
up="$T"
while [ "$up" != "/" ] && [ -n "$up" ]; do
    up=$(dirname "$up")
    [ -e "$up/duniya.project" ] && { rmdir "$T"; echo "RED: the scratch folder $T lies inside the project $up; set TMPDIR or XDG_CACHE_HOME to a folder outside any project"; exit 1; }
done
# The daemon's socket goes where the machine keeps a user's sockets, or else into the scratch too.
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-$SCRATCH}"
export DUNIYA_HOST=$("$ROOT/tools/host.sh")       # receipts name the machine by its short name
export DUNIYA_QUIET_S=60
# The kernel keeps 15 characters of a program's name, whatever the file driven here is called.
NAME=$(basename "$BIN" | cut -c1-15)
# The folder a process works in. Linux keeps it under /proc; macOS answers through lsof.
cwd_of() {
    if [ -d /proc/self ]; then readlink "/proc/$1/cwd" 2>/dev/null
    else lsof -a -d cwd -p "$1" -Fn 2>/dev/null | sed -n 's/^n//p'
    fi
}
ours() {
    for pid in $(pgrep -x "$NAME"); do
        case "$(cwd_of "$pid")" in "$T"*) echo "$pid";; esac
    done
}
tidy() {
    for pid in $(ours); do kill -9 "$pid" 2>/dev/null; done
    # A daemon killed here could not remove its socket; the port file it left names it.
    for file in "$T"/*/.duniya/daemon; do
        sock=$(sed -n 's/.*"socket":"\([^"]*\/duniya-[0-9a-f]*\.sock\)".*/\1/p' "$file" 2>/dev/null)
        [ -n "$sock" ] && rm -f "$sock"
    done
    rm -rf "$T"
}
trap tidy EXIT
timeout 300 python3 -I - "$BIN" "$T" "$NAME" <<'PY'
import json, os, signal, socket, subprocess, sys, time

BIN, ROOT, NAME = sys.argv[1], sys.argv[2], sys.argv[3]

def running():
    """The pids of this program's processes, by the name the kernel keeps."""
    return subprocess.run(["pgrep", "-x", NAME], capture_output=True, text=True).stdout.split()

def cwd_of(pid):
    """The folder a process works in, or "" if it is gone. Linux keeps it under /proc; macOS answers through lsof."""
    try:
        if os.path.isdir("/proc/self"):
            return os.readlink(f"/proc/{pid}/cwd")
        out = subprocess.run(["lsof", "-a", "-d", "cwd", "-p", str(pid), "-Fn"], capture_output=True, text=True).stdout
        for line in out.splitlines():
            if line.startswith("n"):
                return line[1:]
    except OSError:
        pass
    return ""
bad = []
step_no = [0]

def project(name):
    path = os.path.join(ROOT, name)
    os.makedirs(path, exist_ok=True)
    return path

def duniya(cwd, *words, wait=30):
    """One command line. A hang is a failure, not a wait."""
    try:
        p = subprocess.run([BIN, *words], cwd=cwd, capture_output=True, text=True, timeout=wait)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        bad.append(f"HANG: duniya {' '.join(words)} gave no answer in {wait} s")
        return 124, ""

def port(cwd):
    with open(os.path.join(cwd, ".duniya", "daemon")) as f:
        return json.load(f)

def connect(cwd):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(10)
    # A connect does not wait when the daemon's queue is full: Linux says "again" at once, a Mac says "refused" (seen beside another gate, 29 December 2026).
    end = time.time() + 10
    while True:
        try:
            s.connect(port(cwd)["socket"])
            return s
        except (BlockingIOError, ConnectionRefusedError):
            if time.time() > end:
                raise
            time.sleep(0.02)

def read_line(s):
    """One answer line, or None when the daemon closed the connection first."""
    data = b""
    try:
        while not data.endswith(b"\n"):
            chunk = s.recv(65536)
            if not chunk:
                return None
            data += chunk
    except (socket.timeout, ConnectionError):
        return None
    return json.loads(data)

def ask(cwd, request):
    s = connect(cwd)
    s.sendall(json.dumps(request).encode() + b"\n")
    answer = read_line(s)
    s.close()
    return answer

def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False

def gone(pid, within=5.0):
    end = time.time() + within
    while time.time() < end:
        if not alive(pid):
            return True
        time.sleep(0.05)
    return False

def check(what, ok, detail=""):
    step_no[0] += 1
    print(f"{'ok  ' if ok else 'FAIL'} {step_no[0]:2d}. {what}" + (f"\n        {detail}" if not ok and detail else ""))
    if not ok:
        bad.append(what)

def count_in(cwd, session, by=1):
    a = ask(cwd, {"session": session, "command": "count", "words": ["--by", str(by)]})
    return a["result"]["count"] if a and a["ok"] else None

def healthy(cwd, pid):
    """The daemon is the same process and still answers a plain command line."""
    code, out = duniya(cwd, "status", "--json")
    return code == 0 and alive(pid) and json.loads(out)["result"].get("pid") == pid

# ---- one daemon, started by the first command that needs it, with a short stall time
P = project("one")
foreground = subprocess.Popen([BIN, "daemon", "--why", "rough.sh", "--quiet-limit-s", "60", "--stall-ms", "600"],
                              cwd=P, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(200):
    if os.path.exists(os.path.join(P, ".duniya", "daemon")):
        break
    time.sleep(0.05)
PID = port(P)["pid"]
check("a daemon in the foreground opens its port and says so in the project's small file", PID == foreground.pid and alive(PID))
duniya(P, "session-new", "a")
duniya(P, "session-new", "b")
check("sessions a and b exist", count_in(P, "a", 0) == 0 and count_in(P, "b", 0) == 0)

# 1. malformed JSON, and other lines that are not one request
for line in [b"{\"command\":\n", b"this is not json\n", b"[1,2,3]\n", b"\n", b"{\"session\":\"a\"}\n", b"\xff\xfe\x00garbage\n",
             b"{\"command\":\"count\",\"words\":\"--by 3\"}\n"]:
    s = connect(P)
    s.sendall(line)
    a = read_line(s)
    s.close()
    check(f"a broken line is refused with bad_request: {line[:24]!r}", a is not None and a["ok"] is False and a["error"]["code"] == "bad_request", str(a))
check("the daemon is alive and well after the broken lines", healthy(P, PID))

# 2. half a line: the daemon answers others meanwhile, then lets the stalled front go
half = connect(P)
half.sendall(b"{\"session\":\"a\",\"command\":\"cou")
before = time.time()
check("with half a line pending from one front, another is answered at once", count_in(P, "a", 1) == 1 and time.time() - before < 2.0)
half.settimeout(5)
try:
    closed = half.recv(10) == b""
except (socket.timeout, ConnectionError):
    closed = False
check("the front that left half a line is let go after the stall time, with no answer", closed and time.time() - before < 5.0)
half.close()
check("the half line ran nothing: the counter of a is still 1", count_in(P, "a", 0) == 1)

# 3. a huge line
huge = connect(P)
blob = b"{\"session\":\"a\",\"command\":\"count\",\"words\":[\"" + b"x" * (3 * 1024 * 1024)
try:
    huge.sendall(blob)
except (BrokenPipeError, ConnectionError, socket.timeout):
    pass
a = read_line(huge)
check("a line of 3 MiB with no end is refused with line_too_long", a is not None and a["error"]["code"] == "line_too_long", str(a)[:200])
try:
    huge.settimeout(5)
    closed = huge.recv(10) == b""
except ConnectionError:
    closed = True                  # reset: the daemon closed with our unread megabytes still queued
except socket.timeout:
    closed = False
check("and that connection is closed", closed)
huge.close()
check("the daemon is alive and well after the huge line", healthy(P, PID))
big_ok = ask(P, {"session": "a", "command": "count", "words": ["--by", "0", "--by", "0"] + ["x" * 100000]})
check("a long line under the limit is read whole and refused by the command's own rules", big_ok is not None and big_ok["error"]["code"] == "duplicate_argument", str(big_ok)[:200])

# 4. fronts that vanish in the middle
for _ in range(20):
    s = connect(P)
    s.sendall(b"{\"session\":\"b\",\"command\":\"count\",\"wor")
    s.close()
for _ in range(20):
    s = connect(P)
    s.sendall(b"{\"session\":\"b\",\"command\":\"count\",\"words\":[\"--by\",\"1\"]}\n")
    s.close()                      # gone before the answer could be read
time.sleep(0.3)
check("fronts that vanish in the middle of a request do not hurt the daemon", healthy(P, PID))
b_now = count_in(P, "b", 0)
check("a request that arrived whole was run, a half one was not: b is between 0 and 20", b_now is not None and 0 <= b_now <= 20, str(b_now))
check("and none of it reached session a", count_in(P, "a", 0) == 1)

# 5. more fronts than the port holds
many = []
for _ in range(80):
    try:
        many.append(connect(P))
    except OSError:
        pass
time.sleep(0.3)
for s in many:
    s.close()
time.sleep(0.2)
check("eighty fronts connecting at once do not hurt the daemon", healthy(P, PID))

# 6. two fronts at once, in different sessions, interleaved on connections held open
duniya(P, "session-new", "left")
duniya(P, "session-new", "right")
l, r = connect(P), connect(P)
seen_l, seen_r = [], []
for i in range(200):
    l.sendall(json.dumps({"session": "left", "command": "count", "words": ["--by", "1"]}).encode() + b"\n")
    r.sendall(json.dumps({"session": "right", "command": "count", "words": ["--by", "1000"]}).encode() + b"\n")
    seen_r.append(read_line(r)["result"])
    seen_l.append(read_line(l)["result"])
l.close(); r.close()
check("200 calls in each of two sessions, interleaved: each front sees only its own session, in order",
      [x["count"] for x in seen_l] == list(range(1, 201)) and [x["count"] for x in seen_r] == list(range(1000, 200001, 1000))
      and all(x["session"] == "left" for x in seen_l) and all(x["session"] == "right" for x in seen_r))
# and as separate processes, at the same moment
procs = [subprocess.Popen([BIN, "count", "--session", s, "--json"], cwd=P, stdout=subprocess.PIPE, text=True) for s in ["left", "right"] * 25]
outs = [json.loads(p.communicate(timeout=30)[0]) for p in procs]
check("fifty command lines at the same moment, in two sessions: all answered, none crossed",
      all(o["ok"] for o in outs) and count_in(P, "left", 0) == 225 and count_in(P, "right", 0) == 200025)

# 7. what a request contains is data
marker = os.path.join(ROOT, "was-run")
for req in [{"session": "a", "command": f"$(touch {marker})", "words": []},
            {"session": f"`touch {marker}`", "command": "count", "words": []},
            {"session": "a", "command": "count", "words": ["--by", f"1; touch {marker}"]},
            {"session": "../../etc", "command": "status", "words": []},
            {"session": "a", "command": "load", "words": [f"$(touch {marker})"]},
            {"session": "a", "command": "show", "words": [f"gym/`touch {marker}`"]},
            {"session": "a", "command": "move", "words": ["gym/ball", "--to", f"1,2,$(touch {marker})"]},
            {"session": "a", "command": "tape-run", "words": ["/etc/passwd"]},
            {"session": "a", "command": "tape-save", "words": ["../../../was-saved.tape"]},
            {"session": "a", "command": "call", "json": json.dumps({"name": "count", "args": "{\"by\":\"$(touch " + marker + ")\"}"})}]:
    a = ask(P, req)
    check(f"text in a request is refused as data: {json.dumps(req)[:60]}", a is not None and a["ok"] is False, str(a)[:200])
check("and nothing any request contained was run as a program", not os.path.exists(marker))

# 8. a second daemon for the same project
second = subprocess.Popen([BIN, "daemon", "--json"], cwd=P, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
try:
    said = second.communicate(timeout=10)[0]
    refused = second.returncode == 1 and json.loads(said)["error"]["code"] == "already_running"
except subprocess.TimeoutExpired:
    second.kill()                  # it did not refuse: it is serving the same project
    said, refused = "it kept running", False
check("a second daemon for the same project refuses with already_running and ends", refused, said[:200])
check("the first daemon is untouched, with its sessions", healthy(P, PID) and count_in(P, "left", 0) == 225)

# 9. killed without warning: a stale port file
os.kill(PID, signal.SIGKILL)
foreground.wait(timeout=10)
check("the daemon is killed with kill -9 and leaves its port file behind", os.path.exists(os.path.join(P, ".duniya", "daemon")) and not alive(PID))
code, out = duniya(P, "status", "--json")
st = json.loads(out)["result"] if code == 0 else {}
check("status sees the stale file, says nothing runs, and starts nothing",
      st.get("running") is False and "ended without tidying up" in st.get("note", "") and not [p for p in running() if cwd_of(p) == P])
code, out = duniya(P, "describe", "count")
check("describe works with no daemon and starts none", code == 0 and "TEST BOX" in out and not os.path.exists(os.path.join(P, ".duniya", "nothing")))
code, out = duniya(P, "count", "--by", "5", "--json")
fresh = json.loads(out) if code == 0 else {}
NEW = port(P)["pid"] if code == 0 else 0
check("the next command that needs a session starts a new daemon over the stale file, with fresh state",
      code == 0 and fresh["result"]["count"] == 5 and NEW != PID and alive(NEW), out[:200])
code, out = duniya(P, "count", "--session", "left")
check("the sessions of the killed daemon are gone, and are refused by name", code == 1 and "no_session" in out)

# 10. ended on request
code, out = duniya(P, "daemon-stop", "--json")
check("daemon-stop is answered, and then the daemon is gone with its port file",
      code == 0 and json.loads(out)["result"]["was_running"] is True and gone(NEW) and not os.path.exists(os.path.join(P, ".duniya", "daemon")))
code, out = duniya(P, "daemon-stop", "--json")
check("daemon-stop with nothing running says so and starts nothing", code == 0 and json.loads(out)["result"]["was_running"] is False)

# 11. ended by itself after its quiet time
Q = project("quiet")
quiet = subprocess.Popen([BIN, "daemon", "--why", "rough.sh, to end by itself", "--quiet-limit-s", "1"], cwd=Q, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.4)
code, out = duniya(Q, "status", "--json")
check("a daemon given one second of quiet says so in status", code == 0 and json.loads(out)["result"].get("quiet_limit_s") == 1)
try:
    quiet.wait(timeout=8)
    ended = True
except subprocess.TimeoutExpired:
    ended = False
    quiet.kill()
check("and ends by itself, taking its port file with it", ended and quiet.returncode == 0 and not os.path.exists(os.path.join(Q, ".duniya", "daemon")))

# 11b. a session that takes longer to make again than the quiet time: whoever asked has gone meanwhile, and somebody else waits at the door
R = project("long-work")
duniya(R, "load")
ticks, began = 0, time.time()
while time.time() - began < 3.0:
    duniya(R, "step", "36000")
    ticks += 36000
duniya(R, "daemon-stop")
busy = subprocess.Popen([BIN, "daemon", "--why", "rough.sh, to work long", "--quiet-limit-s", "1"], cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.4)
asked, began = subprocess.Popen([BIN, "list"], cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL), time.time()
time.sleep(0.3)
asked.kill()
asked.wait()
code, out = duniya(R, "status", "--json")
took = time.time() - began
check("a daemon that worked for longer than its quiet time answers who waited meanwhile, and has the work",
      took > 1.2 and code == 0 and json.loads(out)["result"].get("pid") == busy.pid and f'"tick":{ticks}' in out, f"{took:.1f} s, {ticks} ticks: {out[:900]}")
duniya(R, "daemon-stop")
try:
    busy.wait(timeout=8)
except subprocess.TimeoutExpired:
    busy.kill()

# 12. two projects do not share a daemon
A, B = project("alpha"), project("beta")
duniya(A, "count", "--by", "3")
duniya(B, "count", "--by", "40")
ca, cb = duniya(A, "count", "--by", "0", "--json")[1], duniya(B, "count", "--by", "0", "--json")[1]
check("two projects on one machine have a daemon each and do not see each other",
      json.loads(ca)["result"]["count"] == 3 and json.loads(cb)["result"]["count"] == 40 and port(A)["pid"] != port(B)["pid"])
for p in (A, B):
    duniya(p, "daemon-stop")

print()
left = [p for p in running() if cwd_of(p).startswith(ROOT)]
time.sleep(0.5)
left = [p for p in left if cwd_of(p).startswith(ROOT)]
print(f"$ pgrep -x {NAME}     (those whose folder is under {ROOT})")
print(" ".join(left) if left else "nothing")
if left:
    bad.append("something is left running")
print()
print(f"rough: {'GREEN' if not bad else 'RED'}, {step_no[0]} checks, {len(bad)} failed, {os.environ.get('DUNIYA_HOST', '')}")
sys.exit(1 if bad else 0)
PY
code=$?
[ "$code" = 124 ] && echo "rough: RED, the whole run hung past 300 s"
exit "$code"
