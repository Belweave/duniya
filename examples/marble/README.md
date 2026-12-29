# Marble

A glass marble on five round tables in the air. Lean on it, take the three lights, and the bridge home comes up. Whoever falls is back on the table they were on last.

It is here to be compared with [The Pump House](../pump-house/): the same engine, and nothing in common. Nobody walks in it, there is no torch and no night, the camera hangs high above and no mouse turns it. None of that is a setting of the engine; it is three short files of this game.

On a Mac, with [`duniya` set up](../../README.md), in this folder: `duniya play`. W A S D or the arrows roll it, Space hops, R puts it back.

| File | What is in it |
|---|---|
| `game/src/feel.blood` | The keys, the camera and what a hand does to a marble: 50 lines |
| `game/src/game.blood` | What happens: the bar, the ferry, the bridge, the lights, a fall, home |
| `game/src/words.blood` | What stands on the screen: three glasses that fill, an arrow to a light out of sight, a menu on milk glass with "back to the table" in it. No prompt, for there is nothing to press |
| `game/src/level.blood`, `light.blood` | The tables and the noon |
| `make/prove.py` | Plays the whole game by its inputs with no window, saves `tapes/whole-game.tape` and plays that twice. The hashes must agree |
| `tapes/whole-game.hashes` | What the whole game comes to, tick by tick. `tools/games.py` of the engine plays the tape again before every merge and holds it against this |

**Weak:** `duniya roam`, which looks for edges one falls from, goes on foot and refuses a game in which nobody walks. Nothing counts the time.
