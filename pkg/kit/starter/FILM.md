# A scene, cut as a film is cut

A scene of the game can be filmed for a film studio, cut there by hand, and come back into the game as code. The studio is **Bloodshot**, a program of its own. The game does not need it, and all but
the cutting works without it. Get it with `brew install anomalyco/tap/bloodshot`, or from https://github.com/anomalyco/bloodshot.

What is in `sh` below is typed in this folder; `./duniya take --help` has every option. Nothing here opens a window or makes a sound.

## 1. Write the scene

[MORE.md](MORE.md) says under "A scene" how a scene gets into a game. In `game.blood`, in place of `const OPENING`, whole, one of two shots:

```blood
/// Down from the roofs on a crane.
const DOWN: kit.Shot = kit.shot("down", .Crane).about(kit.at(6.0, 1.0, -7.0))
    .mark(0.0 - 0.6, kit.at(2.2, 3.9, -7.0), kit.at(-2.0, 1.0, -1.0)).mark(2.6, kit.at(1.0, 2.1, -6.6), kit.at(-2.3, 1.2, -4.1))
/// The gate, by somebody who holds the camera.
const GATE: kit.Shot = kit.shot("gate", .Shoulder).wide(40.0).mark(0.0, kit.at(-2.0, 1.6, -1.5), kit.at(0.0, 1.4, 6.0))
const OPENING: kit.Scene = kit.Scene { name: "opening", acts: [
    kit.after(0.0).films(DOWN, 0.0)
    kit.after(0.5).speaks("Mira", "They lock up at ten.", 2.0)
    kit.after(3.0).films(GATE, 0.0)
    kit.after(5.0).gives(1.8)
] }
```

And in `door.blood`, into `table`:

```blood
    kit.scenes(mut t, [OPENING])
```

Then let it run to its end and a second more, and have the moves read:

```sh
./duniya load --replace
./duniya step 420
./duniya shots
```

## 2. Take it

```sh
./duniya take --plan
./duniya take
```

`--plan` says how many pictures there will be and how much room they can need, and makes nothing. The take is in `out/takes/opening`: an EXR in linear light for each picture, the sound in three files
(what is all round, what happens, voices), the camera's path, and a list of what happened at which picture. Any studio that reads EXR can use it. Bloodshot imports `take.json` as it is.

| Option | What it does |
|---|---|
| `--rate 25`, `--rate 24000/1001`, `--size 3840x2160` | pictures in a second, and how large they are. The world still goes sixty times a second |
| `--shutter 180` | what moves is drawn out, as a film camera does it. Without this each picture is one moment, and sharp |
| `--light as-lit` | the light alone, for a grade made later. Without this the game's own glare, grade and curve are in the pictures |
| `--files hevc`, `--files prores` | movies in place of the pictures, one for each shot: a thirtieth of the room, or half of it. See below |
| `--exact` | every last bit of the light. Without this it is rounded by less than an eye can see, and takes half the room |
| `--words` | the words of the screen are on them. Without this they become captions in the cut |
| `--after 48` | how many pictures each shot goes on after its cut, so that it can be held longer. A second of them when you say nothing |
| `gate` | one shot by itself |

The same take twice is the same files. After a change of the game, `take` into the same folder draws only what is made from something else now.

**A thousand pictures of 1920x1080 are 3 GB.** To try a cut, take movies: `./duniya take --files hevc` is 0.1 GB, and the cut is the same one. When it stands, `./duniya take` and `./duniya cut` once more put the
pictures under it, and nothing that you did in it is lost. Movies are drawn whole each time and want ffmpeg.

## 3. Cut it

```sh
./duniya cut
```

That makes `out/cut/opening.json`, a project of Bloodshot's: a clip for each shot, with its name; the lines as words you can change; the sound on tracks from 10 on, in a piece for each shot. Look at it
with `bloodshot out/cut/opening.json`, which opens a window. Or change it from here. This puts the second shot first, with its sound left where it was, and trims half a second off the start of the other:

```sh
bloodshot project apply out/cut/opening.json --ops '[{"op":"set","id":"down","fields":{"at":48,"in":12,"duration":60}},{"op":"set","id":"gate","fields":{"at":0}}]' -o out/cut/mine.json
```

The film itself, as one file, is `bloodshot project render out/cut/mine.json -o film.mp4`. **Bloodshot 0.1.1 cannot do that** where it is installed by itself: it is mended in its source, and comes with the release after.

