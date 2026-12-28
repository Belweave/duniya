#!/usr/bin/env python3
"""Films of the four shots of `yard.py`, each beside the same move with nobody holding it, and a strip of frames of each. No window, no sound.

  films.py DIR [NAME]     DIR/NAME.mp4 (left: held; right: held by nobody), DIR/NAME.png (the strip) and DIR/NAME.txt (what `shots` says of it)

The program is DUNIYA_BIN, or bin/duniya of this checkout. It wants ffmpeg. Exit: 0 all were made and none has a fault, 1 not."""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from yard import ROOT, SHOTS, do, written

BIN = Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin/duniya").resolve()


def main(a):
    if not a or a[0].startswith("-"): print(__doc__); return 2
    out, only, bad = Path(a[0]).resolve(), a[1] if len(a) > 1 else "", 0
    out.mkdir(parents=True, exist_ok=True)
    base = Path(tempfile.mkdtemp(prefix="duniya-films-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    subprocess.run([BIN, "new", "yard"], cwd=base, check=True, capture_output=True)
    at = base / "yard"
    try:
        for name, (what, ticks, _) in SHOTS.items():
            if only not in ("", name): continue
            for steady in (False, True):
                written(at, name, steady)
                do(at, "load --replace"); do(at, f"step {ticks}")
                do(at, f"film out/{'bare' if steady else 'held'}.mp4 --ticks {ticks}")
                if steady: continue
                said = subprocess.run(["./duniya", "shots"], cwd=at, capture_output=True, text=True).stdout
                said = said[said.index("result:\n") + 8:said.index("\nnext:")]
                (out / f"{name}.txt").write_text(f"{what}\n{said}\n"); print(f"== {name}: {what}\n{said}", flush=True)
                bad += "FAULT" in said
            two = ["-i", at / "out/held.mp4", "-i", at / "out/bare.mp4"]
            ff = lambda *w: subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *map(str, w)], check=True)
            ff(*two, "-filter_complex", "hstack=inputs=2", "-an", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out / f"{name}.mp4")
            # Eight moments, the held one over the bare one.
            every = max(1, ticks // 2 // 8)
            ff(*two, "-filter_complex", f"[0]select='not(mod(n,{every}))',scale=480:-1,tile=8x1[a];[1]select='not(mod(n,{every}))',scale=480:-1,tile=8x1[b];[a][b]vstack", "-frames:v", "1", "-update", "1", out / f"{name}.png")
    finally:
        subprocess.run(["./duniya", "daemon-stop"], cwd=at, capture_output=True); shutil.rmtree(base)
    print(f"{'RED: a shot has a fault' if bad else 'GREEN'}: in {out}"); return 1 if bad else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
