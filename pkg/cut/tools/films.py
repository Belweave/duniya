#!/usr/bin/env python3
"""The opening of `yard.py` as somebody cut it in Bloodshot, beside the same cut brought back into the game and filmed there. No window, no sound out loud.

  films.py DIR    DIR/cut.mp4 and DIR/game.mp4, a strip of each (cut.png, game.png), both strips over one another (both.png), and what.txt

The cut's pictures are decoded and its sound is mixed by Bloodshot, by the project that it changed; ffmpeg only puts them together, for the released 0.1.1 cannot render. So the
title over the first shot is NOT in cut.mp4. The program is DUNIYA_BIN, or bin/duniya of this checkout. It wants ffmpeg and Bloodshot. Exit: 0 all were made."""
import concurrent.futures, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib
from yard import ROOT, TICKS, must, written
trial = importlib.import_module("try")

BIN = trial.BIN
LOOK = "--size 1280x720 --rate 30"
OPS = [
    # The second shot first and the first behind it, each with its sound; half a second off the end of the third, and what follows moves up; a title over the first.
    *({"op": "set", "id": i + s, "fields": {"at": at}} for i, at in (("rises", 0), ("gate", 90)) for s in ("", ".around", ".happens")),
    *({"op": "set", "id": "turns" + s, "fields": {"duration": 60}} for s in ("", ".around", ".happens")),
    *({"op": "set", "id": "stands" + s, "fields": {"at": 240}} for s in ("", ".around", ".happens")),
    {"op": "set", "id": "line.1", "fields": {"at": 105}}, {"op": "set", "id": "line.2", "fields": {"at": 15}},
    {"op": "generate", "id": "title", "source": {"type": "text", "text": "THE GATE", "size": 96}},
    {"op": "add", "clip": {"id": "title", "src": "title", "track": 6, "at": 12, "in": 0, "duration": 60}},
]


def ff(*w): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *map(str, w)], check=True)


def drawn(at, files, to):
    """The EXRs as a screen shows them, by Bloodshot's own reader."""
    to.mkdir()
    def one(k): subprocess.run(["bloodshot", "image", "exr2png", str(files[k]), "--transfer", "srgb", "--out", str(to / f"{k:05}.png")], cwd=at, check=True, capture_output=True)
    with concurrent.futures.ThreadPoolExecutor(4) as pool: list(pool.map(one, range(len(files))))


def film(pictures, sound, to): ff("-framerate", 30, "-i", pictures / "%05d.png", *sound, "-c:v", "libx264", "-crf", 18, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", to)
def strip(pictures, n, to): ff("-i", pictures / "%05d.png", "-vf", f"select='not(mod(n,{n // 10}))',scale=320:-1,tile=5x2", "-frames:v", 1, "-update", 1, to)


def main(a):
    if not a or a[0].startswith("-") or not shutil.which("bloodshot"): print(__doc__); return 2
    out = Path(a[0]).resolve(); out.mkdir(parents=True, exist_ok=True)
    base = Path(tempfile.mkdtemp(prefix="duniya-cut-films-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve(); at = base / "yard"
    said = lambda *w: trial.bloodshot(at, "project", *w)
    try:
        subprocess.run([BIN, "new", "yard"], cwd=base, check=True, capture_output=True); written(at)
        trial.anew(at); t = must(at, f"take {LOOK}"); must(at, "cut")
        project = at / "out/cut/mine.json"
        r = said("apply", at / "out/cut/opening.json", "-o", project, "--ops", json.dumps(OPS)); assert r.get("ok"), r
        r = said("validate", project); assert r.get("ok"), r
        want = trial.pictures(project, at); drawn(at, want, base / "cut")
        r = said("loudness", project, "--master-out", at / "out/cut/mix.wav"); assert r.get("ok"), r
        film(base / "cut", ["-i", at / "out/cut/mix.wav"], out / "cut.mp4"); strip(base / "cut", len(want), out / "cut.png")
        b = must(at, "cut-back out/cut/mine.json")
        game = at / "game/src/game.blood"; text = game.read_text(); old = text[text.index("const OPENING: kit.Scene"):]; old = old[:old.index("\n] }\n") + 5]
        game.write_text(text.replace(old, b["code"])); trial.anew(at)
        n = must(at, f"take {LOOK} --after 0 --to out/takes/back"); back = at / "out/takes/back"
        drawn(at, [back / "picture" / f"{k:06}.exr" for k in range(n["pictures"])], base / "game")
        stems = [x for s in ("around", "happens", "voices") for x in ("-i", back / f"sound/{s}.wav")]
        film(base / "game", [*stems, "-filter_complex", "[1:a][2:a][3:a]amix=inputs=3:normalize=0[a]", "-map", "0:v", "-map", "[a]"], out / "game.mp4"); strip(base / "game", n["pictures"], out / "game.png")
        ff("-i", out / "cut.png", "-i", out / "game.png", "-filter_complex", "vstack", "-update", 1, out / "both.png")
        # The cameras, number by number: the rain falls elsewhere, and the picture is no judge of them.
        row = lambda p, k: json.loads((p / "camera.json").read_text())["frames"][k]["camera_to_world"]
        cams = {p: json.loads((p / "camera.json").read_text())["frames"] for p in (at / "out/takes/opening", back)}
        same = sum(cams[at / "out/takes/opening"][int(f.stem)]["camera_to_world"] == cams[back][k]["camera_to_world"] for k, f in enumerate(want) if f.parent.name == "picture")
        what = [f"{t['pictures']} pictures taken, {len(want)} in the cut, {n['pictures']} in the game's own film of it", f"cameras the same to the last bit: {same} of {len(want)}", "left out of the scene: " + "; ".join(b["left_out"]), "", "the scene as it came back:", "", b["code"]]
        (out / "what.txt").write_text("\n".join(what)); print("\n".join(what[:3]))
        return 0 if len(want) == n["pictures"] == same else 1
    finally:
        subprocess.run(["./duniya", "daemon-stop"], cwd=at, capture_output=True); shutil.rmtree(base)


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
