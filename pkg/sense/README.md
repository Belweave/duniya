# sense: what an agent sees

`sense` takes the things of a running session as plain data, draws them off screen, and gives back the picture
**and a report that needs no eyes**: which named things are in view, where on the picture, on how many dots, how
far, what is hidden behind what, and whether the picture is lit at all. The daemon's `look` command is
built on it.

It depends on `gfx` only. It does not know the simulation: whoever holds the world hands its bodies over as
`sense.Thing`s. It opens no window, writes no file and reads no clock.

The numbers below are of a MacBook Air M3 with Blood 0.0.24 and bgpu `bgpu-native-v0.1.3`, unless it says
otherwise. The repository's gate runs `try.sh` on Linux (llvmpipe) too.

## Try it

    BLOOD_NO_VERDICT_CACHE=1 blood test pkg/sense     # 35 tests; 3 of them draw on the chip
    pkg/sense/tools/try.sh                            # six views of a test room; ends `try GREEN ...`
    pkg/sense/tools/try.sh --plant wall-gone          # ends `try RED plant=wall-gone by=coin-hidden-by-wall ...`, exit 3
    pkg/sense/tools/try.sh --time                     # what a device and a look cost on this machine
    python3 pkg/sense/tools/plant.py                  # planted=86 caught=86 survived=0 (some twenty minutes)

`try.sh` writes under `pkg/sense/out/` (ignored by git) and nowhere else: for each view `NAME.png` and
`NAME-marked.png`, and for the fit view also `fit-ids.png`, `fit-depth.png`, `fit.txt` and `fit.json`.
Its plants are `no-light one-colour no-things wall-gone crate-gone roof grain-grown walker-turned camera-nudged
ball-nudged no-marks`; each spoils the room or the look in one way, and the last line names the check that caught it.

## The call

```blood
// Once, around the loop of whoever looks often (see "One device, kept"):
provide { std.Unsafe } {
    provide { gfx.Below, gfx.Gpu.Bgpu(gfx.Target.OffScreen) } {
        // Each time a look is asked for:
        let ask = sense.Ask.of(things)                       // every thing in view, 960x600, by day
        ask.view = sense.View.from_text("behind:walker") ?? .Fit
        let seen = sense.look(ask)?                          // needs { gfx.Gpu } fails { sense.Error }
        let text = seen.report.text(20)                      // one screen of text
        let json = seen.report.json()                        // the same report, every field
        let png = seen.marked_png()                          // PNG bytes; writing them is the caller's business
    }
}
```

`things` is a `Vec<sense.Thing>`. From the simulation's frame a caller makes them like this (the names on the right
are `sim`'s, which `sense` never sees):

| What the world has | The `Thing` |
|---|---|
| the ground | `Thing { number: 1, name: "ground", shape: .Ground, colour, position: gfx.v3(0.0, 0.0, 0.0) }` |
| a walker at `position`, facing `f` | `shape: .Capsule { radius, half_height }`, `rotation: gfx.Quat.about(gfx.v3(0.0, 1.0, 0.0), f)` |
| a body with `position` and `rotation` | `shape: .Box { half }` or `.Sphere { radius }`, the same position and rotation |

A thing's own +z is its forwards, as in the simulation ("forwards is `(sin facing, 0, cos facing)`"), which is what
`View.Behind` goes by. A capsule's `position` is its middle, not its feet.

## What goes in

