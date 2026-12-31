# More commands

**How is something done?** `duniya guide` and your own words: `duniya guide a boss with a health bar`. `duniya guide how` lists the pages.

`duniya describe` lists them all, `duniya describe NAME --full` says everything about one. Add `--json` for one JSON answer.

**Views.** In a game of your own `look` is what the player sees, lit. In the test room it frames what can move. Or say where to stand, in either:

```sh
duniya look --view from:4,4,6:at:0.5,1.5,-1
```

The report marks each thing `seen`, `partly-hidden`, `hidden`, `outside` or `too-small`, with its dots, its box and what stands before it. Two files are written: one with numbered marks, one plain. Show people the plain one.

**The walker.** `step` holds its stick for you:

```sh
duniya step 60 --walk forward
duniya step 30 --jump
```

In a game of your own also `--turn` and `--tilt` for the camera, `--to NAME` or `--to X,Z` to walk there, straight, and whatever the game's own hands do, by the names it gave them (`HANDS` in `feel.blood`):

```sh
./duniya step 60 --hold run --walk forward
./duniya step 10 --press use
./duniya step 30 --seat 1 --push "steer=-1,gas=1"
./duniya step 1 --point gate --click
./duniya step 8 --letters "Mia\n"
./duniya step 40 --touch "road>0.3,0.6 go" --screen 2532x1170
./duniya step 5 --tap menu --lean 20,0
```

`--press` goes down once, `--hold` for all of the ticks, `--push` puts an axis from -1 to 1 or a stick (`go=0,1`). `--point` takes a place on the picture (`0.5,0.4`) or a thing that is seen, and `--letters` a letter a tick, both only while the game asks for them.

`--touch` lays fingers on areas of the game's screen or things by their names, or on X,Y, all for these ticks; `A>B` slides there. One that begins where the last step left it goes on, every other is lifted. `--tap` lifts them again at once. `--lean RIGHT,AWAY` holds the phone so many degrees askew and `--shake 2` knocks on it, both only while the game wants to know. `look --fingers --screen 1170x2532` draws the areas and the fingers and says in `advice` what is too small for one.

The stick is the game's own: `forward` is up on it, and where that leads is said by the game's `feel.blood`. `--to` knows a camera that nothing turns.

**The edges.** `duniya roam` sends somebody everywhere in a game's level by real hands, for half a minute or so, and says where they fell out, got stuck, or got in and never out. Each comes with a tape: `duniya tape-run out/roam/fall-1.tape --session look-1`, then `look` there. `--places` says how far it goes, `--no-jumps` leaves jumps out.

**The camera of a scene.** `duniya shots` reads every shot and glide of the scenes that the game's `door.blood` names (`kit.scenes`): the second, the reason, and what mends it. `FAULT` is what the thing that holds the camera could not do, or a wall that it goes through, by its name; `LOOK` is possible and may look wrong, or somebody has left the picture. Step until the scene is over first; what has not run is held against the level as it stands. `duniya shots NAME` reads one, `--who guard` looks for somebody beside those the shot says itself.

**A scene for a film studio.** Step until the scene is over, `duniya take --plan` for how large it will be, then `duniya take`: EXRs in linear light, three stems, the camera and a list of what happened, in `out/takes/NAME`. `duniya cut NAME` makes a Bloodshot project of it, and made again after a new take keeps what somebody changed there. `duniya cut-back out/cut/NAME.json` gives the cut as a `kit.Scene` in the game's own words, and names what no game has. An old take is of the game as it was: `load --replace`, `step`, `take` again. Bloodshot need not be there for any of these. Never start `bloodshot` with a path as its first word: that opens a window. `FILM.md` of a new game has the round.

**What the kit has.** `duniya words` lists it, `duniya words lantern` says one with its fields. The words are read from the engine's own sources.

**A place larger than the chip.** `duniya cells land/coast.land` cuts a land (the engine's `pkg/land`) into cells with three finenesses, as `land/coast.pages`, and answers the line for the light:
`streams: .Some(kit.Streams { file: "land/coast.pages", megabytes: 48.0 })`. Then only what the picture needs is on the chip, the coarsest form of everything always. It is a matter of what is seen: the world, its
bodies and every hash stay as they are. `way:` in it is a road or a rail that the game knows one goes along. Cut it again whenever the land was made anew.

**A page.** `duniya page`, in a game's folder, makes `out/` + the game's name + ` page`: files for any web server, from any path. The answer has the size, the
browser it was tried in, a picture from that browser, and the line that shows it on this machine. With no browser here `--untried` makes it all the same, and says so.

**Tapes.** Save what happened, and play it on this machine or another. The hashes must agree. Play it in a session of its own, because a session that holds a changed world refuses:

```sh
duniya tape-save tapes/try-1.tape
duniya session-new replay
duniya tape-run tapes/try-1.tape --every 100 --session replay
```

After you have changed the game, `duniya tape-run tapes/try-1.tape --anew --replace` plays the same inputs on the game as it is now. `same_as_saved` says whether the same things happened. A changed picture leaves it true.

**All or nothing.** A file of command lines, one a line, without the word `duniya`. If one is refused, the world is put back:

```sh
printf 'move gym/crate-1 --to 0,3,-4.5\nstep 60\n' > drop-crate.txt
duniya run drop-crate.txt --rollback
```

**A test of a game** is such a file with questions in it: `game-state score --equals 80`, `game-state gate --least 0.99`. One that does not hold is refused, `run` stops there with its line, and the exit code is not 0.

**What a frame costs.** `duniya film out/f.mp4 --ticks 120` says it in `cost`, by the chip's own clock; `measure` is only the world's.

**Speed.** `duniya probe` is a quick guess, `duniya measure` a proper one. Say which machine a number came from, and what else it was doing.
