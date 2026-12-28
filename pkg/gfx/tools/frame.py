"""The checks and the table of frame.sh. It runs the built proof program and judges what that printed.

What a part costs is the whole frame with it less the whole frame without it, over the same quarter of a second of the
camera's walk, within one run. A pass's own timing marks are not used for that: Metal lays passes over each other in time.
"""
import os, re, subprocess, sys, time

LINES = {  # chapter 13, section 2: milliseconds on an Apple M3 at 1280x832 shown at 2560x1664
    "G-buffer, clusters and lighting": 4.0,
    "shadows": 1.8,
    "fog": 0.9,
    "reflections": 0.9,
    "transparents": 0.7,
    "upscale": 3.1,
    "last pass": 1.3,
    "occlusion": 0.8,
    # These two have no line of their own: the march is part of the lighting and the soft edge of the shadows, whose lines have the room.
    "contact": 1.0,
    "soft-shadows": 1.0,
}
WHOLE = 13.5  # the sum of the lines above: what of the frame's 15.5 is drawn here
QUIET_LOAD, QUIET_CHIP, PATIENCE = 4.0, 25, 180
PASSES = ["clusters", "shadow maps", "gbuffer", "fog fill", "fog sum", "reflections", "lighting", "transparents", "upscale", "tone map", "occlusion", "bloom"]
PARTS = ["fog", "reflections", "pools", "transparents"]
# These darken little of a picture, and that plainly: they are held by how many dots in a thousand they change.
SHADE = {"shadows": 4.0, "contact": 1.7, "soft-shadows": 1.8, "occlusion": 5.0}

failed = []


def check(name, ok, detail):
    print(f"{'yes' if ok else 'NO '}  {name}: {detail}")
    if not ok:
        failed.append(name)


def fields(line):
    return {k: v.strip('"') for k, v in re.findall(r'(\w+)=("[^"]*"|\S+)', line)}


def run(*args):
    p = subprocess.run([PROOF, "frame", *args], capture_output=True, text=True)
    if p.returncode not in (0, 3):
        print((p.stdout[-400:] + p.stderr[-400:]).strip())
        print(f"RED: the proof program stopped with {p.returncode}")
        sys.exit(1)
    return [fields(l) for l in p.stdout.splitlines()]


def chip_busy():
    """Per cent, or -1 where nobody says."""
    try:
        text = subprocess.run(["ioreg", "-r", "-d", "1", "-c", "IOAccelerator"], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.TimeoutExpired):
        return -1
    m = re.search(r'"Device Utilization %"=(\d+)', text)
    return int(m.group(1)) if m else -1


def quiet():
    """Waits for two quiet looks one after the other. What it saw last, and whether that was quiet."""
    began, good = time.time(), 0
    while True:
        load, busy = os.getloadavg()[0], chip_busy()
        good = good + 1 if load <= QUIET_LOAD and busy <= QUIET_CHIP else 0
        if good == 2 or time.time() - began > PATIENCE:
            return load, busy, good == 2
        time.sleep(3)