| Name | What it is | Example |
|---|---|---|
| `Thing` | `number` (the caller's, unique among the things given, not `gfx.NOTHING`), `name`, `shape` (`gfx.Shape`), `colour`, `position` (metres, y up), `rotation` (none if left out), `moves` (whether it can move: a body the simulation carries, a walker; `false` if left out). The ground is a thing like any other. | `sense.Thing { number: 7, name: "ball", shape: .Sphere { radius: 0.4 }, colour: gfx.rgb(0.8, 0.2, 0.2), position: gfx.v3(1.0, 0.4, 0.0) }` |
| `Ask` | `things`, `view`, `size`, `light`. | `ask.size = gfx.Size { width: 480, height: 300 }` |
| `Ask.of(things)` | An `Ask` with `View.Fit`, `WIDTH` by `HEIGHT` (960 by 600), `Light.day()`. | `sense.Ask.of(things)` |
| `Light` | `sun` (`gfx.Sun`), `ambient`, `sky`. | `ask.light = sense.Light.out()` |
| `Light.day()` | A sun from the upper right in front, some light from all round, a blue sky. | |
| `Light.out()` | Every light out and a black sky: what a look shows when the light is lost. The report calls it `black`. | |
| `View` | From where to look; see the next table. | `ask.view = .Above` |
| `View.from_text(text)` | A view from its text, `.None` if it is none. This is what makes a `look` command's `view` argument one line. | `sense.View.from_text("from:6,2,1:at:0,0.5,0")` |
| `view.to_text()` | The text `from_text` reads back to the same view. | `"behind:walker"` |
| `VIEW_FORM` | One line that says how a view's text is written, for a help text or an error. | |
| `camera_text(camera)` | A `gfx.Camera` as a view's text: `camera:` and twelve numbers. | `sense.camera_text(c)` |
| `view_showing(things, numbers, size)` | A view that shows the things with these numbers, tried by rays before it is named: `moving` when that shows them all, or else a place that shows the first. `.None` when nothing tried shows it, because it is shut in. For whoever holds a report that says a thing is hidden. | `sense.view_showing(things, .Vec{4}, size)` |
| `camera_for(things, view, size)` | The camera a view means for these things, without looking. `fails { sense.Error }`. | `sense.camera_for(things, .Fit, size)?` |
| `FOV_Y` | The angle from the top of the picture to the bottom when the view does not give one: 60 degrees, in radians. | |
| `MOST_DOTS` | The largest picture, each way: 8192. | |

### Views

| View | Text | Where the camera stands |
|---|---|---|
| `.Fit` (the default) | `fit` | In front, to the right and above: along `(0.7, 0.5, 1.0)` from the middle of the things, as near as still holds every thing but the ground with a twenty-fifth of the picture's smaller side to spare. The same things and size give the same camera. |
| `.Moving` | `moving` | The things whose `moves` is true are framed, not the room about them. Corners are tried in one order (sloping down at about 37, 52 and 68 degrees, then nearly straight down), and the first camera that stands in no thing and sees at least six tenths of every one of them is taken; when none does, the one whose worst-seen thing is seen best. With nothing that can move it is `fit`. The same things and size give the same camera. |
| `.Above` | `above` | Straight above, as near as holds everything. On the picture x runs right and z runs down. |
| `.Front` | `front` | On the +z side, looking back along z. x runs right, y up. |
| `.Side` | `side` | On the +x side, looking back along x. y is up and z runs **left**. |
| `.From { eye, at }` | `from:X,Y,Z:at:X,Y,Z` | At `eye`, looking at `at`. Things may well be outside this view; the report says which and on which side. |
| `.Behind { thing }` | `behind:NAME` or `behind:#NUMBER` | Behind and above one thing, looking the way its +z points. `NAME` must be the name of exactly one thing. |
| `.Exact(camera)` | `camera:` and eye, target, up, the angle in radians, near, far | Exactly this `gfx.Camera`. A report's `camera.again` is this text: give it back to take the same look again. |

The fitting views put the middle of the things (the middle of the box that holds all but the ground) in the middle
of the picture. With no thing but a ground they look at a ball of five metres about it.

### What is refused

`look` fails with `sense.Error { code, why }`. `code` is one word to branch on, `why` is for the reader.

| `code` | When |
|---|---|
| `same_number` | Two things share a number. `why` names the second. |
| `bad_number` | A thing's number is `gfx.NOTHING` (4294967295), which the id picture keeps for "nothing here". |
| `bad_thing` | A thing's position is not a number. |
| `bad_size` | A side of the picture is 0 or over `MOST_DOTS`. |
| `no_such_thing`, `two_such_things` | `View.Behind` names none of the things, or more than one. |
| `bad_view` | A camera that looks at where it stands, whose up is along its way, whose angle is not between 0.001 and 3.1, whose near is not above 0 or whose far is not beyond near, or that holds something that is not a number. |
| `gpu` | The renderer refused: more than 4096 things, or the chip failed. `why` is `gfx.GpuError`'s. |

No adapter at all is not a `sense.Error`: it is `gfx.GpuError` from providing `gfx.Gpu.Bgpu`, before any look.
A caller that wants a report on such a machine can call `look_by_rays` (below).

## What comes out

`sense.look(ask) -> Seen`. `Seen` holds `report: Report` and `picture: gfx.Picture` (colour, depth and ids of
the same view, dot for dot).

### The report

Plain data: every type derives `std.Json` and `std.JsonSchema` with a doc line on each field, which is what
`cmd` asks of a command's result. Field types are `u32`, `u64`, `f32`, `bool`, `str`, structs and `Vec`s of them.

| Field of `Report` | What it says |
|---|---|
| `width`, `height` | The picture's size in dots. |
| `view` | The view asked for, as text. |
| `camera` | `CameraUsed`: `eye`, `target`, `up` (each a `Place { x, y, z }`), `fov_y`, `near`, `far`, and `again`, the text that takes exactly this look again. `camera.camera()` is the `gfx.Camera`. |
| `chip` | Who drew it: `Apple M3 (Metal)`; `rays (no chip)` from `look_by_rays`. |
| `hash` | `b3:` and 32 hex digits, of the bytes of all three pictures. The same on the same chip for the same ask. |
| `verdict` | `ok`; `black` (no dot brighter than 15 of 255); `empty` (no thing is on the picture); `flat` (the brightness varies by under 4, or under 16 colours among 4096 sampled dots). The first that holds, in that order. |
| `lit` | Not black. |
| `luma_mean`, `luma_min`, `luma_max`, `luma_spread`, `colours` | The figures the verdict is made from (`gfx.Looked`). |
| `given`, `seen`, `partly_hidden`, `hidden`, `outside`, `too_small`, `not_drawn` | How many things, and how many in each state. `seen` counts `seen` and `partly-hidden`. `seen + hidden + outside + too_small + not_drawn == given`. |
| `things` | One `ThingSeen` for each thing given, in the order given. |
| `not_told` | What the report does not tell. Never empty: the first line is always that nobody has looked at the picture. |

| Field of `ThingSeen` | What it says |
|---|---|
| `number`, `name` | The caller's. |
| `state` | `seen`, `partly-hidden`, `hidden`, `outside`, `too-small` or `not-drawn`: see below. |
| `why` | One sentence: where it is, or why it is not seen and what hides it. |
| `dots` | How many dots of the picture show it (from the id picture: exact). |
| `would_dots` | How many dots it would cover if it stood alone, by rays through the dots' middles. |
| `covered_dots` | On how many of those the picture shows another thing that is nearer. |
| `share` | `dots / would_dots`, at most 1: how much of it is seen. |
| `left`, `top`, `right`, `bottom` | The box that holds its dots: columns and rows counted from 0 at the left and the top, both ends included. All 0 when no dot shows it. |
| `middle_x`, `middle_y` | The mean column and row of its dots. Rounded, it is a dot to ask about; add a half for a place on the picture. |
| `at_edge` | Its box touches the picture's edge: more of it may lie outside. |
| `nearest` | Metres ahead of the camera (along the way it looks, as the depth picture has it) to the nearest dot that shows it. |
| `distance` | Metres in a straight line from the camera to the thing's `position`, seen or not. |
| `hidden_by`, `hidden_by_more` | `HiddenBy { number, name, dots }`: the things seen on its covered dots, the one on most dots first, three at most (`HIDDEN_BY_ROWS`); and how many more there are. |

`report.text(rows)` is the report as one screen of text: four lines above a table, one row for each of the first
`rows` things, a line that says how many rows were left out if any were, and the `not_told` lines.
`report.json()` is every field. `report.held()` is the line that must be the same on every chip (below).

### The six states, exactly

For each thing three numbers are counted. **V** (`dots`): the dots whose id is the thing's, read off the id
picture the chip drew. **W** (`would_dots`): the dots whose middle a ray from the camera would hit the thing at,
if nothing else were there; the sums know the exact ball, box, capsule and ground. **C** (`covered_dots`): those of
the W dots where the picture shows *another* thing whose depth there is nearer than this thing would be, by more
than one centimetre and a five-hundredth of the distance.

Taken in this order, the first that holds:

1. A **ground** with V > 0 is `seen`, whatever stands on it. Its `covered_dots` and `hidden_by` are still filled.
2. `outside`: V is 0 and its outline misses the picture (the `why` says `left of`, `right of`, `above`, `below`
   the picture, and how far it is), or all of it is behind the camera or nearer than `near`, or all of it is
   beyond `far`, or it is a ground and the camera is under it.
3. `hidden`: V is under 4, W is above 0, and at least half of the W dots are covered. With V of 1 to 3 the `why`
   says where those dots are.
4. `too-small`: W is under 4 (`SMALL_DOTS`). It may still show on a dot or two, and the row then says where.
   Which of one or two dots a chip gives such a thing differs from chip to chip, so the state goes by W alone.
5. `not-drawn`: V is 0 though W is 4 or more and less than half of it is covered. The sums say it is in the
   open and the picture shows it nowhere. With a renderer that works this does not happen; the text report then
   says `NOT DRAWN` in its counts.
6. `partly-hidden` if C is above 2 (`PART_DOTS`) and above a fiftieth of W (`PART_SHARE`); else `seen`.

**What "partly hidden" means here.** More than a fiftieth of the dots the thing would cover show another thing
that is in front of it. `share` says how much is left, and `hidden_by` names what is *seen* on the covered dots:
at each dot, the nearest thing. Something that stands between the two but is itself covered there is not named
for that dot.

**What it cannot tell.**

- Which part is hidden. A walker whose head is behind a wall and one whose feet are, are both "60% seen".
- Whether what is left can be made out. A grey thing before a grey wall is `seen`; so is a thing in deep
  shadow, as long as the picture as a whole is not `black`.
- The part outside the picture. W counts dots on the picture only, so a thing half off the edge is `seen` with
  `share` 1 and `at_edge` true, not `partly-hidden`.
- A thing's own far side. That is not hiding.
- Cover by anything nearer than a centimetre and a five-hundredth of the distance: a rug five millimetres over a
  floor is drawn on top of it and is not said to cover it. Without that margin a crate would hide the ground it
  stands on along the whole line where they meet.
- Edges, to the dot. Rays go through the middles of dots, and the chip fills edges by its own rule; V, W and C
  can each be off by about as many dots as the outline is long. For a thing of under fifty dots `share` is coarse.
  A thing thinner than a dot may be missed by both.
- A thing that comes nearer than `near`, or round the camera: its outline cannot be worked out, every dot of the
  picture is tried, and the part cut off by `near` counts as not there.
- A shape the sums do not know. They know the four of `gfx.Shape`. When `gfx` gets another, `sense`'s two
  `match`es on the shape stop compiling until it is taught.
- Just at a line (C at a fiftieth of W; V at 3 or 4), two chips may put a thing on different sides of it.

## Asking a dot

`seen.at(x, y) -> Dot`: `x`, `y`, `what` (`thing`, `nothing` for sky, `off` when the dot is not on the picture),
`number`, `name`, `ahead` (metres), `red`, `green`, `blue` (0 to 255, as drawn). `Dot` derives `std.Json` and
`std.JsonSchema` like the report.

```blood
let dot = seen.at(480, 300)      // Dot { what: "thing", number: 2, name: "crate", ahead: 4.2, .. }
```

## The marked picture

`seen.marked_png()` is the colour picture with a white box (and a black one outside it) round every thing that
at least one dot shows, and its number in white on a black plate above the left end of its box. `seen.marked()` is
the same as bytes (red, green, blue, 255 for each dot). The digits are a five by seven font written in `mark.blood`;
there is no font file and no library. They are drawn twice as big on a picture at least 300 dots each way.

A number that would lie on another number, or over the middle of another thing, is written at another corner or
edge of its own box, in one fixed order; when every such place is taken it is moved down until it is clear of the
other numbers. So every number can be read, and in a stack each stands on its own crate when there is room; the
report's `left` and `top` say whose it is. A thing that no dot
shows gets no mark.

| Name | What it is | Example |
|---|---|---|
| `mark(rgba, size, report)` | The marking itself, for any bytes and report. | `sense.mark(seen.picture.colour, seen.picture.size, seen.report)` |
| `plates_of(report)` | Where each thing's number is written: one `Plate { x, y, width, height, scale }` for each row, of no size for a thing with no dots. | `sense.plates_of(seen.report)[1]` |
| `read_plate(rgba, size, plate)` | The number written on a plate, read back by the font; `.None` if it is not digits. A marked picture can be checked without eyes. | `sense.read_plate(seen.marked(), size, plate) == .Some(12)` |
| `mark_scale(size)` | 2 or 1: how big the font is drawn. | |
| `digit_dot(digit, x, y)` | Whether a dot of a digit's five by seven is inked. | `sense.digit_dot(7, 0, 0)` is `true` |
| `DIGIT_WIDTH`, `DIGIT_HEIGHT` | 5 and 7. | |

## PNG bytes, not files

`seen.colour_png()`, `seen.marked_png()`, `seen.ids_png()` (one flat colour for each thing), `seen.depth_png()`
(nearer is lighter). Each is a `Vec<u8>` that is a PNG file. `sense` does not write them.

## With no chip

| Name | What it is | Example |
|---|---|---|
| `look_by_rays(ask)` | The same `Seen`, the picture made by rays on the CPU. Ids and depth are what a chip gives, to the dot at edges, so every count, box and state is within the tolerances below. The colour is flat, with no shadows and no squares on the ground: good for the verdict's numbers, not for judging looks. `chip` is `RAYS`. Needs no `Gpu`. | `sense.look_by_rays(ask)?` |
| `cast(things, camera, size, light)` | Just the picture by rays. | `sense.cast(things, camera, size, sense.Light.day())` |
| `read(things, view, camera, picture, chip)` | Just the report, from any picture of those things taken with that camera. `look` is `camera_for`, `gfx.render`, `read`. | `sense.read(things, .Fit, camera, picture, "my chip")` |
| `read_drawn(things, view, camera, size, colour, ahead, chip)` | The report and the ids, from a picture that somebody else drew with true shapes: its colours and how far ahead the first solid surface is at each dot. A dot is the smallest thing's in whose box that surface lies, so a hollow thing hides nothing by its box. `Thing.clear` hides nothing at all. | `sense.read_drawn(things, .Exact(camera), camera, size, colour, ahead, "my chip")` |
| `RAYS` | `rays (no chip)`. | |
| `test_room()`, `ROOM_GROUND` .. `ROOM_POST`, `ROOM_FACING` | Nine things that between them are seen, partly hidden, hidden and too small; what `try.sh` and the tests look at. | `sense.Ask.of(sense.test_room())` |
| `fixed(x, places)` | A number with 0, 1 or 2 places, as the text report writes them. | `sense.fixed(3.14159, 2)` is `3.14` |

`look` through `gfx.Gpu.TestBox` (a `Gpu` with no chip that gives one flat grey) is how the wiring is tested with
no chip. Of the 35 tests 32 need none: rays, views, every state, the verdict, the text, JSON, the font, the marks,
the refusals, the tolerances.

## From chip to chip

The picture's bytes, and so `hash`, differ between kinds of chip (the same on an M3 and an M4, different on
llvmpipe). `luma_*` and `colours` differ a little with them. `chip` is the chip's name. Everything else is held
equal, like this:

