# The Pump House

Night, rain, a walled yard with a sunken basin. Light three signal lamps by holding the torch on each for a second and a half from within six metres, and do not let the watchman see it. A small whole game, from gate to ending, that a fresh Claude Code session made from the public copy of Duniya alone. [Play it in a browser](https://duniya.belweave.com/demos/pump-house/).

On a Mac, with [`duniya` set up](../../README.md), in this folder:

```sh
python3 make/props.py && python3 make/sounds.py    # the two models and the three sounds, once
duniya play                                        # a window, with sound
```

The mouse turns the camera and the body with it, W and S go there and back, A and D step to the side. Shift to run, Q to go softly, F for the torch, E for what the words say, Enter to skip a scene.

| Folder | What is in it |
|---|---|
| `game/src/` | The level, the light and what happens: 580 lines |
| `make/props.py`, `make/sounds.py` | The models and the sounds, in plain Python. The same bytes every time, so they are not in the repository |
| `make/prove.sh` | Plays the whole game by its inputs with no window, saves `tapes/whole-game.tape` and plays that twice. The hashes must agree |
| `tapes/whole-game.hashes` | What the whole game comes to, tick by tick. `tools/games.py` of the engine plays the tape again before every merge and holds it against this |

**Weak:** one can run through people, and nobody swims: over one's head one is put back on the edge. There is no way to begin again but to load it anew.
