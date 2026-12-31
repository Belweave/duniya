# starters

What a new game can begin as: `duniya new my-game --like NAME`, and `--bare` for the one called `bare`. `duniya new --list` reads this folder, so a starter is there as soon as its folder is.

**To add one**, make `starters/NAME/`. It is a whole small game, played where it lies:

```sh
cd starters/NAME && ../../bin/duniya load && ../../bin/duniya look
```

| File | What it is |
|---|---|
| `game/src/*.blood`, `game/package.blood` | the game. Its source is copied as it is: nothing is filled in |
| `duniya.project` | marks the folder; `name: NAME` is enough. A new game gets its own |
| `README.md` | one screen. The first line is `# NAME`, and becomes the new game's name. The first sentence under it is what `--list` says. Then the keys, and which file has what |
| `plays.tape` or `tapes/whole-game.tape` | somebody plays it to its end: `tape-save plays.tape`. `tape-run plays.tape --anew` plays it on the code as it is now |
| `picture.png` | what a player sees, 960 dots wide |
| anything else | models, faces, sounds: copied as they are |

What it does not bring, a new game gets all the same: a short `AGENTS.md` that speaks of no game in particular, `CLAUDE.md`, `app.json`, an icon, `.gitignore`, and the two files that name a place on
the machine, `duniya` and `.mcp.json`. A starter with a file of its own under one of the first five names keeps its own. `.duniya/` and `out/` are never copied.

**Two rules.** The files are the new game's own, so whatever is not named by another file can be deleted and the game still runs: nothing outside `game/` is needed to load it, and nothing in the engine knows a starter by name but `bare`.
And a starter is a beginning and not a kind of game: no part of it goes into the engine for its sake.

A starter with a `from-example` file takes its game, faces, icon and tapes from the same name under `examples/`. Keep its short README here. Ways and Marble use this so the gate plays the same game a newcomer gets.
