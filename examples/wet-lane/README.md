# Wet lane

A narrow lane at the end of dusk, when the rain has nearly stopped, and a workshop that stands open. Somebody mends things there and has gone out for a moment. Nothing is asked of whoever walks in. It is here to find out how near to a photograph the engine comes while it still runs live.

With a built engine, in this folder:

```sh
../../bin/duniya load --replace
../../bin/duniya play                  # a window with sound: walk about
../../bin/duniya step 120              # and with no window
../../bin/duniya look --width 1280 --view from:-0.55,1.55,3.6:at:0.9,1.25,-4.0      # the lane
../../bin/duniya look --width 1280 --view from:3.0,1.6,-0.6:at:7.4,1.15,-4.4        # the workshop
../../bin/duniya look --width 1280 --view from:6.1,1.5,-0.75:at:-1.6,1.25,-3.2      # from inside, out into the lane
../../bin/duniya pace --frames 1000
```

| Key | Does |
|---|---|
| W A S D, the mouse | walk, look |
| Shift | faster |
| C | the film: eighteen seconds down the lane and up to the bench |

A pad has the sticks, the right trigger and the upper button. To make the film as a file:

```sh
../../bin/duniya load --replace
../../bin/duniya step 5
../../bin/duniya step 1 --press film
../../bin/duniya step 1140
../../bin/duniya take --rate 30 --size 1920x1200 --after 0 --files hevc
../../bin/duniya cut walk
```

## What is where

| File | What is in it |
|---|---|
| `game/src/houses.blood` | The lane and its houses, the roofs and the tower behind them |
| `game/src/workshop.blood` | The workshop, and all that stands, hangs and lies about |
| `game/src/light.blood` | The lamps, the sky, the air, and which parts of the picture are reckoned how fine |
| `game/src/stuffs.blood` | Surfaces, and four of them written in WGSL: damp on walls, water between stones, a worked floor, painted brick |
| `game/src/sound.blood` | What is heard. No file of sound |
| `game/src/game.blood` | The walk, the film, the door to the engine |
| `walls/`, `things/`, `skies/` | Scans and models, all CC0: [CREDITS](CREDITS.md) |

The water is no picture. It has a height, the ground is a mesh with the scan's own relief, and whatever lies lower is under water: joints first, then the hollows. `RAINED` in `stuffs.blood` has it, and its four numbers stand under `wears` in `light.blood`.

## What is not right yet

- The notices on the walls and the wall behind the beginning are plain from near.
- Some light is a stand-in: a wide dim light from straight above for the sky's own direction, one high over the lane that shines in at the opening, and two small ones without shadow in the workshop where the bounce falls short. They have names in `light.blood`.
- A reflection is half as fine as the picture. What is seen in one and is on no part of the picture has no surface shader. Glass and leaves are in no ray.
- Medians of a frame on an Apple M4 at 1920 × 1200, by `duniya pace`, 31 December 2026: see the table below. One frame in a hundred takes about 40 ms, and nobody has found out why.
- In one daemon that had run for an hour, `look` drew the place as if its light did not bounce. A fresh one draws it right: `duniya daemon-stop` before a picture that matters.
- Nobody has listened to the sound: `duniya listen` judged it.

| Where one stands | Median | 99th of 100 |
|---|---:|---:|
| at the beginning of the lane | 21.2 ms | 38.5 ms |
| beside the opening | 22.8 ms | 38.0 ms |
| before the opening, looking in | 24.5 ms | 42.2 ms |
| in the workshop | 21.3 ms | 38.2 ms |

300 frames each, one run. A window lowers its dots by itself to hold its time (`dots_least`, `ms`); a picture and a film keep all 960,000.
