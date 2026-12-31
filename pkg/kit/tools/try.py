#!/usr/bin/env python3
"""A stranger's trial: the engine copied as it is published into a fresh folder, a new game made somewhere else, and every command and every piece of
code that the new folder's own AGENTS.md names, in its order. No window, no sound. Each answer is kept.

  try.py [--keep DIR] [--quick] [--write]
    --keep DIR   the answers and pictures go there (else to a scratch folder that is removed when all held)
    --quick      no app and no film
    --write      records the starter's hash anew, in pkg/kit/out/starter.txt, which every machine must give

DUNIYA_BIN names a program that is built already; without it the copy builds its own. The first game's folder has a space in its name.
On a machine with no Metal a look is held to be drawn, not lit; app and film are left out and said to be.
The last line is GREEN or RED. Exit: 0 all held, 1 not, 2 it could not be begun."""
import json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from touch import draw_guard

ROOT = Path(__file__).resolve().parents[3]
MAC = sys.platform == "darwin"
ENV = dict(os.environ, PATH=f"{Path.home()}/.blood/bin{os.pathsep}{os.environ.get('PATH', '')}", DUNIYA_QUIET_S="120")
red, kept, count = [], None, 0


def run(argv, cwd, env=ENV, stdin=None): return subprocess.run([str(a) for a in argv], cwd=cwd, env=env, capture_output=True, text=True, input=stdin)


def hold(what, is_so, more=""):
    print(f"   {'ok' if is_so else 'NO'}: {what}{'' if is_so else ' -- ' + str(more)[:300]}", flush=True)
    if not is_so: red.append(what)
    return is_so


def launch_held(parts, limit_ms):
    times = {p["part"]: p["total_us"] for p in parts}
    order = [times.get(k, -1) for k in ("before_main", "opening", "submission", "input", "readback")]
    return hold(f"launch from spawn through the first picture and input tick in {limit_ms} ms",
                0 <= order[0] < order[1] <= 500000 and order[1] < order[2] <= order[3] <= order[4]
                and order[3] <= limit_ms * 1000, order)


class Game:
    """A new game's folder, driven as its AGENTS.md says: by ./duniya, in it."""
    def __init__(self, at): self.at = at

    def do(self, line, want="ok"):
        """One command. The answer is kept under a number; it must be done, or refused if that is wanted. Gives the receipt."""
        global count
        import shlex
        count += 1
        words = shlex.split(line)
        began = time.time()
        with draw_guard(words[0] if words else ""):
            r = run(["./duniya", *words, "--json"], self.at)
        took = time.time() - began
        name = re.sub(r"[^a-z0-9]+", "-", line.lower()).strip("-")[:40]
        (kept / f"{count:02d}-{name}.json").write_text(r.stdout + r.stderr)
        try: a = json.loads(r.stdout)
        except ValueError: a = {"ok": False, "error": {"code": "no_receipt", "what": r.stdout + r.stderr}}
        hold(f"{line}  ({took:.2f} s)", a.get("ok") == (want == "ok") and (want == "ok" or a["error"]["code"] == want), a.get("error", a))
        return a

    def result(self, line): return self.do(line).get("result") or {}

    def edit(self, file, change):
        p = self.at / "game/src" / file
        old = p.read_text(); new = change(old)
        if not hold(f"{file} is changed", new != old): return
        p.write_text(new)


def copied(to):
    """The engine as it is published: what Git holds, and no folder of the maintainers' own."""
    names = run(["git", "ls-files", "-z", "--recurse-submodules"], ROOT).stdout.split("\0")
    names += [n for n in run(["git", "ls-files", "-z", "-o", "--exclude-standard"], ROOT).stdout.split("\0")]
    for n in filter(None, names):
        if n.startswith("private/") or not (ROOT / n).is_file(): continue
        (to / n).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(ROOT / n, to / n)
    (to / "bin").mkdir(exist_ok=True)
    if os.environ.get("DUNIYA_BIN"): shutil.copy2(os.environ["DUNIYA_BIN"], to / "bin/duniya")
    else:
        b = run(["blood", "build", "--release", "--export-rt", "duniya.main", "-o", "bin/duniya"], to)
        if b.returncode: print(b.stdout + b.stderr); print("RED: the copy does not build"); sys.exit(2)


