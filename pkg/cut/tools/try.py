#!/usr/bin/env python3
"""A take, a cut and the way back, tried from the outside: in the yard of a new game, by its own `duniya`, with no window and no sound. Under a minute. FILM.md of a new game is worked through line by line.

  try.py [--keep]    GREEN or RED, a line for each thing; --keep leaves the yard and says where

The program is DUNIYA_BIN, or bin/duniya of this checkout. What asks Bloodshot is left out by name where Bloodshot is not. Drawing wants a Mac with a chip: elsewhere all of it is
left out by name. Exit: 0 all held, 1 not."""
import hashlib, json, os, re, shutil, struct, subprocess, sys, tempfile, time, zlib
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from yard import ROOT, TICKS, do, must, written

BIN = Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin/duniya").resolve()
SMALL = "--size 320x180 --rate 30 --settle 4 --after 12"
bad, left = [], []


def holds(what, ok, more=""):
    print(f"{'ok ' if ok else 'BAD'} {what}{'' if ok else f': {more}'}", flush=True)
    if not ok: bad.append(what)


def refuses(at, line, code, word=""):
    a = do(at, line)
    e = a.get("error") or {}
    holds(f"`{line}` is refused with {code}", not a.get("ok") and e.get("code") == code and word in e.get("what", "") + e.get("next", ""), a if a.get("ok") is None else e or "it was done")


def bloodshot(at, *words):
    """Bloodshot's answer, or None where it is not. Never a word that is only a path: that would open its window."""
    assert words[0] in ("project", "image")
    if not shutil.which("bloodshot"): return None
    r = subprocess.run(["bloodshot", *map(str, words)], cwd=at, capture_output=True, text=True, timeout=60)
    try: return json.loads(r.stdout)
    except ValueError: return {"ok": r.returncode == 0, "said": r.stdout + r.stderr}