def median(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else float("nan")


def machine():
    def out(*cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()
        except OSError:
            return ""
    blood = out("blood", "--version").splitlines()
    system = f"macOS {out('sw_vers', '-productVersion')}" if sys.platform == "darwin" else out("uname", "-sr")
    return f"{out('sysctl', '-n', 'hw.model')} {system}, {blood[0] if blood else 'blood ?'}, bgpu v0.1.3"


def pictures(small):
    got = {f["off"]: f for f in run("parts", *(["--small"] if small else []))}
    whole = got["all"]
    print(f"\n{whole['chip']}, {machine()}\n{whole['triangles']} triangles in the picture and {whole['cast_triangles']} in shadow maps, "
          f"{whole['things']} things of which {whole['moving']} move, {whole['lamps']} lamps, {whole['held']} shadow maps, {whole['particles']} particles\n")
    check("picture", whole["check"] == "ok", f"{whole['file']} is {whole['check']}, mean brightness {float(whole['luma']):.0f} of 255")
    if whole["check"] != "ok":
        return whole
    full = int(whole["triangles"]) >= 200000 and int(whole["lamps"]) >= 24 and whole["held"] == "3" and int(whole["moving"]) >= 5
    check("full", full, "at least 200000 triangles, 24 lamps, 3 shadow maps and 5 moving things are in it" if full else "too little is in it")
    # What no part of may be missing: a part that is on and changes nothing was not drawn.
    # Two pictures of one setting may differ a little, by what MetalFX keeps over a cut: that much is no part's doing.
    least = {"fog": 5.0, "reflections": 0.5, "pools": 0.5, "transparents": 0.5}
    again = float(got["again"]["changes"])
    check("again", again <= 0.2, f"the same moment drawn a second time differs by {again:.2f} steps of a byte a dot (0.2 at most)")
    for part in PARTS:
        name = "glass" if part == "transparents" else "rain" if part == "pools" else part
        changes = float(got[part]["changes"])
        floor = max(least[part], 3.0 * min(again, 0.2))  # over 0.2 "again" is red by itself
        check(name, changes >= floor, f"without it the picture differs by {changes:.2f} steps of a byte a dot ({floor:.2f} at least)")
    alike = float(got["again"]["plainly"])
    for part, least in SHADE.items():
        if part == "soft-shadows" and "shadows" in failed:
            print("..   soft-shadows: not looked at, for there are no shadows")
            continue
        dots, floor = float(got[part]["plainly"]), max(least, 1.5 * min(alike, 5.0))
        check(part, dots >= floor, f"without it {dots:.2f} dots in a thousand are plainly another ({floor:.2f} at least; {alike:.2f} of the same moment drawn again)")
    want = "metalfx" if "(Metal)" in whole["chip"] else "own: MetalFX is only on Metal"
    check("upscale", whole["enlarged"] == want, whole["enlarged"])
    # As many as the program's own list has, after every setting: none is made while frames are drawn.
    listed = {f["listed"] for f in got.values()}
    steady = len(listed) == 1 and {f["pipelines"] for f in got.values()} == listed
    check("steady", steady, "pipelines after each setting: " + ", ".join(f["pipelines"] for f in got.values()) + "; listed: " + ", ".join(sorted(listed)))
    return whole


def times():
    """The table. Returns False if the machine was not quiet and nothing was judged."""
    load, busy, still = quiet()
    if not still:
        print(f"\ntimes NOT JUDGED: load {load:.2f} and the chip {busy}% busy after {PATIENCE} s of waiting for {QUIET_LOAD} and {QUIET_CHIP}%")
        return False
    rows = run("time")
    after = os.getloadavg()[0]
    by = {}
    for r in rows:
        by.setdefault(r["off"], {}).setdefault(r["round"], []).append(r)
    rounds = sorted(by["all"])
    chip = {off: {n: median([float(f["chip"]) for f in one]) for n, one in of.items()} for off, of in by.items()}
    def without(off, base="all"):
        return median([chip[base][n] - chip[off][n] for n in rounds])
    whole = [r for r in rows if r["off"] == "all"]
    def mark(i, off="all"):
        return median([float(r["passes"].split(",")[i]) for r in rows if r["off"] == off])
    cost = {"upscale": mark(8), "last pass": mark(9)}
    cost["G-buffer, clusters and lighting"] = median([chip["extras"][n] for n in rounds]) - mark(8, "extras") - mark(9, "extras")
    for part in ("shadows", "fog", "reflections", "transparents", "occlusion", "contact", "soft-shadows"):
        cost[part] = without(part)
    everything = median([float(r["chip"]) for r in whole])
    print(f"\nmilliseconds of the chip, medians of {len(whole)} frames a setting in {len(rounds)} rounds; load {load:.2f} before and {after:.2f} after, "
          f"the chip {busy}% busy before\n\n| Part | ms | its line |\n|---|---|---|")
    for name, line in LINES.items():
        print(f"| {name} | {cost[name]:.2f} | {line} |")
    print(f"| **the whole frame** | **{everything:.2f}** | {WHOLE} |")
    worst = sorted(float(r["chip"]) for r in whole)[int(len(whole) * 0.99)]
    print(f"\nof the transparents the pools are {without('pools'):.2f}; the 99th of 100 frames took {worst:.2f}")
    print("the passes' own marks, which overlap: " + ", ".join(f"{p} {mark(i):.2f}" for i, p in enumerate(PASSES)) + "\n")
    # Somebody else on the chip shows as frames far from the median, or as a part that costs less than nothing.
    if after > QUIET_LOAD * 1.25 or worst > everything * 1.25 or min(cost.values()) < 0:
        print(f"times NOT JUDGED: something else was on the machine during the run (load {after:.2f} after, the 99th frame {worst / everything:.2f} times the median)")
        return False
    for name, line in LINES.items():
        check(f"time of {name}", cost[name] <= line, f"{cost[name]:.2f} of {line} ms")
    check("time of the whole", everything <= WHOLE, f"{everything:.2f} of {WHOLE} ms")
    return True


def encoded(path, frames, *args):
    """One film from the proof program, joined by ffmpeg."""
    draw = subprocess.Popen([PROOF, "frame", "film", *args], stdout=subprocess.PIPE)
    join = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "2560x1664", "-framerate", "60", "-i", "-",
                           "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", path], stdin=draw.stdout)
    draw.stdout.close()
    return draw.wait() == 0 and join.returncode == 0 and frames_of(path) == frames


