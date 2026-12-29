#!/usr/bin/env python3
"""Every recipe of skills/duniya/references/recipes.md, looks.md, drives.md and places.md, put into a new yard as the page says, and each looked at.

  recipes.py [--keep DIR] [--each] [--page NAME]
    --keep DIR   the pictures go there, one named by each recipe (else to a scratch folder that is removed when all held)
    --page NAME  only those of one page: recipes, looks, drives or places
    --each       a yard for each recipe alone, which takes longer; without it all go into one yard, one after the other

DUNIYA_BIN names a program that is built already; without it bin/duniya of this folder is taken. No window, no sound.
The last line is GREEN or RED. Exit: 0 all held, 1 not, 2 it could not be begun."""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PAGES = [ROOT / "skills/duniya/references" / n for n in ("recipes.md", "looks.md", "drives.md", "places.md")]
PROGRAM = Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin/duniya")
MAC = sys.platform == "darwin"
red = []


def hold(what, is_so, more=""):
    print(f"   {'ok' if is_so else 'NO'}: {what}{'' if is_so else ' -- ' + str(more)[:600]}", flush=True)
    if not is_so: red.append(what)
    return is_so


def recipes(page):
    """(name, [(file, place, code)], [command], [a file to be copied into the game]) of each part of the page that has code."""
    for part in re.split(r"^## ", page.read_text(), flags=re.M)[1:]:
        name = re.sub(r"[^a-z]+", "-", part.split("\n", 1)[0].lower()).strip("-")
        code = re.findall(r"^`(\w+\.blood)`, ([^\n]+):\n\n```blood\n(.*?)^```", part, re.M | re.S)
        if len(re.findall(r"^```blood", part, re.M)) != len(code): hold(f"each block of `{name}` says where it goes", False)
        copied = re.findall(r"^cp (drives/\w+\.blood) game/src/$", part, re.M)
        shell = [l[len("./duniya "):] for t in re.findall(r"^```sh\n(.*?)^```", part, re.M | re.S) for l in t.splitlines() if l.startswith("./duniya ")]
        if code: yield name, code, shell, copied


def put(old, place, code):
    """The text of a file with a block at the place that the page names."""
    after = {"into `let all`": "let all: Vec<kit.Piece> = [\n", "into `pieces`": "    pieces: [\n", "into `lamps`": "    lamps: [\n", "into `effects`": "    effects: [\n", "into `changes`": "    changes: [\n", "into `forms`": "    let out: Vec<kit.Piece> = []\n", "into `shown`": "    let all: Vec<kit.Shown> = []\n"}.get(place)
    if after: return old.replace(after, after + code, 1)
    if place == "above `kit.Level {`": return old.replace("    kit.Level {\n", code + "    kit.Level {\n", 1)
    if place == "into `kit.Level`": return old.replace("    kit.Level {\n", "    kit.Level {\n" + code, 1)
    if place == "a new file": return code
    if place == "into `LIGHT`": return old.replace("pub const LIGHT: kit.Light = kit.Light {\n", "pub const LIGHT: kit.Light = kit.Light {\n" + code, 1)
    if place == "above `LIGHT`": return old.replace("pub const LIGHT: kit.Light", code + "pub const LIGHT: kit.Light", 1)
    if place == "into the look": return old.replace("const NIGHT: kit.Look = kit.Look {\n", "const NIGHT: kit.Look = kit.Look {\n" + code, 1)
    if place == "into `table`": return re.sub(r"(\nfn table\(.*?\n)\}\n", lambda m: m.group(1) + code + "}\n", old, count=1, flags=re.S)
    if place == "into `State`": return re.sub(r"(pub struct State \{\n.*?)\}\n", lambda m: m.group(1) + code + "}\n", old, count=1, flags=re.S)
    if place == "at the end of `happens`": return re.sub(r"(\nfn happens\(.*?\n)\}\n", lambda m: m.group(1) + code + "}\n", old, count=1, flags=re.S)
    return old