def blocks(text): return re.findall(r"^```(\w+)\n(.*?)^```", text, re.M | re.S)
def into(head): return lambda new: lambda old: old.replace(head, head + new, 1)
def end_of(fn, new): return lambda old: re.sub(r"(\nfn " + fn + r"\(.*?\n)\}\n", lambda m: m.group(1) + new + "}\n", old, count=1, flags=re.S)
def field(new): return lambda old: re.sub(r"(pub struct State \{\n.*?)\}\n", lambda m: m.group(1) + new + "}\n", old, count=1, flags=re.S)


def is_lit(g, a):
    """What must hold of any look of a game's own place."""
    r = a.get("result") or {}
    f = r.get("lit") or {}
    hold("the picture is there, and small", Path(r.get("plain", "/none")).is_file() and Path(r["plain"]).stat().st_size < 1_500_000, r.get("plain"))
    hold("the player is on it", f.get("player") in ("seen", "partly-hidden") and (f.get("player_part", 0) > 0.004 or not MAC), f.get("says"))
    if MAC: hold(f"it is lit: {f.get('says')}", r.get("drawn_by") == "deferred" and 8 < f.get("mean", 0) < 150 and f.get("burnt", 1) < 0.05)
    else: hold("it says that it is not lit here", any("NONE of the game's lamps" in n for n in a["not_checked"]))
    return r


def as_its_page_says(g, quick):
    """Every block of AGENTS.md, in its order: the code put where the page says, the commands run."""
    page = blocks((g.at / "AGENTS.md").read_text())
    code = [t for kind, t in page if kind == "blood"]
    shell = [t for kind, t in page if kind == "sh"]
    lines = lambda t: [re.sub(r"\s+#.*", "", l).replace("./duniya ", "", 1) for l in t.splitlines() if l.startswith("./duniya ")]
    for l in lines(shell[0]):
        a = g.do(l)
        if l.startswith("look"): is_lit(g, a)
    # The page's own round: a change of nothing, taken.
    a = g.result("swap"); hold("a swap that changes nothing keeps the code", a.get("how") == "kept" and a["image"] == a["image_before"], a)
    words = g.result("words").get("words", [])
    hold("the kit's words are told, and one of them with its fields", len(words) > 80 and "flicker: f32" in (g.result("words Lamp").get("words") or [{}])[0].get("written", ""), len(words))
    g.do("words no-such-thing", want="no_word")
    # Every file of the kit is told of, and so is every word that a page of the new folder sends its reader to.
    left_out = sorted({f.name for f in (ROOT / "pkg/kit/src").glob("*.blood") if not f.name.endswith("_tests.blood")} - {w["file"] for w in words})
    hold("no file of the kit is left out of its words", not left_out, left_out)
    sent = sorted({w for page in g.at.glob("*.md") for w in re.findall(r"duniya words ([A-Za-z]+)", page.read_text())})
    lost = [w for w in sent if run(["./duniya", "words", w, "--json"], g.at).returncode != 0]
    hold("every word that a page names is there to be asked for", len(sent) > 4 and not lost, lost or sent)
    if not hold("the page has its ten pieces of code", len(code) == 10, len(code)): return
    all_of, lamps = into("let all: Vec<kit.Piece> = [\n"), into("    lamps: [\n")
    for file, change in [("level.blood", all_of(code[0])), ("level.blood", lambda old: old.replace("    kit.Level {\n", code[1] + "    kit.Level {\n", 1)), ("light.blood", lamps(code[2])), ("level.blood", all_of(code[3])), ("game.blood", field(code[4])), ("game.blood", end_of("happens", code[5])),
                         ("game.blood", lambda old: re.sub(r"^fn after\(.*\n", lambda _: code[6], old, flags=re.M)), ("game.blood", field(code[7])), ("game.blood", end_of("happens", code[8]))]: g.edit(file, change)
    said = {}
    for l in lines(shell[-1]):
        if l.split()[0] in ("film", "app") and (quick or not MAC): print(f"   LEFT OUT: {l} ({'--quick' if quick else 'it wants a Mac'})"); continue
        a = g.do(l); said[l.split()[0]] = a.get("result") or {}
        if l == "swap": hold("another level begins the place anew, and says so", said["swap"].get("how") == "restarted", said["swap"].get("line"))
        if l.startswith("step 240"): hold("the gate opened and a line is told", said["step"]["player"]["line"] != "" and any("thud" in s for s in said["step"]["player"]["sounds"]), said["step"]["player"])
        if l.startswith("step 560"): hold("the door's mark was stepped on: its line, its sound", any("light on" in t for t in said["step"]["player"]["told"]) and any("creak" in s for s in said["step"]["player"]["sounds"]), said["step"]["player"])
        if l.startswith("look"): is_lit(g, a); hold("the cut is there", len((said["look"].get("lit") or {}).get("cuts", [])) == 1 or not MAC)
        if l.startswith("listen"): hold("nothing is wrong with what is heard", said["listen"].get("findings") == [] and said["listen"]["lufs"] > -60, said["listen"].get("findings"))
    door = g.result("show back-door")
    hold("the door has swung", abs(door["rotation"]["y"]) > 0.5, door.get("rotation"))
    if "app" in said:
        app = Path(said["app"].get("app", "/none"))
        hold("the app is there and draws its first picture", app.is_dir() and Path(said["app"]["picture"]).is_file())
        launch_held(said["app"].get("start", []), 2000)
    if not quick and MAC:
        made = g.do("page").get("result") or {}
        hold("the page for a browser is there, and a browser played it", (Path(made.get("page", "/none")) / "index.html").is_file() and made.get("tried", "").startswith("Chrome") and Path(made.get("picture", "/none")).is_file(), made)
    if "film" in said: hold("the film is there", Path(said["film"].get("path", "/none")).stat().st_size > 20000)


