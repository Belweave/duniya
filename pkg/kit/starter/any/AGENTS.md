# {{NAME}}: how to work on it

A game made with Duniya, an engine that is driven by commands. `README.md` says what the game is. Every file here is this game's own: change it, rename it, delete it.
The engine lies in `{{ENGINE}}` and is not part of this folder. Do not copy it, and do not build it.

## The round

```sh
./duniya load                      # builds the game and begins it: a few seconds the first time
./duniya step 60 --press NAME      # one second goes by, and a button of the game's is pressed: the names are in its HANDS
./duniya look                      # a picture of what the player sees. OPEN it
./duniya swap                      # after a change of a file: the new code runs from the next tick, and the world stays
```

- Nothing moves until you `step`. `rewind --to 0` goes back, and the same steps then make the same ticks.
- A refusal changes nothing and says what to mend: the compiler's words, with file and line.
- `./duniya game-state` says every field of the game's `State` as it is now.
- `look` counts dots. It cannot say whether a picture is good: open it.
- `./duniya play` opens a window with sound on somebody's screen: only when they ask for it. It takes your edits while it is open.

## The files

`game/src/` holds the game: every `.blood` file in it is read, whatever it is called. `game/package.blood` names the engine's packages it uses.
Whatever else lies here, only `game/` is needed to run it.

Looking along +z, +x is at the LEFT. y is up. Lengths are metres, written `2.0` and not `2`.

## Look it up, do not guess

- `./duniya words` lists every shape, stuff, lamp and effect that a game can ask for; `./duniya words Lamp` says every field of one.
- `./duniya guide`, and `./duniya NAME --help` for one command.
- Blood is a new language: `blood guide` is two pages. The files here show most of what a small game needs.
- Pages with code to put in, each to be read when it is wanted, in `{{ENGINE}}`:

| You want | Page |
|---|---|
| another camera, other keys, a mouse pointer, two players, a body that walks | `pkg/kit/starter/FEEL.md` |
| words, bars, a menu | `pkg/kit/starter/WORDS.md` |
| things that come and go, light, fire, water, signs | `skills/duniya/references/recipes.md` |
| a look of its own: lens, sky, print, cartoon | `skills/duniya/references/looks.md` |
| from one place to another, once more from the start | `skills/duniya/references/places.md` |
| something to drive, sail or fly | `skills/duniya/references/drives.md` |
| a road, a river | `skills/duniya/references/ways.md` |
| sounds and music | `pkg/kit/starter/SOUND.md` |
| fingers and phones | `pkg/kit/starter/TOUCH.md` |
| other people, water that rises, scenes | `pkg/kit/starter/MORE.md` |
