#!/usr/bin/env python3
"""Every recipe of skills/duniya/references/recipes.md, looks.md, drives.md, places.md, minds.md and ways.md, and every page of docs/how, put into a new yard as the page says, and each looked at.

  recipes.py [--keep DIR] [--each] [--page NAME] [--leave]
    --keep DIR   the pictures go there, one named by each recipe (else to a scratch folder that is removed when all held)
    --page NAME  only those of one page: recipes, looks, drives, places, minds or ways; or `how` for all of docs/how, or one of it, as jump
    --leave      the yards stay where they are, to go on in by hand
    --each       a yard for each recipe alone, which takes longer; without it all go into one yard, one after the other

DUNIYA_BIN names a program that is built already; without it bin/duniya of this folder is taken. No window, no sound.
The last line is GREEN or RED. Exit: 0 all held, 1 not, 2 it could not be begun."""
import concurrent.futures, json, math, os, re, shlex, shutil, struct, subprocess, sys, tempfile, threading, wave

from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from touch import draw_guard as _draw_guard

ROOT = Path(__file__).resolve().parents[3]
PAGES = [ROOT / "skills/duniya/references" / n for n in ("recipes.md", "looks.md", "drives.md", "places.md", "minds.md", "ways.md")]
HOW = sorted(p for p in (ROOT / "docs/how").glob("*.md") if p.name != "README.md")
PROGRAM = Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin/duniya")
MAC = sys.platform == "darwin"
red = []
_lock = threading.Lock()


def hold(what, is_so, more="", pfx=""):
    with _lock:
        print(f"   {'ok' if is_so else 'NO'}: {pfx}{what}{'' if is_so else ' -- ' + str(more)[:900]}", flush=True)
        if not is_so: red.append(pfx + what)
    return is_so


def recipes(page):
    """(name, [(file, place, code)], [command], [a file to be copied into the game]) of each part of the page that has code."""
    # A page of docs/how is one recipe, from its title on.
    for part in [page.read_text()[2:]] if page in HOW else re.split(r"^## ", page.read_text(), flags=re.M)[1:]:
        name = re.sub(r"[^a-z]+", "-", part.split("\n", 1)[0].lower()).strip("-")
        code = re.findall(r"^`(\w+\.blood)`, ([^\n]+):\n\n```blood\n(.*?)^```", part, re.M | re.S)
        # A page of docs/how has all of its code in one block, and a comment before each piece says where it goes.
        if page in HOW: code = [(f, p, c.strip("\n") + "\n") for b in re.findall(r"^```blood\n(.*?)^```", part, re.M | re.S) for f, p, c in re.findall(r"^// (\w+\.blood), ([^\n]+):\n(.*?)(?=^// \w+\.blood, |\Z)", b, re.M | re.S)]
        elif len(re.findall(r"^```blood", part, re.M)) != len(code): hold(f"each block of `{name}` says where it goes", False)
        copied = re.findall(r"^cp ((?:drives|minds)/\w+\.blood) game/src/$", part, re.M)
        shell = [l[len("./duniya "):] for t in re.findall(r"^```sh\n(.*?)^```", part, re.M | re.S) for l in t.splitlines() if l.startswith("./duniya ")]
        if code or page in HOW: yield name, code, shell, copied


def put(old, place, code):
    """The text of a file with a block at the place that the page names."""
    after = {"into `let all`": "let all: Vec<kit.Piece> = [\n", "into `pieces`": "    pieces: [\n", "into `lamps`": "    lamps: [\n", "into `effects`": "    effects: [\n", "into `changes`": "    changes: [\n", "into `forms`": "    let out: Vec<kit.Piece> = []\n", "into `shown`": "    let all: Vec<kit.Shown> = []\n"}.get(place)
    if after: return old.replace(after, after + code, 1)
    if place == "above `kit.Level {`": return old.replace("    kit.Level {\n", code + "    kit.Level {\n", 1)
    if place == "into `kit.Level`": return old.replace("    kit.Level {\n", "    kit.Level {\n" + code, 1)
    if place == "a new file": return code
    if place == "at the end of the file": return old + code
    if place == "into `LIGHT`": return old.replace("pub const LIGHT: kit.Light = kit.Light {\n", "pub const LIGHT: kit.Light = kit.Light {\n" + code, 1)
    if place == "above `LIGHT`": return old.replace("pub const LIGHT: kit.Light", code + "pub const LIGHT: kit.Light", 1)
    if place == "into the look": return old.replace("const NIGHT: kit.Look = kit.Look {\n", "const NIGHT: kit.Look = kit.Look {\n" + code, 1)
    if place == "into `table`": return re.sub(r"(\nfn table\(.*?\n)\}\n", lambda m: m.group(1) + code + "}\n", old, count=1, flags=re.S)
    if place == "into `State`": return re.sub(r"(pub struct State \{\n.*?)\}\n", lambda m: m.group(1) + code + "}\n", old, count=1, flags=re.S)
    if place in ("at the end of `happens`", "at the end of `moves`"): return re.sub(r"(\nfn " + place.split("`")[1] + r"\(.*?\n)\}\n", lambda m: m.group(1) + code + "}\n", old, count=1, flags=re.S)
    if place == "in place of `HANDS`": return re.sub(r"(?m)^pub const HANDS(?:.*?)^\}\n", lambda _: code, old, count=1, flags=re.S)
    # A function whole, in place of the one that is there: that is one line, or ends at a brace of its own.
    if m := re.fullmatch(r"in place of `(\w+)`", place): return re.sub(r"(?m)^fn " + m[1] + r"\((?:[^\n]*\}\n|.*?^\}\n)", lambda _: code, old, count=1, flags=re.S)
    if place == "into `screen`": return re.sub(r"(\nfn screen\(.*?\n)(    out\n\}\n)", lambda m: m.group(1) + code + m.group(2), old, count=1, flags=re.S)
    if place == "into `ways`": return old.replace("    ways: [\n", "    ways: [\n" + code, 1)
    if place == "into `does`": return old.replace("    does: [", "    does: [" + code.strip() + ", ", 1)
    if m := re.fullmatch(r"into the way `(\w+)`", place): return old.replace(f'kit.way("{m[1]}", [\n', f'kit.way("{m[1]}", [\n{code}', 1)
    return old


