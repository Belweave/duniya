# From Bones

Source: [bones-games-engine](https://github.com/spacemandev-git/bones-games-engine), commit `60f5df6d`, MIT. Its notice is
[LICENSE-BONES](LICENSE-BONES). The face keeps terms of its own: [LICENSE-OFL.txt](LICENSE-OFL.txt).

| Here | From | What was changed |
|---|---|---|
| `src/font.blood` | `engine/ui/font.blood` | Left out: coloured pictures, faces of points and bars, signs of gamepads, base64 |
| `src/cff.blood` | `engine/ui/font.blood`, its CFF part | A file of its own; its marks go straight into the outline of `font.blood`; what it cannot read is refused with a sentence |
| `src/face.blood` | `engine/ui/font_sans.blood` | Nothing but the constant's name: Bones Sans, which is Inter 4.001 cut down and renamed |
| `src/atlas.blood` | `engine/ui/glyphs.blood` | Several faces, each letter kept by its face; no fallback; three sizes, and thick rims are drawn from the largest. A full atlas is emptied by a shorter rule |
| `src/layout.blood` | `engine/ui/text.blood`; `plain` from `engine/lines/lines.blood` | Left out: markup, capitals, glow, letters typed out, carets. New: lines of even length, a broken word and missing letters are noted, the narrow space of French. `plain` also refuses control signs and knows no gamepad signs |
| `src/colour.blood` | `engine/ui/color.blood` | Left out: reading and writing hex, mixing. One colour over another is reckoned in light |
| `src/canvas.blood` | after `engine/ui/canvas.blood` | Written anew around its idea: typed items of 80 bytes for its 112, plates, letters, rings and pictures, words kept by a short list and not a table of 2048 |
| `src/shader.blood` | after `engine/ui/painter.blood` | The box, the letter and the four looks within a dot for small letters are its formulas. The place is taken from the dot and not blended between corners; colours are turned to light |
| `src/check.blood` | after `engine/ui/check.blood` | Its idea and most of its kinds of fault. It judges items, not widgets, and works out for itself what lies behind the words |
| tests | `engine/ui/ui_tests.blood` | The ideas of four: what the face covers, a damaged font, words that wrap, a bad screen |

`src/sheet.blood`, `src/story.blood`, `src/pause.blood`, `src/paint.blood`, plates with tails and torn rims, and the drawing in `src/chip_tests.blood` are ours. Of `lay`, `kit`, `widgets`
and `screens` nothing was copied: rows, columns and menus are `kit`'s and `stage`'s own, and belong to the game.
The rest of `lines` (Unicode's rules for ending lines, and directions) was not needed for letters that stand by themselves.