def models(g, engine, quick):
    """What the page says of a model of one's own, with two that are made in code: its two lines, a file written again, one cut short, and the app that carries them."""
    line = [t for kind, t in blocks((g.at / "AGENTS.md").read_text()) if kind == "blood"][9]
    made = engine.parent / "models"
    b = run(["blood", "build", "--release", "props.maker.main", "-o", engine / "bin/made"], engine); hold("the maker of models builds", b.returncode == 0, b.stdout + b.stderr)
    run([engine / "bin/made", made, "256"], engine); here = g.at / "props"; here.mkdir()
    into_level = into("let all: Vec<kit.Piece> = [\n")
    g.edit("level.blood", into_level(line))
    s = g.result("swap"); hold("a level with a model that is not there is refused by the name of its piece", s.get("how") == "refused" and "`keeper` has the model `props/keeper.glb`" in (s.get("why") or ""), s)
    for name, of in (("keeper", "figure"), ("chest", "crate")): shutil.copy(made / f"{of}.glb", here / f"{name}.glb")
    s = g.result("swap"); hold("with its files there it is begun anew", s.get("how") == "restarted", s)
    k, c = g.result("show keeper"), g.result("show chest")
    hold("the figure is an upright post that plays its first clip", "upright" in k["model"][0] and "it plays stand" in k["model"][0], k.get("model"))
    hold("the chest is loose, with the weight that was said", c["kind"] == "dynamic body" and "loose, 18.0 kg" in c["model"][0], c.get("model"))
    # The player still stands where the page left them, in the alley.
    g.do("load --replace"); a = g.do("look --cut keeper"); is_lit(g, a)
    if MAC: hold("the keeper is on a picture", len((a.get("result", {}).get("lit") or {}).get("cuts", [])) == 1)
    first = g.result("step 240 --to chest --hold run")
    after = g.result("show chest")["position"]
    g.do("tape-save tapes/models.tape"); g.do("session-new models")
    t = g.result("tape-run tapes/models.tape --session models"); hold("a tape with models comes to the same hash", t.get("same_as_saved") is True and t["hash"] == first["hash"], t)
    hold("the player went up to the chest and it was in the way", abs(after["x"] + 3.1) + abs(after["z"] + 0.6) > 0.05, after)
    whole = (here / "chest.glb").read_bytes()
    (here / "chest.glb").write_bytes(whole[:3000]); s = g.result("swap")
    hold("a file cut short is refused, and says where", s.get("how") == "refused" and "props/chest.glb" in (s.get("why") or "") and "3000" in s["why"], s)
    # One letter of a name in the figure's file: the world is the same to the last bit, and the tape is of the other file.
    (here / "chest.glb").write_bytes(whole); one = (here / "keeper.glb").read_bytes(); (here / "keeper.glb").write_bytes(one.replace(b'"doll"', b'"dolk"'))
    g.do("session-new letter"); g.do("tape-run tapes/models.tape --session letter", want="other_level"); (here / "keeper.glb").write_bytes(one)
    shutil.copy(made / "barrel.glb", here / "chest.glb"); s = g.result("swap")
    hold("another file under the same name is taken, though no code changed", s.get("how") == "restarted" and s["image"] == s["image_before"] and "barrel" not in str(s["why"]), s)
    hold("and it is another shape", "hull" in g.result("show chest")["model"][0])
    g.do("session-new other"); g.do("tape-run tapes/models.tape --session other", want="other_level")
    as_fbx(g, here, into_level)
    if quick or not MAC: print(f"   LEFT OUT: the app with models ({'--quick' if quick else 'it wants a Mac'})"); return
    g.do("app", want="not_shipped")
    (here / "credits.txt").write_text("keeper, chest: made in code by the engine's pkg/props/src/made.blood\ncart, arm, ell, squares: made in Baku by the engine's pkg/fbx/tools/recipes/scenes.js\n")
    g.do("step 90 --walk forward"); g.do("tape-save tapes/barrel.tape")
    a = g.result("app --tape tapes/barrel.tape"); app = Path(a.get("app", "/none"))
    hold("the app carries them and plays the tape to its hash", (app / "Contents/Resources/props/keeper.glb").is_file() and a.get("tape", "").startswith("the same hash"), a)
    cart = app / "Contents/Resources/props/cart.fbx"
    hold("of an FBX it carries the GLB, and no reader for FBX", cart.is_file() and cart.read_bytes()[:4] == b"glTF" and not any(b"Kaydara" in f.read_bytes() for f in (app / "Contents/MacOS").iterdir()), a)
    w = g.result("page"); index = Path(w.get("page", "/none")) / "index.html"
    hold("the page carries them too, and a browser played it", index.is_file() and '"props/keeper.glb"' in index.read_text() and '"props/cart.fbx"' in index.read_text() and w.get("tried", "").startswith("Chrom"), w)