- **Exactly equal:** `width`, `height`, `view`, `camera`, `given`, the order of `things`, every `number`, `name`,
  `would_dots`, `distance`, and `verdict` unless a picture sits at one of the verdict's lines.
- **Equal in `report.held()`**, a line such as
  `960x600 fit ok: 1=seen 2=seen 3=seen 4=seen 5=seen 6=hidden<5 7=seen 8=too-small 12=seen`: each thing's
  state, with `partly-hidden` under `seen`, and for a hidden thing what hides it first. `try.sh` prints one for each
  view and, on its last line, `held=b3:...`, a hash of all six. **Two machines that run `try.sh` should print the
  same `held=`.** On the M3 it is `b3:1f659396652c8636`.
- **Within tolerances** (`sense.differs`, `sense.differences`): `dots` and `covered_dots` within 12, or 3 in a
  hundred if that is more; each side of the box and the middle within 2 dots; `nearest` within 2 cm and 1 in a
  hundred; `seen` against `partly-hidden` only when the covered dots are that close.

How this is tested on one machine: the chip's report is compared with the rays' report of the same ask, from six
views at two sizes (a test, and the check `chip-agrees-with-rays` in `try.sh`). The rays are the same sums on every
machine, so two chips that each agree with them agree with each other within twice the tolerance. What the M3's
chip was actually apart from the rays by: 345 dots at most (0.84% of the thing), one dot on a box side, 0.20 cm.