**When the game changes**, take it anew and say `cut` again. Whatever you changed in the project is still there, and the answer lists it. The project as it was lies beside it as `.before.json`.

```sh
./duniya cut opening --to out/cut/mine.json
```

## 4. And back

```sh
./duniya cut-back out/cut/mine.json
```

The answer is the same cut as a `kit.Scene`, to put in place of `OPENING`: another order, a trim, a shot held longer, each line and each sound of the scene where it is now. It is also in
`out/cut/mine.blood.txt`. **What no game has** (a title, a dissolve, an effect, a change of speed) is named with its place in the project, and left out.

Then `load --replace`, `step`, and `take` again: the cameras are where the cut has them. What the scene does not hold is not:

- **The world goes on.** Rain, a lamp that flickers, whoever walks or breathes: they are where they are at that second of the game, and not where they were in the film.
- **The world goes in sixtieths of a second.** At 60 and 30 pictures a second a cut falls on one. At 24 it can fall between two, and the camera is then up to 8 thousandths of a second off. The answer says where.
- A shot that goes with somebody (`.trails`, `.follows`) is made as they go. Cut into its middle, it begins anew there, and it has no pictures after its cut.
- A shot with a mark after its end lands sooner for it. `.lasts(5.0)` makes the move for five seconds, however much of it is seen; `cut-back` writes that where it is needed.

## 5. How it is made: a film from behind the scenes

`./duniya look --xray clay` lays a view of how the picture is made over it, and `--xray fineness+wire` two; `film` and `take` have the same. The names: `wire` `clay` `flat` `normals` `rough` `depth` `lights` `shadow` `occlusion` `reflections` `fog` `effects`
`before-paint` `motion` `fineness` `crowd` `heat` `memory`. In a shot they come one after another, in seconds of the shot: `.peels(1.0, 1.2, .Wire, .Right)` has a line go to the right that leaves edges behind it, `.peels(4.0, 1.2, .Finished, .Grows)` brings the picture
back in a circle, `.edges(2.0, 0.5, 0.4)` lays the edges over whatever there is, `.beside(6.0, 1.0, [.Clay, .Normals])` puts several side by side and `.together(9.0, 1.0)` ends that.

**A second eye.** `.watches(kit.Watch { ghost: 0.4, pyramid: 60.0 })` makes the shot's camera one who looks on: only what the PLAYER's camera has drawn is there, as fine as it has it, and the rest is a thin ghost. So one sees the world come and go as they turn.
With `rides: true` every place of the shot is counted from the player's camera, and `inset: 0.3` stands what that camera sees small in the upper right corner. `kit.own_eye("name")` is a shot through that camera itself. For one picture: `./duniya look --second --view from:0,60,-80:at:0,0,0`.

**Over ticks that are over.** Cameras need not be in the game. A file with a `kit.Scene` in it, shots alone, films what this session has played, from a tick on, and changes nothing: `./duniya take --scene cameras.json --from 600 --counts`. Such a file is

```json
{"name": "from-above", "acts": [
  {"when": 0.0, "does": {"Films": {"over": 0.0, "from": 0.0, "shot": {"name": "above", "by": "Nobody", "cues": [
    {"Stands": {"when": 0.0, "eye": {"x": 0.0, "y": 14.0, "z": -12.0}}}, {"Looks": {"when": 0.0, "at": {"x": 0.0, "y": 0.0, "z": 2.0}}}],
    "made": {"all": [{"To": {"when": 1.0, "over": 1.0, "made": "Fineness", "by": "Right"}}], "watch": {"ghost": 0.4, "pyramid": 12.0}}}}}},
  {"when": 4.0, "does": {"Gives": {"over": 0.0}}}]}
```

A number that goes with a word stands under "0": `"by": {"Slants": {"0": 35.0}}`. `--counts` writes `counts.json` beside the take: for each picture the triangles, draws and copies, by fineness, what was left out, the milliseconds of each pass, and what it was that was drawn by the names of your level, most triangles first: to be drawn over the film, or to find what is dear.

**A place that is streamed** (`kit.Streams`): in the view `memory` each thing has the colour of its page, green there, orange wanted, yellow on its way, red going, dark where only the coarsest is; `pages: true` in the `watch` puts a box round what moves. A picture by itself has all
of its pages at once; with `--disk 8` a take has them as somebody who plays has, from a disk that brings eight megabytes a second.