def as_fbx(g, here, into_level):
    """The same road for an FBX: a car whose wheels have names, an arm with two takes, and a block whose picture is beside it or is not."""
    of = ROOT / "pkg/fbx/tests"
    g.edit("level.blood", into_level('''        kit.model("props/cart.fbx", kit.at(-4.8, 0.0, 3.0)).named("cart").parts(["wheel_front_left"])
        kit.model("props/arm.fbx", kit.at(-5.5, 0.0, -0.6)).named("arm").plays("wave")
        kit.model("props/ell.fbx", kit.at(-5.5, 0.0, -2.4)).named("ell").loose(9.0)
'''))
    for name, file in (("cart", "car"), ("arm", "arm"), ("ell", "ell")): shutil.copy(of / f"{file}.fbx", here / f"{name}.fbx")
    s = g.result("swap"); hold("three FBX files are taken as any model is", s.get("how") == "restarted", s)
    said = {n: "\n".join(g.result(f"show {n}").get("model") or []) for n in ("cart", "arm", "ell")}
    hold("a part has the name it has in the file, and the unit is told", "wheel_front_left" in said["cart"] and "its unit was the centimetre" in said["cart"], said["cart"])
    hold("the arm plays the take that was named", "it plays wave" in said["arm"], said["arm"])
    hold("a picture that is not there is named, and by no path", "squares.png" in said["ell"] and "neither in the FBX nor beside it" in said["ell"] and "/" not in said["ell"].split("squares.png")[0].split("\n")[-1], said["ell"])
    hold("the block is loose with its weight", "loose, 9.0 kg" in said["ell"], said["ell"])
    g.do("step 60 --to stand"); g.do("tape-save tapes/fbx.tape")
    shutil.copy(of / "squares.png", here / "squares.png"); s = g.result("swap")
    hold("its picture came: that is a changed model, though no code and no FBX changed", s.get("how") == "restarted" and s["image"] == s["image_before"], s)
    hold("and now nothing of it is missing", "squares.png" not in "\n".join(g.result("show ell")["model"]))
    g.do("session-new painted"); g.do("tape-run tapes/fbx.tape --session painted", want="other_level")
    whole = (here / "cart.fbx").read_bytes(); (here / "cart.fbx").write_bytes(whole[:3000]); s = g.result("swap")
    hold("an FBX cut short is refused, with its name and where", s.get("how") == "refused" and "props/cart.fbx" in (s.get("why") or "") and "this FBX was refused (cut_short" in s["why"], s)
    (here / "cart.fbx").write_bytes(whole); hold("and whole again it is taken", g.result("swap").get("how") in ("kept", "restarted"))