Not proved: that the sums themselves give the same `would_dots` on Linux as on macOS. They use `core.maths` and
`f32`; if a sine differs in its last bit between the two, a dot at an outline could flip. The `held=` hash
would not notice a flip of one dot; it would notice a state that changed.

## One device, kept

`gfx.Gpu.Bgpu(target)` makes the device when it is provided and keeps it, with its pipelines and buffers, until
the `provide` ends. So: **provide it once around the daemon's loop, and call `sense.look` inside as often as
wanted.** Nothing in `sense` makes or holds a device. A test looks five times in one `provide`, at two sizes and
from three views, and gets the same hash for the same ask each time.

What it costs on the MacBook Air M3 (Blood 0.0.24, `--release`, the nine things of the test room; the whole
program timed from outside, best of three runs; measured three times at 960 by 600 on a machine that was
also building, with load averages of 5.4, 8.4 and 6.4):

| | 960 by 600 | 320 by 200 |
|---|---|---|
| the program starting and stopping, no device | 3 ms | 3 ms |
| making the device | 19 to 21 ms | 20 ms |
| the first look | 27 to 30 ms | 9 ms |
| each later look | 20.8 to 22.4 ms | 3.4 ms |
| of which reading the picture into a report | 18.2 to 18.7 ms | 2.1 ms |
| a look by rays, no chip | 65 to 67 ms | 7 ms |

