# Making things in Blood

A wheel, a chair, a creature, a space ship, a tree, a sheet of tiles: each is a small Blood program with one function, `make`. `duniya thing-make FILE` builds it, runs it, writes the `.glb`, says what is wrong
with it and draws it. No chip, no window, no other language. The same program gives the same bytes on every machine.

```sh
duniya guide making                                        # the whole of it on one page, with a bucket to begin with
duniya thing-make my-things/src/wheel.blood --to out # about two seconds the first time, under one when nothing changed
duniya thing-check out/wheel.glb --all                     # what is wrong, part by part; any .glb or .fbx, whoever made it
duniya thing-look out/wheel.glb --mode clay                # from several sides; a back that shows, which no game draws, is red
duniya thing-weigh                                       # what all models of the level take of the chip, and which pictures could be small
duniya thing-mend out/wheel.glb                            # turns bodies that look inwards round, in the file itself
duniya thing-mend out/rock.glb --shut 0.3                  # and gives a back to what was carved for one who stands before it
duniya words lathe --of forge                              # what a word does, and what it takes
duniya words cells_n --of core                             # the same of noise and sums; `--of glb` for points, places and stuffs
```

| Where | What it is |
|---|---|
| [`pkg/forge`](../pkg/forge/README.md) | Shapes, stuffs, pictures by rule, hinges, bones, clips |
| [`pkg/glb`](../pkg/glb/README.md) | A model as plain data: read, written, judged, and surveyed part by part |
| [`pkg/figure`](../pkg/figure/README.md) | A person out of a clay: thinned, with joints, a face and moves |
| [`pkg/easel`](../pkg/easel/README.md) | Pictures without a chip: models, numbers, sheets, two pictures held against one another |
| `core.noise` | Grain, stains, stone, for a picture or for a point in space |

### Ways to look at a thing

| `duniya thing-look FILE ..` | What one sees |
|---|---|
| `--view left:0.8`, `--view round:35,20`, `--view from:1,1,2:at:0,0.5,0` | It from there; as many as you like |
| `--mode clay`, `parts`, `wire`, `plan` | Its shape, with every back that shows in red; its parts in colours; its triangles; pale lines on blue |
| `--turn door_l=y:-62` | Parts away from their places |
| `--apart 0.5` | How it is put together |
| `--slice x=0` | Into it, and how thick its walls are |
| `--beside` | It beside a coin, a cat or a person |
| `A.glb B.glb C.glb --row` | All of them on one ground, small to large, to one scale: what has the wrong size is seen at once |
| `--clip walk` | Six moments of a clip |
| `--turns 36 --to out/it.mp4` | It turning; without ffmpeg a PNG that moves in a browser |

## Read these first

The shelf is forty programs of under a hundred lines, each with three numbers to change. `duniya thing NAME --code` puts one into your game, to change. Five that share little:

| | What it shows |
|---|---|
| [A cart](../pkg/shelf/src/cart.blood) | Boxes and discs, a load by a rule, and wheels that are parts of their own and turn |
| [A hound](../pkg/shelf/src/hound.blood) | A skin on joints, `held_near`, and clips made by waves: it walks and its feet do not slide |
| [A tree](../pkg/shelf/src/tree.blood) | A rule that forks, and `forge.dice` from a seed: another seed is another tree |
| [A windmill](../pkg/shelf/src/windmill.blood) | One part made once and turned round a hub |
| [A wall of bricks](../pkg/shelf/src/bricks.blood) | A picture and no model: colour, bumps and roughness that go on into themselves |

What to take from them: a rim is a CLOSED ring, down the outside and up again inside, for one sheet would be seen from behind and not be there. A sheet by a rule and then a thickness makes most things that are neither turned nor drawn
along a way: a mudguard, a shoe, a leaf, a hull. What is not there as a shape is cut: `wall.without(window)`, `body.fused(tower)`, both closed; `.rounded(0.004)` then takes the sharpness from every edge.
`m.touch("tyre", "rim")` writes into the file that two parts are meant to touch, and every later check holds them to it.

## Before it goes into a game

1. Read what `thing-make` says. A FAULT is wrong in every use; a note may be meant.
2. Open the sheet. The checks do not know whether it is good.
3. In a level: `kit.model("things/wheel.glb", ..)`. `duniya guide models` has the rest.
