"""The yard of a new game with four shots in it, one for each thing that a held camera can do, for `films.py` and `try.py`. Nothing here runs by itself."""
import json, re, shlex, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

SHOTS = {
    "past-the-gate": ("a shoulder that follows the player past the gate", 480, '''kit.shot("past-the-gate", .Shoulder).trails("player", kit.Behind { right: 0.55, back: 2.3 }).wide(50.0)'''),
    "over-the-yard": ("a crane that rises over the yard", 440, '''kit.shot("over-the-yard", .Crane).about(kit.at(5.0, 1.0, -7.4)).shows("player").wide(54.0)
    .mark(0.0 - 0.6, kit.at(-2.4, 1.2, -5.2), kit.at(0.0, 1.3, 5.0)).mark(5.2, kit.at(-1.4, 4.4, -4.4), kit.at(0.0, 1.2, 6.5))'''),
    "to-the-window": ("a whip from the player to the window in the wall beside, and back", 400, '''kit.shot("to-the-window", .Shoulder).wide(44.0)
    .mark(0.0, kit.at(-2.6, 1.6, -3.4), kit.at(0.0, 1.35, 3.0)).whips(2.2, 3.1, kit.at(-7.0, 2.6, -4.5)).whips(4.4, 5.3, kit.at(0.0, 1.35, 6.5))'''),
    "into-the-air": ("a shoulder that hands over to a crane", 510, '''kit.shot("into-the-air", .Shoulder).shows("player").wide(52.0)
    .mark(0.0 - 1.0, kit.at(2.6, 1.55, -7.2), kit.at(0.0, 1.3, 4.0)).mark(3.6, kit.at(2.3, 1.6, -2.6), kit.at(0.0, 1.3, 5.0)).passes(4.4, .Crane)
    .mark(5.8, kit.at(2.0, 2.3, -1.3), kit.at(0.0, 1.3, 6.0)).mark(9.0, kit.at(1.4, 3.7, -0.7), kit.at(0.0, 1.2, 8.0))'''),
}


def do(at, line, env=None):
    r = subprocess.run(["./duniya", *shlex.split(line), "--json"], cwd=at, env=env, capture_output=True, text=True)
    try: a = json.loads(r.stdout)
    except ValueError: a = {"ok": False, "error": {"what": r.stdout + r.stderr}}
    if not a.get("ok"): raise SystemExit(f"RED: {line}: {a.get('error')}")
    return a["result"]


def written(at, name, steady=False):
    """Puts one of the shots into a new game's files: a scene that is on from the first picture, in which the player walks through the open gate and up the alley."""
    _, ticks, shot = SHOTS[name]
    f = lambda n: Path(at) / "game/src" / f"{n}.blood"
    new = ROOT / "pkg/kit/starter/game/src"
    game, door, feel, level = ((new / f"{n}.blood").read_text() for n in ("game", "door", "feel", "level"))
    scene = f'''const SHOT: kit.Shot = {shot}
const SHOWN: kit.Scene = kit.Scene {{ name: "shown", acts: [
    kit.after(0.0).films(SHOT, 0.0)
    kit.after(0.6).walks(kit.at(0.0, 0.0, 13.0), 0.0, 1.4)
    kit.after({ticks / 60 - 0.2:.2f}).gives(1.0)
] }}

'''
    game = game.replace("/// All that this game remembers.", scene + "/// All that this game remembers.").replace("    gate: f32 = 0.0,\n", "    gate: f32 = 0.0,\n    playing: kit.Playing = kit.Playing {},\n").replace("opened: bool = false", "opened: bool = true")
    door = door.replace("State { State {} }", "State { State { playing: kit.opening(SHOWN) } }").replace("{ g => g.say.clone() }\n", "{ g => g.say.clone() }\n    kit.scene<State>(mut t) { g => g.playing.control }\n    kit.scenes(mut t, [SHOWN])\n")
    feel = feel.replace("    kit.steps(steps, PACE)\n", "    g.playing.plays(SHOWN, hand.pressed(\"skip\"), steps, PACE, mut g.say)\n").replace("wide: 57.0 }", f"wide: 57.0, steady: {1.0 if steady else 0.0} }}")
    level = re.sub(r"start: kit\.at\([^)]*\), facing: [\d.]+", "start: kit.at(0.0, 0.0, 1.8), facing: 0.0", level)
    for n, t in (("game", game), ("door", door), ("feel", feel), ("level", level)): f(n).write_text(t)
    return ticks
