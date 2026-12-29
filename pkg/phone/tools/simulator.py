"""The simulator that the checks of `pkg/phone` use: one of their own, so that nobody else's is touched, and with no window. It is started when it is needed and stopped
by whoever started it. A simulator has this Mac's own chip and processor: it says whether a thing works and what comes out, and nothing of how fast a phone is."""
import json, os, subprocess, sys, time
from pathlib import Path

NAME = "Duniya phone"
# 1179 by 2556 dots, three to a point.
KIND = "com.apple.CoreSimulator.SimDeviceType.iPhone-15-Pro"


class NoSimulator(Exception): pass


def simctl(*a, env=None, timeout=600, need=True):
    r = subprocess.run(["xcrun", "simctl", *map(str, a)], capture_output=True, text=True, timeout=timeout, env=dict(os.environ, **{f"SIMCTL_CHILD_{k}": v for k, v in (env or {}).items()}))
    if need and r.returncode: raise NoSimulator(f"`simctl {a[0]}` failed: {(r.stderr or r.stdout).strip()[-400:]}")
    return r


class Simulator:
    """`with Simulator() as s`: a simulator that runs."""
    def __enter__(self):
        if sys.platform != "darwin": raise NoSimulator("this is no Mac")
        # Booting one takes every processor for minutes: a machine that is somebody's desk can say no, for all its checkouts, by an empty file of this name.
        no = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "duniya/no-simulator"
        if no.exists(): raise NoSimulator(f"left out on this machine, by {no}")
        try: listed = json.loads(simctl("list", "--json", timeout=120).stdout)
        except (OSError, ValueError, subprocess.TimeoutExpired) as e: raise NoSimulator(f"Xcode's simulator does not answer: {e}")
        systems = [r["identifier"] for r in listed["runtimes"] if r.get("isAvailable") and ".iOS-" in r["identifier"]]
        if not systems: raise NoSimulator("Xcode has no iOS to simulate: `xcodebuild -downloadPlatform iOS` gets one")
        ours = [d for r in systems for d in listed["devices"].get(r, []) if d["name"] == NAME]
        self.id, state = (ours[0]["udid"], ours[0]["state"]) if ours else (simctl("create", NAME, KIND, systems[-1]).stdout.strip(), "Shutdown")
        self.started = state != "Booted"
        if self.started: simctl("boot", self.id, need=state != "Booting")
        simctl("bootstatus", self.id)
        return self

    def __exit__(self, *_):
        if self.started and not os.environ.get("DUNIYA_SIMULATOR_STAYS"): simctl("shutdown", self.id, need=False)

    def run(self, program, words="", **env):
        """A bare program, with no window: its output and its errors."""
        return simctl("spawn", self.id, program, env={"DUNIYA_WORDS": words, **env}, need=False)


def clean(): simctl("delete", NAME, need=False)
