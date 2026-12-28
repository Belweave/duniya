# The ramen stall

![A small ramen stall at night, on a wooden table](ramen.jpg)

A tiny stall on a wet street corner, like a model on a table: a still, and a film of ten seconds with rain, steam and swinging lanterns. An agent that had never used Duniya made it in 34 minutes. Nothing was brought in from outside: every shape and every texture is made in code.

```sh
examples/ramen/draw.sh           # out/ramen.png and out/ramen.mp4; the film needs ffmpeg
examples/ramen/draw.sh --still   # only the picture
```

It draws off screen, on a Mac with Apple silicon. On other systems it has not been tried.

## Begin a scene of your own

Copy this folder to `examples/yours`, and change `ramen` to your name in `package.blood`, in the `namespace` lines and in `draw.sh`. The workspace finds it by itself.

| File | What is in it |
|---|---|
| `src/ramen.blood` | **Begin here.** Materials, lamps, rain and steam, the camera's way round. `Stall.frame` makes one frame, as plain data |
| `src/shapes.blood` | Rounded boxes, pipes along a path, turned things, cloth. `Kit` gathers them into one mesh for each material |
| `src/pictures.blood` | Textures by rule: brick, asphalt, wood, paper |
| `src/stall.blood`, `src/street.blood` | What stands there |
| `src/main.blood` | The program. A package of its own, because only a package's named `entry` may open the graphics chip |

To work quickly, build once and look often. `--near` gives close-ups of the places you name, each with how many times as large:

```sh
blood build ramen.main --release -o out/ramen
out/ramen look --at 6.4 --near '0,1.2,0.6,4;1.5,0.6,-1.5,4'
```

**What moves** needs where it was a frame ago (`before`, `camera_before`), or it smears.

## What is still weak

- The reflections in the street shimmer in the film's last two seconds, and break into dots at their edges. That is the engine's, not the scene's.
- Lantern light does not come through the awning's cloth. The engine cannot do that yet.
- The lanterns and signs are a glowing core behind a clear painted film, and the dark corners are painted: the engine has no picture for glow and no shade where things meet.
- Puddles are painted into the street's texture. The engine's own `wet` has ripples for a street of full size.
- `check=ok` means that the picture is not black or blank, and no more. Open it.
