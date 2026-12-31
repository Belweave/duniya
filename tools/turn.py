#!/usr/bin/env python3
"""Several agents share one machine, and it is somebody's desk. Heavy commands take turns: a few at once, the rest wait.

  tools/turn.py COMMAND...    waits for a free place, runs COMMAND at low priority, gives the place back.
                              Exit: the command's own.
  tools/turn.py               says who is at work.

Heavy: a build, a test run, a gate, planted faults, a picture, a film. tools/check.sh takes a place by itself for all it runs,
and a command started inside a turn does not wait for a second one. The places belong to the machine, not to a checkout.
Who came first goes first. DUNIYA_TURN_FIRST=1 goes before all who wait: for when a person sits there waiting.
A place is a file lock: whoever dies gives it back at once. DUNIYA_TURNS sets how many there are; 2 unless told otherwise.
Planted faults: tools/turn_test.py.
"""
import fcntl, os, signal, subprocess, sys, time

PLACES = int(os.environ.get("DUNIYA_TURNS", "2"))
WANT = max(1, min(PLACES, int(os.environ.get("DUNIYA_TURN_PLACES", "1"))))
ROOM = os.environ.get("DUNIYA_TURN_DIR") or os.path.join(
    os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "duniya", "turns")
NICE = 10


def take(want=1):
    """`want` places that nobody holds, or None. Locks live as long as the files are open, and no child inherits them."""
    held = []
    for n in range(PLACES):
        f = open(os.path.join(ROOM, str(n)), "a+")
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            held.append(f)
            if len(held) == want:
                return held
        except OSError:
            f.close()
    for f in held:
        f.close()
    return None


def stand():
    """A number in the row, locked before it is seen there, so that whoever dies leaves the row at once."""
    row = os.path.join(ROOM, "row")
    os.makedirs(row, exist_ok=True)
    name = f"{0 if os.environ.get('DUNIYA_TURN_FIRST') else 1}-{time.time_ns():020}-{os.getpid()}"
    f = open(os.path.join(ROOM, "new-" + name), "w")
    fcntl.flock(f, fcntl.LOCK_EX)
    os.rename(f.name, os.path.join(row, name))
    return f, os.path.join(row, name)


def is_next(mine):
    """Whether nobody alive stands before me. Those who died there are taken out of the row."""
    row, me = os.path.split(mine)
    for name in sorted(os.listdir(row)):
        if name >= me:
            return True
        try:
            with open(os.path.join(row, name)) as f:
                fcntl.flock(f, fcntl.LOCK_SH | fcntl.LOCK_NB)
                os.unlink(f.name)
        except FileNotFoundError:
            pass
        except OSError:
            return False
    return True


def at_work():
    lines = []
    for n in range(PLACES):
        with open(os.path.join(ROOM, str(n)), "a+") as f:
            try:
                fcntl.flock(f, fcntl.LOCK_SH | fcntl.LOCK_NB)
            except OSError:
                f.seek(0)
                lines.append(f.read().strip() or "starting")
    return lines


def main(command):
    os.makedirs(ROOM, exist_ok=True)
    if not command:
        lines = at_work()
        print(f"turn: {len(lines)} of {PLACES} places taken", *lines, sep="\n  ")
        return 0
    if os.environ.get("DUNIYA_TURN"):
        os.execvp(command[0], command)
    number, mine = stand()
    places = take(WANT) if is_next(mine) else None
    if places is None:
        print("turn: waiting for a place. At work:", *at_work(), sep="\n  ", file=sys.stderr, flush=True)
        began = time.time()
        while places is None:
            time.sleep(1)
            places = take(WANT) if is_next(mine) else None
        print(f"turn: began after {time.time() - began:.0f} s", file=sys.stderr, flush=True)
    os.unlink(mine)
    number.close()
    note = f"{os.getpid()} since {time.strftime('%H:%M')} in {os.getcwd()}: {' '.join(command)[:120]}\n"
    for place in places:
        place.truncate(0)
        place.write(note)
        place.flush()
    child = subprocess.Popen(command, env={**os.environ, "DUNIYA_TURN": "1"},
                             preexec_fn=lambda: os.nice(max(0, NICE - os.nice(0))))
    for s in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(s, lambda n, _: child.send_signal(n))
    signal.signal(signal.SIGINT, signal.SIG_IGN)  # the terminal has told the child too
    code = child.wait()
    return 128 - code if code < 0 else code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