So on this chip a second look costs about three quarters of a first, and a look with a device made for it costs
about 50 ms against 21 ms with the device kept. Nearly all of a kept look is `read`, which goes with the number of
dots: the tallies, the rays for `would_dots`, and the hash of seven megabytes of picture. The chip's own share is
2 to 4 ms. On llvmpipe none of this has been measured: `pkg/sense/tools/try.sh --time` prints the same line
there, and `--time --width 320 --height 200` the smaller one.

## Grants (`caps`) and why

`sense` asks for `[.Env, .Stdio, .Fs]` and must be given them by whoever depends on it:

    Dep { name: "sense", allow_ffi: true, caps: [.Env, .Stdio, .Fs] }

`.Env` and `allow_ffi` are `gfx`'s and bgpu's (the system's graphics API, and `WGPU_*` settings). `.Stdio` and
`.Fs` are `gfx`'s too, for the part of its program that it still holds; `sense.try.main` is a package of its own
(`program/`). The library prints nothing and writes nothing. The depending package also needs `gfx` among its own deps to name `gfx.Shape`, `gfx.v3` and `gfx.Gpu`.

## Tests and plants

`blood test pkg/sense` runs 35 tests. The three on the chip fail, naming the missing adapter, on a machine with
none; none is skipped. `python3 pkg/sense/tools/plant.py` plants 86 faults, one at a time, in the source and
counts a fault as caught only when the test named for it fails at the assert named for it. Four of them are
faults in the try program itself, caught when `try --plant NAME` no longer ends RED by the check named for it.

## Not here

Listening, or any sense but sight. Looking through a window. Pictures over time (film strips).
Text on the marked picture other than numbers. Meshes other than `gfx`'s four shapes.
