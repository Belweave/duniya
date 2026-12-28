# The ramen stall

![A small ramen stall at night, on a wooden table](ramen.jpg)

(The picture is what a browser draws, 1920x1200 made smaller.)

A tiny stall on a wet street corner, like a model on a table: a still, and a film of ten seconds with rain, steam and swinging lanterns. An agent that had never used Duniya made it in 34 minutes; it was redrawn since with the engine's newer light. Nothing was brought in from outside: every shape and every texture is made in code.

```sh
examples/ramen/draw.sh           # out/ramen.png and out/ramen.mp4; the film needs ffmpeg
examples/ramen/draw.sh --still   # only the picture
```

```sh
tools/quiet.sh run out/ramen pace      # what its frames cost at 1920x1200 from 1280x800, and what each part adds
out/ramen look --quality 1             # any command, with looks traded for time: 3 (all) to 0
```

In a browser, looked round by hand ([live](https://duniya.belweave.com/demos/ramen-stall/)); it needs `wasm-ld`, see [`pkg/page`](../../pkg/page/README.md):

```sh
python3 pkg/page/tools/page.py examples/ramen/app.json     # out/page, a folder for any web server
```

There it paints its surfaces anew at each visit, 3 seconds long, and shows 60 frames a second at 1920x1200, each made in 7.7 ms at the median and 8.9 for
the 99th of 100 (the same Mac, Chrome 159 with no window, one step below full quality).

At full quality the ten seconds take 10.1 ms a frame of the chip at the median and 10.3 for the 99th of 100 (MacBook Air M3, macOS 27.0.1, a quiet
machine); a frame at 60 a second has 13.5. The first start paints the surfaces, some seconds long, and keeps them in `kept` beside the pictures.

It draws off screen, on a Mac with Apple silicon. On other systems it has not been tried.

## Begin a scene of your own

Copy this folder to `examples/yours`, and change `ramen` to your name in `package.blood`, in the `namespace` lines and in `draw.sh`. The workspace finds it by itself.

| File | What is in it |
|---|---|
| `src/ramen.blood` | **Begin here.** Materials, lamps, rain and steam, the camera's way round. `Stall.frame` makes one frame, as plain data |
| [`pkg/scenery`](../../pkg/scenery/README.md) | Not here but the engine's: rounded boxes, pipes, turned things, cloth; brick, asphalt, wood; steam, smoke, fire, rain |
| `src/pictures.blood` | What only this stall has: its awning, signs, paper, window and poster, by rule |
| `src/stall.blood`, `src/street.blood` | What stands there |
| `src/eye.blood`, `page/` | The camera in somebody's hand, and the program that a browser runs |
| `src/main.blood` | The program. A package of its own, because only a package's named `entry` may open the graphics chip |

To work quickly, build once and look often. `--near` gives close-ups of the places you name, each with how many times as large:

```sh
blood build ramen.main --release -o out/ramen
out/ramen look --at 6.4 --near '0,1.2,0.6,4;1.5,0.6,-1.5,4'
```

**What moves** needs where it was a frame ago (`before`, `camera_before`), or it smears.

## What is still weak

- Reflections shimmer about a third less than they did, and most at the rims of puddles. What is not in the picture is not in them.
- Shade where things touch is from the lamp inside, the street lamp and the moon. The small lamps have none, so the stools stand a little lightly.
- The fog lies before the window too, so its darkest parts are not as dark as they are painted.
- `check=ok` means that the picture is not black or blank, and no more. Open it.
