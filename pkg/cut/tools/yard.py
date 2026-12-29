"""The yard of a new game with an opening of four shots in it, for `try.py` and `films.py`: one somebody holds, one on a crane, one that whips round and one that stands. Nothing here runs by itself."""
import json, re, shlex, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

SHOTS = '''const GATE: kit.Shot = kit.shot("gate", .Shoulder).wide(50.0)
    .mark(0.0 - 1.0, kit.at(2.6, 1.55, -7.2), kit.at(0.0, 1.3, 4.0)).mark(2.6, kit.at(2.1, 1.6, -4.6), kit.at(0.0, 1.3, 5.0))
const RISES: kit.Shot = kit.shot("rises", .Crane).about(kit.at(5.0, 1.0, -7.4)).wide(54.0)
    .mark(0.0 - 0.6, kit.at(-2.4, 1.2, -5.2), kit.at(0.0, 1.3, 5.0)).mark(2.4, kit.at(-1.8, 3.4, -4.8), kit.at(0.0, 1.2, 6.5))
const TURNS: kit.Shot = kit.shot("turns", .Shoulder).wide(44.0)
    .mark(0.0, kit.at(-2.6, 1.6, -3.4), kit.at(0.0, 1.35, 3.0)).whips(1.0, 1.8, kit.at(-7.0, 2.6, -4.5))
const STANDS: kit.Shot = kit.shot("stands", .Lock).wide(40.0).mark(0.0, kit.at(-3.2, 1.3, -1.6), kit.at(0.0, 1.2, 4.0))

const OPENING: kit.Scene = kit.Scene { name: "opening", acts: [
    kit.after(0.0).films(GATE, 0.0)
    kit.after(0.5).tells("Nobody is to see you.", 1.5)
    kit.after(1.0).plays(.Chime, kit.at(0.0, 1.5, 3.0), 1.0)
    kit.after(3.0).films(RISES, 0.0)
    kit.after(3.5).speaks("Mira", "Then why are we here?", 1.6)
    kit.after(6.0).films(TURNS, 0.0)
    kit.after(7.0).plays(.Creak, kit.at(0.0, 1.0, 3.0), 1.0)
    kit.after(8.5).films(STANDS, 0.0)
    kit.after(10.5).gives(1.0)
] }

'''
TICKS = 760


def do(at, line, env=None):
    """One command of the game's own `duniya`, and its answer."""
    r = subprocess.run(["./duniya", *shlex.split(line), "--json"], cwd=at, env=env, capture_output=True, text=True)
    try: return json.loads(r.stdout)
    except ValueError: return {"ok": False, "error": {"code": "no_json", "what": r.stdout + r.stderr}}


def must(at, line, env=None):
    a = do(at, line, env)
    if not a.get("ok"): raise SystemExit(f"RED: {line}: {a.get('error')}")
    return a["result"]


def written(at, still=False, shots=SHOTS):
    """The opening goes into a new game's files, on from the first picture. `still`: nothing in the yard moves by itself or by the clock, so a shot shows
    the same whenever it comes; and the scene begins after a second, in the middle of the game."""
    f = lambda n: Path(at) / "game/src" / f"{n}.blood"
    new = ROOT / "pkg/kit/starter/game/src"
    game, door, feel, light = ((new / f"{n}.blood").read_text() for n in ("game", "door", "feel", "light"))
    def put(t, a, b):
        assert t.count(a) == 1, (a, t.count(a))
        return t.replace(a, b)
    game = put(put(game, "/// All that this game remembers.", shots + "/// All that this game remembers."), "    gate: f32 = 0.0,\n", "    gate: f32 = 0.0,\n    playing: kit.Playing = kit.Playing {},\n")
    if not still: door = put(door, "State { State {} }", "State { State { playing: kit.opening(OPENING) } }")
    door = put(door, "{ g => g.say.clone() }\n", "{ g => g.say.clone() }\n    kit.scene<State>(mut t) { g => g.playing.control }\n    kit.scenes(mut t, [OPENING])\n")
    feel = put(feel, "    kit.steps(steps, PACE)\n", ("    if api.World.tick() == 60 { g.playing.begins() }\n" if still else "") + "    g.playing.plays(OPENING, hand.pressed(\"skip\"), steps, PACE, mut g.say)\n")
    if still:
        # Wet stone ripples by the clock too, and whoever stands there breathes: they stand behind every camera.
        level = re.sub(r"\bwet: [0-9.]+", "wet: 0.0", (new / "level.blood").read_text())
        level = re.sub(r"start: kit\.at\([^)]*\)", "start: kit.at(4.0, 0.0, -6.6)", level)
        f("level").write_text(level)
    # A game is silent until it asks: the lantern hums, so that something is all round.
    light = put(light, "reach: 12.0,", "reach: 12.0, hum: 0.6,")
    for n, t in (("game", game), ("door", door), ("feel", feel), ("light", light if not still else stilled(light))): f(n).write_text(t)


def stilled(light):
    """The starter's light with no rain, no steam, nothing that flickers and no grain: whatever is counted from the clock."""
    for word in ("flicker", "sway", "rain", "grain"): light = re.sub(rf"\b{word}: [0-9.]+", f"{word}: 0.0", light)
    return re.sub(r"(effects: \[).*?(\n    \])", r"\1\2", light, flags=re.S)