def frames_of(path):
    seen = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    return int(seen) if seen.isdigit() else -1


def film():
    """The walk with everything; and a camera that turns quickly, with the rain two ways: in the world, and fixed to the
    camera as sheets before it would be, whose picture is the same whatever the camera does."""
    out = "pkg/gfx/out/"
    ok = encoded(out + "frame.mp4", 480)
    check("film", ok, f"{out}frame.mp4, 480 frames at 60 a second, silent")
    ok = encoded(out + "frame-turn-rain-in-world.mp4", 180, "--seconds", "3", "--turn")
    check("film of the turn", ok, f"{out}frame-turn-rain-in-world.mp4, 180 frames")
    dry, rain, both = out + "film-dry.mp4", out + "film-rain-alone.mp4", out + "frame-turn-rain-on-camera.mp4"
    ok = encoded(dry, 180, "--seconds", "3", "--turn", "--pools", "6") and encoded(rain, 180, "--seconds", "3", "--rain-alone")
    ok = ok and subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", dry, "-i", rain, "-filter_complex", "[0]format=gbrp[a];[1]format=gbrp[b];[a][b]blend=all_mode=screen,format=yuv420p",
                                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-movflags", "+faststart", both]).returncode == 0
    check("film of the turn with the rain on the camera", ok and frames_of(both) == 180, f"{both}, 180 frames, laid together from film-dry.mp4 and film-rain-alone.mp4 beside it")


def main():
    known = {"--no-time", "--film", "--small"}
    for a in sys.argv[2:]:
        if a not in known:
            print(f"frame.sh: unknown option {a}")
            sys.exit(2)
    judged = True
    if "--film" in sys.argv:
        film()
    else:
        whole = pictures("--small" in sys.argv)
        if "--no-time" in sys.argv or "--small" in sys.argv:
            print("times: not asked for")
        elif whole["chip"] != "Apple M3 (Metal)":
            print(f"times: the lines are an Apple M3's and this is {whole['chip']}; not run")
        elif not failed:
            judged = times()
    print(f"\n{'RED: ' + ', '.join(failed) if failed else 'GREEN' if judged else 'NOT JUDGED: the pictures passed, the times wait for a quiet machine'}")
    sys.exit(1 if failed else 0 if judged else 3)


PROOF = sys.argv[1]
main()
