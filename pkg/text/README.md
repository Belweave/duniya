# text

Words on the picture: a **subtitle**, a **prompt** and a **pause menu**, laid out as a list of plain items that a painter draws,
and a **judge** that finds what a player could not read. No window, chip, clock or file (`caps: []`). `gfx` does not draw them yet;
[what it has to call](#what-gfx-has-to-call) is below. Much of it is from Bones: [COPIED.md](COPIED.md).

```sh
tools/turn.py blood test pkg/text                                 # the tests; three of them draw on the chip, off screen
tools/turn.py python3 pkg/text/tools/look.py OUT                  # pictures to look at, as PNG files in OUT
tools/turn.py python3 pkg/text/tools/plant.py                     # plants each fault in turn; the named test catches it
```

```blood
let c = text.Canvas.new()                                         // once; holds the letters and the words laid out so far
// each frame, at the size of the output:
c.begin(2560, 1664)
let _ = c.subtitle(line, tick)                                    // nothing outside the line's ticks
c.prompt(text.Action { key: "E", does: "Open the door" })
let _ = c.pause(menu, paused)                                     // nothing unless it is open; takes the words above off
// c.items, back to front, and c.atlas are what to draw
```

| Name | What it is | Example |
|---|---|---|
| `Line` | `who` (may be empty), `words`, and the ticks it stands: from `from` to before `until`. | `text.Line { who: "Mara", words: "Wait.", from: 100, until: 190 }` |
| `Canvas.subtitle(line, tick)` | The line at the foot of the picture, in lines of even length. True if it shows. The tick is the world's, so a replay shows it on the same ticks. | above |
| `Canvas.prompt(action)` | What a button does here, in the middle, above where a subtitle stands. `key` is text: signs of gamepad buttons are not there. | above |
| `Menu`, `Pause`, `Pressed`, `Chose` | The menu's words; its state, two plain values; what went down since the last step; what came of it. The first entry goes on with the game. Run no ticks while `paused.on`. | `match paused.step(text.Pressed { down: true }, menu.entries.len()) { .Entry(n) => .., _ => .. }` |
| `Canvas.pause(menu, paused)` | Draws the menu if it is open, over a darkened picture. | above |
| `Canvas.words(t, room, style)` | Words of your own in a room, and the place they take. `measure` says how large they would be, `plate` puts a box, `cover` clears and darkens all. | `c.words("Chapter one", room, text.Style { size: 40.0 * c.unit })` |
| `Canvas.unit` | Dots to a unit: 720 units are the shorter side of the picture. All sizes in here are in units, so a screen looks alike at every size. | |
| `Canvas.says()` | What can be read on this frame, as text. | `["Mara", "Wait."]` |
| `Item`, `Kind` | A plate (box, radius, colour) or a letter (box, place in the atlas, colour). | |
| `Canvas.bytes(out)`, `ITEM_BYTES`, `WORDS_WGSL` | The items as the shader reads them, and the shader. | |
| `Atlas`, `ATLAS`, `changed()`, `taken()` | The picture of letters, one byte a texel, and which rows of it are new to the painter. `Atlas.of(Font.parse(..))` takes a TrueType face of yours. | |
| `Picture.of(w, h, colour)`, `draw(items, atlas)` | A painter with no chip. The same items give the same bytes. | |
| `Canvas.check()`, `check_screen(canvas, sizes, screen)`, `check_sizes()` | The judge. An empty list is a pass; each `Problem` has a kind and a sentence. | below |
| `check_lines(lines)`, `reading_ticks(words)` | Whether each line stands long enough to be read (20 letters a second at most, a second at least: our choice, not measured) and is gone when the next begins. | |

## The judge

```blood
let found = text.check_screen(mut c, text.check_sizes()) { mut c => let _ = c.subtitle(line, line.from) }
for p in found { say(p.text) }    // 1280x720: "Mara" can have a contrast of 3.4 to 1 over some picture, needs 4.5
```

It looks at the items that were put down, not at what the drawing code meant. `Cut`: no room, a word broken inside, or off the
picture. `Overlap`: over other words, or under a plate. `Faint`: less than 4.5 to 1 over the worst picture that could lie behind,
black to white. `Missing`: a letter the face lacks. `Small`: under 14 dots an em, which the prompt's key reaches when the
shorter side is under 504 dots. `Brief`: from `check_lines`. A game puts its own lines through it, in each language it has.

It cannot say whether words are well chosen, stand in the way of what matters, or are pleasant to read.

## What gfx has to call

`Brush` in [`src/chip_tests.blood`](src/chip_tests.blood) is all the bgpu there is: sixty lines to copy into `gfx`.

1. `package.blood`: `Dep { name: "text", allow_ffi: true }` (the grant is for this package's tests; see its `package.blood`).
2. Once: `let brush = Brush.new(device, format)`, with the format of the last pass's target. It must be **sRGB** (`Rgba8UnormSrgb`
   off screen, the window's own sRGB format in a window): colours leave the shader as light. It is one more pipeline for `PIPELINES`.
3. Each frame the caller fills the canvas at the **output's** size, not the inner one: `canvas.begin(output.width, output.height)`.
4. Before the last pass begins: `let n = brush.fill(device, mut canvas, mut bytes)`. It writes the items, the picture's size and
   the atlas rows that are new. `bytes` is one `Vec<u8>` that is kept.
5. In the last pass (`Studio.record_shown`), after the tone map's `draw(0..3)` and before `end`: `brush.draw(mut show, n)`. One draw,
   premultiplied blend, no depth. A second pass is not needed and would load the whole picture again.

The chip's picture is held to the software painter's: no byte further than 3, and at most one in 100,000 further than 1.

## What it does not do

- Letters that join, stack or run from the right (Arabic, Hebrew, the scripts of India, Thai), Chinese, Japanese and Korean, and accents
  written as signs of their own. The judge names each letter that is not there. The face has Latin to U+017F, Greek and Cyrillic.
- A second weight, italics, colours inside a line, words that fade or type themselves.
- The mouse in the menu, a stick that repeats, settings.
- The first frame with new letters makes them, and asks for memory. Draw a scene's lines once while it loads to have them ready.
