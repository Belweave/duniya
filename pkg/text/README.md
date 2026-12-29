# text

Letters, plates, strokes, rings and pictures over a picture, laid out as a list of plain items that a painter draws, and a **judge** that finds what a player could not read and what stands in the
way. It has no look of its own: which words there are, where they stand and what they are written on is a game's to say ([`kit`'s `words.blood`](../kit/README.md)), and
[`stage`'s `speech.blood`](../stage/README.md) brings the two together. No window, chip, clock or file (`caps: []`). Some of it is from Bones: [COPIED.md](COPIED.md).

```sh
tools/turn.py blood test pkg/text                                 # the tests; three of them draw on the chip, off screen
tools/turn.py python3 pkg/text/tools/look.py OUT                  # pictures to look at, as PNG files in OUT
tools/turn.py python3 pkg/text/tools/plant.py                     # plants each fault in turn; the named test catches it
```

```blood
let c = text.Canvas.new()                                         // once; holds the letters and the words laid out so far
let hand = c.atlas.add(text.Font.parse(bytes)?)                   // a face of the game's own, .ttf or .otf
// each frame, at the size of the output:
c.begin(2560, 1664)
c.opens("prompt", .None, false)                                   // a thing with a name, for the judge
c.board(text.rect(900.0, 1100.0, 500.0, 120.0), text.Board { fill: text.rgb(0xffcf2e), rough: 4.0, tail: 60.0, tip: text.spot(-200.0, 160.0) })
let _ = c.words("Open the gate", text.rect(930.0, 1120.0, 440.0, 80.0), text.Style { size: 40.0 * c.unit, face: hand, colour: text.rgb(0x1b1714) })
c.closes()
// c.items, back to front, with c.atlas and c.sheet are what to draw
```

| Name | What it is |
|---|---|
| `Canvas.words(t, room, style)` | Words in a room, and the place they take. `measure` says how large they would be. `Style`: size, colour, `face`, `line`, `apart`, `slant`, an `edge` round the letters, a `shade` behind them, digits of one width, lines of even length |
| `Canvas.board(r, board)`, `plate`, `cover` | A box: round, clear, with a rim, a shadow, a tail to a `tip`, an edge that wanders like torn paper (`rough`, `seed`; `ends`: only its two ends, like tape); a plain one; the whole picture |
| `Canvas.line`, `ring`, `picture` | A stroke; a ring, a part of one or a disc; a picture of the sheet, whole or with a rim that keeps its shape |
| `Canvas.way`, `Way.turned` | How what is put down from now on is moved, turned, scaled, and how far it is seen |
| `Canvas.unit` | Dots to a unit: 720 units are the shorter side of the picture |
| `Canvas.opens`, `closes`, `safe`, `figure` | A thing with a name, what it is about, and whether it is meant to cover; the safe picture; the player's figure in it. Only the judge reads them |
| `Atlas`, `Font.parse`, `Sheet.add` | Letters as distances, one byte a texel, 2048 by 2048, of up to eight faces; and the game's own pictures, with four smaller sizes of each. `changed()` and `taken()` say which rows are new to the painter |
| `Item`, `Canvas.bytes`, `ITEM_BYTES`, `WORDS_WGSL` | What a painter gets: 80 bytes each, and the shader. Letters with an edge and a shadow are three items each |
| `Picture.of(w, h, colour)`, `draw(canvas)` | A painter with no chip. The same items give the same bytes |
| `Canvas.check()`, `check_on(dots)`, `covered()`, `check_screen(canvas, sizes, screen)`, `check_lines(lines)` | The judge |
| `Pause`, `Pressed`, `Chose` | How far a menu is, two plain values. What it looks like is not here |

## The judge

```blood
for p in c.check() { say(p.text) }        // over the worst picture that could lie behind
for p in c.check_on(dots) { say(p.text) } // over this one picture, as `duniya look` does it
```

It looks at the items that were put down, not at what the drawing code meant. Of words: `Cut`: no room, a word broken inside, or off the picture. `Overlap`: over other words, or under a plate. `Faint`: less than 4.5 to 1
against what lies behind. `Missing`: a letter the face lacks. `Small`: under 14 dots an em. `Brief`: from `check_lines`. Of the things that `opens` names, unless they are meant to cover:
`OnFigure`: over more than 6 % of the player's figure, or 15 % of its upper sixth, the head. `OnThing`: over more than 35 % of what it is about. `Unsafe`: outside the safe picture. `SamePlace`: two on one place.

It cannot say whether words are well chosen or pleasant to read. The figure is a box around the walker as the picture shows it, so a hand held out is not in it.

## How gfx draws them

```blood
canvas.begin(size.width, size.height)                             // the size of the picture that is shown, not the inner one
gfx.Frames.write(mut canvas)?                                      // or gfx.Gpu.write: over the next picture, and that one only
```

`Brush` in [`gfx`'s `words.blood`](../gfx/src/words.blood) copies the items, the picture's size and the rows of the atlas and the sheet that are new, and makes one draw at the
end of the last pass: premultiplied blend, no depth, on an **sRGB** target, for colours leave the shader as light. A painter that is new to a canvas needs the
whole atlas once, for `changed()` tells of each letter once and may have told another painter. The `Brush` in
[`src/chip_tests.blood`](src/chip_tests.blood) is the same for this package's own tests, which cannot name `gfx`. Who depends on `text` writes
`Dep { name: "text", allow_ffi: true }`: the grant is for those tests.

The chip's picture is held to the software painter's: no byte further than 3, and at most one in 100,000 further than 1.

## What it does not do

- Letters that join, stack or run from the right (Arabic, Hebrew, the scripts of India, Thai), Chinese, Japanese and Korean, and accents
  written as signs of their own. The judge names each letter that is not there. The engine's own face has Latin to U+017F, Greek and Cyrillic.
- Colours inside a line, a face's own pictures of letters, variable faces (their first shape is taken), ligatures and a face's other features: of those only kerning is read.
- The first picture with new letters makes them, and asks for memory; so does a letter that comes into sight at a new size class. A picture whose words did not change asks for none.
