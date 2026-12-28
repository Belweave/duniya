# looks

A test place, and nothing of the engine depends on it: one small court on which each part of the look is tried, with it and without it, at its worst angle too, and timed;
and a small game that says every word of the look from its own files alone.

```sh
pkg/looks/tools/looks.sh draw [FOLDER [NAME]]             # the pictures, 1920x1200 from 1280x800, off screen. NAME: how the wanted stages' names begin
tools/quiet.sh run pkg/looks/tools/looks.sh cost [NAME]   # THE TABLE: what each part adds, with the frame without it beside it, and quality step by step
python3 -B pkg/looks/tools/yard.py [--keep DIR] [--app] [--page [--times]]   # the small game: made, loaded, looked at, its tape played again; as an app and as a page in a browser too
```

No window, no sound. All of it wants a Mac.

| File | What is in it |
|---|---|
| `src/court.blood` | The court: its shapes, its surfaces, two skies by rule, its three lamps |
| `src/looks.blood` | The stages and what each sets; the drawing and the timing |
| `src/shaders.blood` | Shaders as a game would write its own: flat colour and ink, coarse dots, bands of light |
| `tools/yard/` | The game: `own.blood` has its skies and surfaces by function, `light.blood` its lens, sky, particles and shaders |

A stage is a name and what a frame sets for it (`Court.stage`): add a line to `STAGES` and an arm there. The numbers of the last quiet run are in
[chapter 13](../../docs/design/13-rendering.md).

## Grants (`caps`) and why

`.Fs` writes the pictures and keeps the painted surfaces in `out/kept`, `.Stdio` prints the lines, `.Env` reads the words of the command line and is what bgpu is granted. `allow_ffi` is for `gfx` and
`scenery`, which draw through it.