def twice(g):
    """A changed lamp, a changed level, the same hashes again, code that is broken, and the same over MCP."""
    g.do("load"); g.do("step 90 --to stand")
    first = g.do("look")
    a = is_lit(g, first)
    g.edit("light.blood", lambda t: t.replace("colour: kit.rgb(48.0, 78.0, 104.0)", "colour: kit.rgb(120.0, 34.0, 60.0)"))
    s = g.result("swap"); hold("a changed lamp is taken and the world stays", s.get("how") == "kept" and s["image"] != s["image_before"] and s["tick"] == 90, s.get("line"))
    b = is_lit(g, g.do("look"))
    if MAC: hold("the picture is another one", a["lit"]["full"] != b["lit"]["full"] and Path(a["lit"]["full"]).read_bytes() != Path(b["lit"]["full"]).read_bytes())
    asked = lambda: next((f["value"] for f in g.result("game-state")["fields"] if f["name"] == "torch"), "false")
    g.do("step 1 --press torch"); on = asked(); g.do("step 5 --press torch"); off = asked(); g.do("step 2 --press torch"); again = asked()
    hold("each --press is one press, also straight after another", (on, off, again) == ("true", "false", "true"), (on, off, again))
    g.do("step 2 --press torch"); g.do("game-state no-such-field", "no_thing")
    at = g.result("show player")["position"]
    low = g.do(f"move player --to {at['x']},{at['y'] - 0.87},{at['z']}", "edit_refused")
    hold("who would be put into the ground is not, and the right height is said", "in the ground" in low["error"]["what"] and g.result("show player")["position"] == at, low.get("error"))
    g.do("step 200 --walk forward --hold run")
    end = g.result("step 60")
    g.do("tape-save tapes/one.tape"); g.do("session-new again")
    again = g.result("tape-run tapes/one.tape --session again")
    hold("the tape comes to the same hash in another session, over the changed lamp", again.get("same_as_saved") is True and again["hash"] == end["hash"], again.get("hash"))
    g.do("rewind --to 0"); back = g.result("step 360")
    hold("and going back and forward does", back["hash"] == end["hash"] and back["same_as_first"] is True)
    g.edit("feel.blood", lambda t: t.replace("walk: 1.5", "walk: oops"))
    s = g.result("swap"); hold("code that does not build is refused, with its file and line", s.get("how") == "refused" and "feel.blood:" in (s.get("why") or ""), s)
    hold("and nothing was changed by it", g.result("show player")["tick"] == 360)
    said = run(["./duniya", "swap"], g.at); hold("and the program says so in its first line and by ending with 1", said.returncode == 1 and said.stdout.startswith("NOTHING DONE by swap"), (said.returncode, said.stdout[:80]))
    g.edit("feel.blood", lambda t: t.replace("walk: oops", "walk: 1.5"))
    g.edit("game.blood", lambda t: t.replace("    g.say.begin()\n", "    g.say.begin()\n    let none: Vec<u32> = []\n    if api.World.tick() > 0 { let _ = none[3] }\n"))
    s = g.result("swap"); hold("code that traps is refused by its rehearsal", s.get("how") == "refused" and s.get("stage") == "rehearsal", s)
    g.edit("game.blood", lambda t: t.replace("    let none: Vec<u32> = []\n    if api.World.tick() > 0 { let _ = none[3] }\n", ""))
    g.edit("level.blood", lambda t: t.replace("        // THE GATE.", '        kit.slab(kit.at(-6.0, 0.0, 1.0), kit.at(-5.0, 2.0, 2.0), kit.BRICK).named("block")\n        // THE GATE.'))
    where = g.result("show player")["position"]
    s = g.result("swap"); hold("a changed level begins anew with the player where they stood", s.get("how") == "restarted" and Path(s["kept_tape"]).is_file(), s)
    now = g.result("show player")["position"]
    hold("they stand there", all(abs(where[k] - now[k]) < 0.02 for k in "xz"), now)
    is_lit(g, g.do("look"))
    g.edit("level.blood", lambda t: t.replace("kit.at(-5.0, 2.0, 2.0), kit.BRICK)", "kit.at(-7.0, 2.0, 2.0), kit.BRICK)"))
    s = g.result("swap"); hold("a level that is none is refused by the name of its piece", s.get("how") == "refused" and "`block`" in (s.get("why") or ""), s)
    pad = g.at / "walk.pad"; pad.write_text("120 left=0,1\n5 west\n60 left=0,1 rt=1\n")
    g.edit("level.blood", lambda t: t.replace("kit.at(-7.0, 2.0, 2.0), kit.BRICK)", "kit.at(-5.0, 2.0, 2.0), kit.BRICK)"))
    g.do("play --unseen walk.pad"); g.do("session-new played")
    p = g.result("tape-run .duniya/play/session.tape --session played")
    hold("what was played by the window's loop plays again to its hash", p.get("same_as_saved") is True and p["ticks"] >= 185, p)
    # The same over MCP, as Claude Code would: the picture comes with the answer.
    server = json.loads((g.at / ".mcp.json").read_text())["mcpServers"]["duniya"]
    ask = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "try", "version": "1"}}}, {"jsonrpc": "2.0", "method": "notifications/initialized"},
           {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "look", "arguments": {"cut": ["0.5,0.5"]} if MAC else {}}}]
    m = subprocess.Popen([server["command"], *server["args"]], cwd=g.at, env=ENV, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    got = {}
    for q in ask:
        m.stdin.write(json.dumps(q) + "\n"); m.stdin.flush()
        if "id" in q:
            for line in m.stdout:
                got = json.loads(line)
                if got.get("id") == q["id"]: break
    m.stdin.close(); m.wait(20)
    images = [c for c in got.get("result", {}).get("content", []) if c["type"] == "image"]
    hold(f"over MCP a look brings {len(images)} pictures with it", len(images) == (2 if MAC else 1) and not got["result"].get("isError"), str(got)[:300])


def main(a):
    global kept
    quick, write = "--quick" in a, "--write" in a
    base = Path(tempfile.mkdtemp(prefix="duniya-try-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    kept = Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else base / "answers"
    kept.mkdir(parents=True, exist_ok=True)
    engine, games = base / "engine", base / "games"
    engine.mkdir(); games.mkdir()
    made = []
    try:
        began = time.time(); copied(engine); print(f"the engine as it is published: {engine} ({time.time() - began:.0f} s)")
        hold("it has nothing of the maintainers' own", not (engine / "private").exists())
        for name in ("a yard of mine", "plain"):
            r = run([engine / "bin/duniya", "new", name, "--json"], games); (kept / f"new-{name.replace(' ', '-')}.json").write_text(r.stdout)
            a_ = json.loads(r.stdout); hold(f"new `{name}`", a_["ok"], a_)
            made.append(Game(games / name))
            text = "".join(p.read_text() for p in (games / name).rglob("*") if p.is_file() and p.suffix != ".png")
            hold("nothing in it is left to be filled in", "{{" not in text)
        before = {p: p.read_bytes() for p in (games / "plain").rglob("*") if p.is_file()}
        r = json.loads(run([engine / "bin/duniya", "new", "plain", "--json"], games).stdout)
        hold("a folder that holds something is refused, and stays as it was", r["error"]["code"] == "folder_kept" and all(p.read_bytes() == b for p, b in before.items()))
        r = json.loads(run([engine / "bin/duniya", "new", "game-in-here", "--json"], engine).stdout)
        hold("a folder in the engine's own is refused", r["error"]["code"] == "inside_engine" and not (engine / "game-in-here").exists())
        print("== the page of the new folder, a folder with a space in its name"); as_its_page_says(made[0], quick)
        print("== a model of one's own"); models(made[0], engine, quick)
        print("== changes, hashes, refusals, MCP");
        # The starter as it came, before anything in it is changed: one world on every machine.
        g = made[1]; g.do("load --session main"); g.do("step 330 --to 0,-3"); here = g.result("step 300 --walk forward")["hash"]
        file = ROOT / "pkg/kit/out/starter.txt"
        if write: file.parent.mkdir(exist_ok=True); file.write_text(f"# The hash of the new game's world after 330 ticks to 0,-3 and 300 ahead: the same on every machine. try.py --write\n{here}\n")
        hold(f"the new game's world is the one every machine gives: {here}", file.exists() and file.read_text().split()[-1] == here, file.exists() and file.read_text())
        g.do("load --replace"); twice_from = g; g.do("session-new x"); g.do("session-drop x")
        twice(twice_from)
    finally:
        for g in made: run(["./duniya", "daemon-stop"], g.at)
        if MAC and not quick: [run(["python3", f"pkg/{t}/tools/{t}.py", "--clean"], engine) for t in ("ship", "page")]
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    if "--keep" in a:
        for g in made:
            for p in (g.at / ".duniya/looks").glob("*"): shutil.copy2(p, kept / f"{g.at.name.replace(' ', '-')}-{p.name}")
    shutil.rmtree(base)
    print(f"GREEN: {count} commands of a stranger held{'' if '--keep' not in a else f', their answers in {kept}'}"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