def exr(path):
    """An EXR's size and its red, green and blue as half floats: read by nothing of ours."""
    b, i, at = path.read_bytes(), 8, {}
    def name(i): j = b.index(0, i); return b[i:j].decode(), j + 1
    while b[i]:
        n, i = name(i); _, i = name(i); l, = struct.unpack_from("<I", b, i); at[n] = b[i + 4:i + 4 + l]; i += 4 + l
    _, _, w, h = struct.unpack("<4I", at["dataWindow"]); w, h, i = w + 1, h + 1, i + 1
    rows, out = 16 if at["compression"][0] == 3 else 1, []
    for o in struct.unpack_from(f"<{(h + rows - 1) // rows}Q", b, i):
        y, n = struct.unpack_from("<II", b, o); d, m = b[o + 8:o + 8 + n], min(rows, h - y) * w * 6
        if n < m:
            d = bytearray(zlib.decompress(d))
            for k in range(1, m): d[k] = d[k - 1] + d[k] - 128 & 255
            r = bytearray(m); r[::2], r[1::2] = d[:(m + 1) // 2], d[(m + 1) // 2:]; d = r
        out.append(bytes(d))
    return w, h, b"".join(out)


def pictures(project, at):
    """Which file is on at each picture of the cut: of the shots' clips the one on the highest track."""
    doc = json.loads(project.read_text()); out = {}
    for c in sorted(doc["clips"], key=lambda c: c["track"]):
        m = doc["media"][c["src"]]
        if isinstance(m, dict) and m["type"] == "exr_sequence":
            for k in range(c["duration"]): out[c["at"] + k] = (project.parent / m["files"][c["in"] + k]).resolve()
    return [out[k] for k in sorted(out)]


def changed(at, name, a, b):
    f = at / "game/src" / f"{name}.blood"; t = f.read_text(); assert t.count(a) == 1, (a, t.count(a)); f.write_text(t.replace(a, b))


def anew(at): must(at, "load --replace"); return must(at, f"step {TICKS}")["hash"]


def person(doc):
    """What somebody does in the studio: the second shot first and trimmed at both ends, the first after it, another word in a line, a stem turned down, a title over the first shot."""
    clips = {c["id"]: c for c in doc["clips"]}
    for id, at, inside, long in (("rises", 0, 15, 60), ("gate", 60, 0, 90), ("turns", 150, 0, 75), ("stands", 225, 0, 60)):
        first = clips[id]["at"]
        clips[id].update(at=at, duration=long, **{"in": inside})
        for stem in ("around", "happens"): clips[f"{id}.{stem}"].update(at=at, duration=long, **{"in": first + inside})
    clips["line.1"]["at"] = 55
    clips["gate.around"]["gain_db"] = -4
    doc["media"]["line.1"]["text"] = "Nobody must see you."
    doc["media"]["title"] = {"type": "text", "text": "THE GATE", "size": 24}
    doc["clips"].append({"id": "title", "src": "title", "track": 6, "at": 6, "in": 0, "duration": 45})
    return doc


def page(base):
    """FILM.md as a stranger would work through it: each piece of code put where it says, each line typed, in its order."""
    at = base / "film"; subprocess.run([BIN, "new", "film"], cwd=base, check=True, capture_output=True)
    f = lambda n: at / "game/src" / f"{n}.blood"
    said = lambda n: re.findall(r"```(blood|sh)\n(.*?)```", (at / n).read_text(), re.S)
    try:
        # What the page leaves to MORE.md: a field, the line in the feel, and two in the door.
        text = (at / "MORE.md").read_text(); more = [b for _, b in re.findall(r"```(blood)\n(.*?)```", text[text.index("## A scene"):text.index("## Sounds of its own")], re.S)]
        blocks = said("FILM.md"); code = [b for k, b in blocks if k == "blood"]
        changed(at, "game", "/// All that this game remembers.", code[0] + "\n/// All that this game remembers.")
        changed(at, "game", "    gate: f32 = 0.0,\n", "    gate: f32 = 0.0,\n" + more[1]); changed(at, "feel", "    kit.steps(steps, PACE)\n", more[2])
        door = f("door").read_text(); fresh = re.search(r"    fn fresh\(.*\n", door).group(0)
        changed(at, "door", fresh, more[3]); changed(at, "door", "{ g => g.say.clone() }\n", "{ g => g.say.clone() }\n" + more[4] + code[1])
        lines = [x for k, b in blocks if k == "sh" for x in b.strip().split("\n")]
        for x in lines:
            if x.startswith("bloodshot"):
                if not shutil.which("bloodshot"):
                    left.append("the line of FILM.md that is Bloodshot's: the cut is changed by hand in its place")
                    doc = json.loads((at / "out/cut/opening.json").read_text()); clips = {c["id"]: c for c in doc["clips"]}; clips["down"].update(at=48, duration=60, **{"in": 12}); clips["gate"]["at"] = 0
                    (at / "out/cut/mine.json").write_text(json.dumps(doc)); continue
                assert x.startswith("bloodshot project "), x
            # The pictures of the page are those of a film; here they are small, for they are looked at by nobody.
            r = subprocess.run((x + " --size 160x90 --settle 2" if x == "./duniya take" else x), shell=True, cwd=at, capture_output=True, text=True, timeout=90)
            holds(f"FILM.md: `{x[:60]}`", r.returncode == 0 and "FAULT" not in r.stdout, r.stdout[-400:] + r.stderr[-300:])
            last = r.stdout
        holds("FILM.md: the cut comes back in the order that it was given", last.index(".films(GATE, 0.0)") < last.index("films_from(DOWN") and "kit.after(2.0).films_from(DOWN" in last and ", 0.5)" in last, last)
    finally: subprocess.run(["./duniya", "daemon-stop"], cwd=at, capture_output=True)


def main(a):
    began = time.time()
    if sys.platform != "darwin": print("LEFT OUT: all of it, for a take is drawn on a Mac's chip"); return 0
    base = Path(tempfile.mkdtemp(prefix="duniya-cut-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    at = base / "yard"
    try:
        subprocess.run([BIN, "new", "yard"], cwd=base, check=True, capture_output=True)
        must(at, "load"); refuses(at, "take", "no_shots", "kit.scenes")
        written(at, still=True)
        must(at, "load --replace"); must(at, "step 200"); refuses(at, "take", "no_such_tick", "step 489"); refuses(at, "cut", "no_take", "take")
        hash = must(at, f"step {TICKS - 200}")["hash"]
        refuses(at, "take nobody", "no_shot", "`gate`")
        refuses(at, "take --rate 0", "bad_text"); refuses(at, "take --size 1920x1081", "bad_text", "even")
        (at / "out/full").mkdir(parents=True); (at / "out/full/mine.txt").write_text("mine"); refuses(at, f"take --to out/full {SMALL}", "folder_kept", "mine.txt")
        plan = must(at, f"take --plan {SMALL}")
        holds("a plan says how many pictures and how large, and makes nothing", plan["pictures"] == 315 and plan["after"] == 48 and plan["at_most_bytes"] > 315 * 320 * 180 * 6 and not (at / "out/takes").exists(), plan)
        # The take.
        t = must(at, f"take {SMALL}")
        take = at / "out/takes/opening"
        holds("the world is the world of who watched it", must(at, "step 1") and must(at, "rewind 1")["hash"] == hash, hash)
        man = json.loads((take / "take.json").read_text())
        sums = json.loads((take / "picture/manifest.json").read_text())["sha256"]
        holds("every picture is there with its checksum", len(sums) == 315 and all(hashlib.sha256((take / "picture" / n).read_bytes()).hexdigest() == s for n, s in sums.items()))
        w, h, dots = exr(take / "picture/000100.exr")
        holds("another program reads the EXR, and it is no black picture", (w, h) == (320, 180) and len(dots) == 320 * 180 * 6 and sum(x == b"\0\0" for x in (dots[i:i + 2] for i in range(0, len(dots), 2))) < len(dots) / 8)
        events = {e["id"]: e for e in man["events"]}
        holds("lines, sounds and cuts are at their picture", events["line.2"]["source_frame"] == 105 and events["line.2"]["meta"]["who"] == "Mira" and events["cut.turns"]["source_frame"] == 180 and any(e["meta"].get("what") == "chime" and e["source_frame"] == 30 for e in man["events"]), events)
        row = json.loads((take / "camera.json").read_text())["frames"][0]["camera_to_world"]
        r, u, d = ([row[i][k] for i in range(3)] for k in range(3))
        holds("the camera's ways are three at right angles, right-handed, up is up", all(abs(r[(i + 1) % 3] * u[(i + 2) % 3] - r[(i + 2) % 3] * u[(i + 1) % 3] - d[i]) < 1e-5 for i in range(3)) and u[2] > 0.9 and abs(row[2][3] - 1.55) < 0.1, row)
        again = must(at, f"take {SMALL}")
        holds("the same take again draws nothing", again["drawn"] == 0 and again["kept"] == 363, again)
        # What Bloodshot makes of it.
        if shutil.which("bloodshot"):
            got = bloodshot(at, "project", "import-take", take / "take.json", "-o", at / "out/imported.json", "--engine", "linear")
            holds("Bloodshot imports the take as it is, sums and all", got.get("ok") and got["frames"] == 315 and got["audio"] == 3 and got["events"] == len(man["events"]), got)
            bloodshot(at, "image", "exr2png", take / "picture/000100.exr", "--transfer", "srgb", "--out", at / "out/its.png")
            must(at, "status")
            holds("Bloodshot draws the EXR as the screen has it", png(at / "out/its.png") == shown(dots, 320, 180))
        else: left.append("what Bloodshot makes of a take, and of a cut: it is not on this machine")
        # The cut, and what a person does to it.
        c = must(at, "cut"); project = at / "out/cut/opening.json"
        holds("a project of four shots and two lines", c["shots"] == ["gate", "rises", "turns", "stands"] and c["lines"] == 2 and not c["renewed"], c)
        project.write_text(json.dumps(person(json.loads(project.read_text()))))
        mine = pictures(project, at)
        if shutil.which("bloodshot"):
            got = bloodshot(at, "project", "validate", project); holds("Bloodshot says that the cut holds", got.get("ok") and got["frames"] == 285, got)
            got = bloodshot(at, "project", "inspect", project, "--at", "f70")
            on = next((x for x in got.get("active", []) if x["src"] == "gate"), {})
            holds("Bloodshot has the same picture on as we think", on.get("source_frame") == "10" and mine[70] == take / "picture/000010.exr", on)
        # One shot is changed in the game, and taken anew.
        changed(at, "game", ".whips(1.0, 1.8, kit.at(-7.0, 2.6, -4.5))", ".whips(1.0, 1.9, kit.at(-7.0, 2.4, -4.0))")
        anew(at); t = must(at, f"take {SMALL}")
        holds("only the shot that was changed is drawn", 30 <= t["drawn"] <= 87 and t["drawn"] + t["kept"] == 363, t)
        c = must(at, "cut"); doc = json.loads(project.read_text()); clips = {x["id"]: x for x in doc["clips"]}
        holds("what the person did is still there", c["renewed"] and clips["rises"]["at"] == 0 and clips["rises"]["in"] == 15 and clips["gate.around"]["gain_db"] == -4 and doc["media"]["line.1"]["text"] == "Nobody must see you." and doc["media"]["title"]["text"] == "THE GATE", c)
        # Movies to cut by in place of the pictures, under the same cut; and the pictures again.
        refuses(at, f"take {SMALL} --files hevc --light as-lit", "no_movie", "EXR")
        size = sum(x.stat().st_size for x in take.rglob("*") if x.is_file())
        t = must(at, f"take {SMALL} --files hevc"); must(at, "cut"); doc = json.loads(project.read_text()); clips = {x["id"]: x for x in doc["clips"]}
        small = sum(x.stat().st_size for x in take.rglob("*") if x.is_file())
        frames = {n: int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", take / n], capture_output=True, text=True).stdout.strip().strip(",") or 0) for n in ("film.mov", "shots/rises.mov")}
        holds("movies have every picture, those after a cut too, and no picture is left beside them", frames == {"film.mov": 315, "shots/rises.mov": 102} and not list(take.rglob("*.exr")), frames)
        holds("they are a fraction of the pictures", small - 3 * 3200000 < (size - 3 * 3200000) / 8, (small, size))
        holds("the cut is the same one, by movies", doc["media"]["rises"].endswith("shots/rises.mov") and clips["rises"]["in"] == 15 and clips["gate.around"]["gain_db"] == -4 and doc["media"]["title"]["text"] == "THE GATE", doc["media"]["rises"])
        if shutil.which("bloodshot"):
            got = bloodshot(at, "project", "validate", project); holds("Bloodshot says that the cut by movies holds", got.get("ok") and got["frames"] == 285, got)
            got = bloodshot(at, "project", "import-take", take / "take.json", "-o", at / "out/movies.json", "--engine", "metal"); holds("and imports the take of movies", got.get("ok") and got["frames"] == 315, got)
        must(at, f"take {SMALL}"); must(at, "cut"); doc = json.loads(project.read_text())
        holds("and the same one by pictures again", doc["media"]["rises"]["type"] == "exr_sequence" and len(doc["media"]["rises"]["files"]) == 102 and not list(take.rglob("*.mov")), doc["media"]["rises"])
        # The way back.
        b = must(at, "cut-back out/cut/opening.json")
        holds("the title is named with its place, and left out", len(b["left_out"]) == 2 and any('THE GATE' in x and "picture 6" in x for x in b["left_out"]) and b["exact"], b["left_out"])
        game = at / "game/src/game.blood"; text = game.read_text()
        old = text[text.index(f"const {b['in_place_of']}: kit.Scene"):]; old = old[:old.index("\n] }\n") + 5]
        want = pictures(project, at); game.write_text(text.replace(old, b["code"]))
        refuses(at, "cut-back out/cut/nothing.json", "file_failed")
        anew(at); refuses(at, "cut-back out/cut/opening.json", "other_scene", "take")
        n = must(at, f"take {SMALL} --to out/takes/back")
        got = [at / "out/takes/back/picture" / f"{k:06}.exr" for k in range(n["pictures"])]
        off = [k for k in range(min(len(got), len(want))) if got[k].read_bytes() != want[k].read_bytes()]
        holds("the scene that came back is the cut, picture for picture", len(got) == len(want) == 285 and not off, f"{len(got)} and {len(want)} pictures, {len(off)} are other ones, the first {off[:5]}")
        words = {(e["meta"].get("words"), e["source_frame"]) for e in json.loads((at / "out/takes/back/take.json").read_text())["events"] if e["kind"] == "line"}
        holds("and so are its lines", words == {("Nobody must see you.", 55), ("Then why are we here?", 105)}, words)
        page(base)
        # In the light another number: all of it is drawn.
        changed(at, "light", "exposure: 1.5", "exposure: 1.7"); anew(at)
        t = must(at, f"take stands {SMALL} --to out/takes/one"); u = must(at, f"take stands {SMALL} --to out/takes/two")
        same = subprocess.run(["diff", "-rq", at / "out/takes/one", at / "out/takes/two"], capture_output=True, text=True).stdout
        holds("one shot by itself, twice, is the same files to the byte", t["pictures"] == 60 and t["drawn"] == 72 and not same, same)
        holds("another light is another picture", (at / "out/takes/one/picture/000000.exr").read_bytes() != got[225].read_bytes())
    finally:
        subprocess.run(["./duniya", "daemon-stop"], cwd=at, capture_output=True)
        if "--keep" in a: print(f"kept: {at}")
        else: shutil.rmtree(base)
    for x in left: print(f"LEFT OUT: {x}")
    print(f"{'RED: ' + '; '.join(bad) if bad else 'GREEN'}, {time.time() - began:.0f} s"); return 1 if bad else 0


def shown(dots, w, h):
    """The half floats as a screen has them, in the order of a picture."""
    lut = [round((x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055) * 255) for x in (min(max(struct.unpack("<e", struct.pack("<H", k))[0], 0), 1) for k in range(0x7C00))] + [0] * 0x8400
    out = bytearray(w * h * 3)
    for y in range(h):
        for c in range(3): out[y * w * 3 + 2 - c:(y + 1) * w * 3:3] = bytes(lut[k] for k in struct.unpack_from(f"<{w}H", dots, (y * 3 + c) * w * 2))
    return bytes(out)


def png(path):
    """A PNG's red, green and blue, by ffmpeg."""
    return subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