def main(a):
    if not PROGRAM.is_file(): print(f"RED: there is no {PROGRAM}: build it, or name one in DUNIYA_BIN"); return 2
    base = Path(tempfile.mkdtemp(prefix="duniya-recipes-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    kept = Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else base / "pictures"
    kept.mkdir(parents=True, exist_ok=True)
    env, made, count = dict(os.environ, DUNIYA_QUIET_S="120"), [], 0

    def do(at, line):
        r = subprocess.run(["./duniya", *line.split(), "--json"], cwd=at, env=env, capture_output=True, text=True)
        try: return json.loads(r.stdout)
        except ValueError: return {"ok": False, "error": r.stdout + r.stderr}

    def yard(name):
        r = subprocess.run([PROGRAM, "new", name, "--json"], cwd=base, env=env, capture_output=True, text=True)
        if not hold(f"new `{name}`", r.returncode == 0, r.stdout + r.stderr): return None
        made.append(base / name)
        # The files the recipe of a model names, made in code: nobody's are needed.
        (base / name / "props").mkdir()
        for own, of in (("keeper", "figure"), ("chest", "crate"), ("cart", "cart")): shutil.copy(base / f"models/{of}.glb", base / name / f"props/{own}.glb")
        hold("it loads", do(base / name, "load").get("ok"))
        return base / name

    b = subprocess.run(["blood", "build", "--release", "props.maker.main", "-o", base / "made"], cwd=ROOT, capture_output=True, text=True)
    if not hold("the maker of models builds", b.returncode == 0, b.stdout + b.stderr): return 1
    subprocess.run([base / "made", base / "models", "512"], capture_output=True)
    try:
        at, last = None, None
        wanted = a[a.index("--page") + 1] if "--page" in a else ""
        for page, name, code, shell, copied in ((p, *r) for p in PAGES if wanted in ("", p.stem) for r in recipes(p)):
            # A page has a yard of its own: the looks of the second stand in the light of none of the first. Those of `places` are whole games, and each has one.
            if at is None or "--each" in a or page != last or page.stem == "places": at = yard(name)
            last = page
            if at is None: return 1
            print(f"== {name}", flush=True)
            for f in copied: shutil.copy2(at / f, at / "game/src" / Path(f).name)
            for file, place, block in code:
                p = at / "game/src" / file
                old = p.read_text() if p.is_file() else ""; new = put(old, place, block)
                hold(f"a block goes into {file}, {place}", new != old)
                p.write_text(new)
            s = do(at, "swap").get("result") or {}
            hold("it builds and runs", s.get("how") in ("swapped", "carried", "restarted", "kept"), s.get("why") or s)
            if not any(l.startswith("look") for l in shell): hold("the recipe has a look", False)
            looks = 0
            for line in shell:
                q = do(at, line); r = q.get("result") or {}; lit = r.get("lit") or {}
                if not hold(line, q.get("ok"), q) or not line.startswith("look"): continue
                looks += 1
                if MAC:
                    hold(f"it is lit: {lit.get('says', '').split(';')[0]}", r.get("drawn_by") == "deferred" and 8 < lit.get("mean", 0) < 150 and lit.get("burnt", 1) < 0.05, lit)
                    hold("and asks no more than a frame bears", lit.get("asks") == [], lit.get("asks"))
                    shutil.copy2(lit["full"], kept / f"{name}{'' if looks == 1 else f'-{looks}'}.png")
            count += looks > 0
        hold("the page has its recipes", count >= ({"looks": 6, "drives": 7, "places": 3}.get(wanted, 8)), count)
    finally:
        for g in made: subprocess.run(["./duniya", "daemon-stop"], cwd=g, env=env, capture_output=True)
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    shutil.rmtree(base)
    print(f"GREEN: {count} recipes were built and drawn{f', pictures in {kept}' if '--keep' in a else ''}"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
