#!/usr/bin/env python3
"""Holds tools/turn.py to what it says, with places of its own. Some seconds. Ends "turn: GREEN" or "turn: RED".
With a file named, tests that copy instead: that is how a fault is planted."""
import os, signal, subprocess, sys, tempfile, time

turn = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "turn.py")
bad = 0


def ok(what, holds):
    global bad
    print(("ok: " if holds else "NO: ") + what)
    bad += not holds


with tempfile.TemporaryDirectory() as d:
    env = {k: v for k, v in os.environ.items() if k != "DUNIYA_TURN"}
    env.update(DUNIYA_TURN_DIR=d, DUNIYA_TURNS="2")
    go = lambda *c: subprocess.Popen([sys.executable, turn, *c], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    ok("the command's own exit code comes back", go("sh", "-c", "exit 7").wait() == 7)
    log = os.path.join(d, "log")
    job = f"echo + >>{log}; sleep 1; echo - >>{log}"
    for p in [go("sh", "-c", job) for _ in range(5)]:
        p.wait()
    now = most = 0
    for line in open(log):
        now += 1 if line[0] == "+" else -1
        most = max(most, now)
    ok(f"five jobs, all done, two at once and never three (saw {most})", most == 2 and now == 0)
    a = go("sh", "-c", f"{sys.executable} {turn} {sys.executable} {turn} echo inside")
    b = go("sleep", "3")
    ok("a turn inside a turn does not wait for another", a.communicate(timeout=30)[0] == "inside\n" and b.poll() is None)
    b.wait()
    ok("it runs at low priority", go("sh", "-c", "ps -o ni= -p $$").communicate()[0].strip() == "10")
    held = [go("sleep", "61.7") for _ in range(2)]
    time.sleep(1)
    ok("it says who is at work", go().communicate()[0].count("sleep 61.7") == 2)
    t = time.time()
    late = go("true")
    time.sleep(1.5)
    ok("with both places taken the next one waits", late.poll() is None)
    held[0].kill()  # no chance to tidy up
    ok("a killed one gives its place back", late.wait(timeout=20) == 0)
    held[1].send_signal(signal.SIGTERM)
    ok("told to end, it ends its command too", held[1].wait(timeout=20) == 128 + signal.SIGTERM)
    subprocess.run(["pkill", "-f", "^sleep 61.7$"])

    env["DUNIYA_TURNS"] = "1"
    row, log = os.path.join(d, "row"), os.path.join(d, "order")
    first = go("sleep", "4")
    time.sleep(0.7)
    line = []
    for who in "abcXde":
        line.append(go("sh", "-c", f"echo {who} >>{log}"))
        time.sleep(0.4)
    line[3].kill()  # it dies in the row
    env["DUNIYA_TURN_FIRST"] = "1"
    line.append(go("sh", "-c", f"echo P >>{log}"))
    del env["DUNIYA_TURN_FIRST"]
    for p in [first, *line]:
        p.wait(timeout=60)
    order = open(log).read().replace("\n", "")
    ok(f"who came first goes first, after somebody for whom a person waits; one who died in the row holds nobody up ({order})", order == "Pabcde")
    ok("the row is empty afterwards", os.listdir(row) == [])

    env["DUNIYA_TURNS"] = "2"
    two_env = dict(env, DUNIYA_TURN_PLACES="2")
    wide = subprocess.Popen([sys.executable, turn, "sleep", "3"], env=two_env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(0.7)
    after = go("true")
    time.sleep(0.8)
    ok("a job taking two places blocks another until it finishes", after.poll() is None)
    ok("both places finish cleanly", wide.wait(timeout=20) == 0 and after.wait(timeout=20) == 0)

print("turn: RED" if bad else "turn: GREEN")
sys.exit(bool(bad))