def main(a):
    if not PROGRAM.is_file(): print(f"RED: there is no {PROGRAM}: build it, or name one in DUNIYA_BIN"); return 2
    base = Path(tempfile.mkdtemp(prefix="duniya-recipes-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    kept = Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else base / "pictures"
    kept.mkdir(parents=True, exist_ok=True)
    # A lit look is needed for the words on screen, and pace needs the deferred renderer.
    # Start that yard with the switch already set. A later command reuses its daemon.
    env = dict(os.environ, DUNIYA_QUIET_S="120", DUNIYA_WAIT_S="300", **({"DUNIYA_SLOW_LIGHT": "1"} if "--keep" in a else {}))
    # Share the starter image and pre-warmed Blood store across yards when the caller did not already provide them.
    if not env.get("DUNIYA_IMAGE_CACHE"):
        cache_dir, store_dir = base / "_cache", base / "_store"
        cache_dir.mkdir(exist_ok=True)
        env["DUNIYA_IMAGE_CACHE"] = str(cache_dir)
        env["DUNIYA_IMAGE_STORE"] = str(store_dir)
        warm_env = dict(env)
        subprocess.run([PROGRAM, "new", "_warm", "--json"], cwd=base, env=warm_env, capture_output=True)
        subprocess.run(["./duniya", "load", "--json"], cwd=base / "_warm", env=warm_env, capture_output=True)
        subprocess.run(["./duniya", "daemon-stop", "--json"], cwd=base / "_warm", env=warm_env, capture_output=True)
        warm_db = base / "_warm/.duniya/game/scratch/blood-db"
        if warm_db.is_dir(): shutil.move(str(warm_db), str(store_dir))
        shutil.rmtree(base / "_warm", ignore_errors=True)
    made, count, tried = [], [0], []
    lit_yards = set()

    def do(at, line):
        settings = dict(env, DUNIYA_SLOW_LIGHT="1") if at in lit_yards else env
        parts = shlex.split(line)
        with _draw_guard(parts[0] if parts else ""):
            r = subprocess.run(["./duniya", *parts, "--json"], cwd=at, env=settings, capture_output=True, text=True)
        try: return json.loads(r.stdout)
        except ValueError: return {"ok": False, "error": r.stdout + r.stderr}

    def yard(name, pfx=""):
        r = subprocess.run([PROGRAM, "new", name, "--json"], cwd=base, env=env, capture_output=True, text=True)
        if not hold(f"new `{name}`", r.returncode == 0, r.stdout + r.stderr, pfx): return None
        with _lock: made.append(base / name)
        # The files the recipe of a model names, made in code: nobody's are needed.
        (base / name / "props").mkdir()
        for own, of in (("keeper", "figure"), ("chest", "crate"), ("cart", "cart"), ("fan", "figure")): shutil.copy(base / f"models/{of}.glb", base / name / f"props/{own}.glb")
        # And a song of eight seconds, for the pages that play one.
        (base / name / "sounds").mkdir()
        with wave.open(str(base / name / "sounds/song.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
            w.writeframes(b"".join(struct.pack("<h", int(6000 * math.sin(i * 0.0288 * (1 + i // 48000 % 4 / 4)))) for i in range(384000)))
        (base / name / "sounds/CREDITS.txt").write_text("song: made in code by the engine's pkg/kit/tools/recipes.py\n")
        hold("it loads", do(base / name, "load").get("ok"), pfx=pfx)
        return base / name

    def how(page):
        """One page of docs/how in a yard of its own: its code goes in where it says, it builds, and each command answers what the page says it does."""
        pfx = page.stem + ": "
        text = page.read_text()
        at = None
        try:
            for name, code, shell, copied in recipes(page):
                # A page whose commands want another machine, or a person: its words are read and not run.
                if not code and not any(l.startswith(("step", "run", "measure")) for l in shell):
                    with _lock: print(f"   not run: {page.stem}", flush=True)
                    return
                if not MAC and any(line.split()[0] in ("pace", "look") for line in shell):
                    with _lock: lit_yards.add(base / page.stem)
                at = yard(page.stem, pfx)
                if at is None: return
                for f in copied: shutil.copy2(at / f, at / "game/src" / Path(f).name)
                for file, place, block in code:
                    p = at / "game/src" / file
                    old = p.read_text() if p.is_file() else ""; new = put(old, place, block)
                    if new == old: hold(f"a block goes into {file}, {place}", False, pfx=pfx)
                    p.write_text(new)
                told = 0
                # What a page writes itself, a file of commands, it writes in the game's folder.
                for t in re.findall(r"^```sh\n(.*?)^```", text, re.M | re.S):
                    for l in t.splitlines():
                        if l.startswith("printf "):
                            args = shlex.split(l)
                            if len(args) != 4 or args[2:] != [">", "gate.txt"]: raise ValueError(l)
                            (at / "gate.txt").write_text(args[1].replace("\\n", "\n"))
                for line in ["swap"] * ("swap" not in shell) + shell:
                    line, _, says = line.partition("  # says ")
                    q = do(at, line.strip()); r = q.get("result") or {}
                    if line.strip() == "swap": q["ok"] = q.get("ok") and r.get("how") in ("swapped", "carried", "restarted", "kept")
                    if not hold(line.strip(), q.get("ok"), q, pfx): return
                    if says: told += 1; hold(f"{line.strip()} says {says}", says.strip() in json.dumps(q, ensure_ascii=False).replace('\\"', '"'), json.dumps(r)[:900], pfx)
                    if line.startswith("look") and (kept_arg := Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else None):
                        for x in re.findall(r'"([^"]*\.png)"', json.dumps(q)):
                            if x.endswith("-full.png") or "-full" not in json.dumps(q):
                                with _lock: shutil.copy2(at / x, kept_arg / f"{page.stem}-{told}-{len(list(kept_arg.iterdir()))}.png")
                                break
                hold("the page says what one of its commands answers, or holds the state to something", told > 0 or any(f" --{w} " in l for l in shell for w in ("equals", "least", "most")), pfx=pfx)
            with _lock: tried.append(page.stem)
        finally:
            if at is not None: subprocess.run(["./duniya", "daemon-stop"], cwd=at, env=env, capture_output=True)

    def run_group(items):
        """A sequence of recipes that share one yard."""
        at = None
        try:
            for page, name, code, shell, copied in items:
                if at is None: at = yard(name)
                if at is None: return
                with _lock: print(f"== {name}", flush=True)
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
                with _lock: count[0] += looks > 0
        finally:
            if at is not None: subprocess.run(["./duniya", "daemon-stop"], cwd=at, env=env, capture_output=True)

    b = subprocess.run(["blood", "build", "--release", "props.maker.main", "-o", base / "made"], cwd=ROOT, capture_output=True, text=True)
    if not hold("the maker of models builds", b.returncode == 0, b.stdout + b.stderr): return 1
    subprocess.run([base / "made", base / "models", "512"], capture_output=True)
    try:
        wanted = a[a.index("--page") + 1] if "--page" in a else ""
        tasks = []
        # Schedule the longer reference-page groups before the single-recipe docs/how yards so no straggler trails at the end.
        # A page has a yard of its own: the looks of the second stand in the light of none of the first. Those of `places` and `minds` are whole games, and each has one.
        for page in PAGES:
            if wanted not in ("", page.stem): continue
            recs = [(page, *r) for r in recipes(page)]
            if "--each" in a or page.stem in ("places", "minds"):
                for rec in recs: tasks.append((run_group, [rec]))
            elif recs:
                tasks.append((run_group, recs))
        for page in HOW:
            if wanted in ("", "how", page.stem): tasks.append((how, page))
        workers = max(1, min(len(tasks), int(os.environ.get("DUNIYA_WORKERS", "4"))))
        if workers <= 1:
            for fn, arg in tasks: fn(arg)
        else:
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                for _ in pool.map(lambda t: t[0](t[1]), tasks): pass
        total = count[0] + len(tried)
        if wanted != "how" and wanted not in [p.stem for p in HOW]: hold("the page has its recipes", total >= ({"looks": 6, "drives": 8, "places": 3, "minds": 1, "ways": 2}.get(wanted, 8)), total)
    finally:
        for g in made: subprocess.run(["./duniya", "daemon-stop"], cwd=g, env=env, capture_output=True)
    if red or "--leave" in a: print(f"kept: {base}")
    if red: print(f"RED: {len(red)} did not hold: {red[0]}"); return 1
    if "--leave" not in a: shutil.rmtree(base)
    print(f"GREEN: {total} recipes checked{f', pictures in {kept}' if '--keep' in a else ''}"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
