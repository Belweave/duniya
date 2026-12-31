# What a game keeps, and where

What a player set for themselves comes first here, then how a game was played.

A game made here can be played again to the last bit from a **tape**: what the hands did in each tick. While you make a game that is how `rewind`, `film`, `listen` and a fault that is found again
work. A player has no use for it, and nobody wants a game that fills a disk with it. So a finished game keeps none of it unless you say so.

## What a player sets for themselves

How loud it is, which key does what, which language, whether the car gives gas by itself: a player sets that once and wants it again tomorrow. It lies in your state like all else. One line in
`door.blood` says which part of the state it is, and that part outlives the play: it is there in the first tick of the next one, and `kit.again`, another place and another image leave it as it is.
There is no menu of ours and no list of what can be set. What is in it, how it is chosen and what it does is your game's.

`game.blood`, at the end of the file:

```blood

/// What the player sets for themselves. Every field has a default: that is what somebody has who never set it.
@derive(std.Json)
pub struct Mine {
    loud: f32 = 0.8,
    tongue: str = "en",
}
```

`game.blood`, into `State`:

```blood
    mine: Mine = Mine {},
```

`door.blood`, into `table`:

```blood
    kit.settings<State, Mine>(mut t, { g => g.mine.clone() }, { mut g, m => g.mine = m.clone(); g.mine.loud = std.f32.clamp(m.loud, 0.0, 1.0) })
```

`game.blood`, at the end of `happens`:

```blood
    // An ear hears in steps: the square of a slider from 0 to 1 sounds even.
    g.say.volume(g.mine.loud * g.mine.loud)
```

Then change `g.mine` when the player chooses something, and nothing more: there is no call that saves it. The host checks twice a second and writes a change on two matching checks, after five seconds of continuous changes, or immediately when put away.
`kit.sound(..).among("music")` in the level puts a sound of yours into a group, and `g.say.volume_of("music", x)` turns that group alone; `volume_of("", x)` is all that is in none, the engine's steps and
lamps too. It turns your voices as well. A game with a mix (`SOUND.md`) can say it there instead: `kit.group("music").loud(x)`. Keys of the player's own are a `Vec<kit.Rebound>` in it, given to `g.say.hands` in every tick (`FEEL.md`).

Keep it small: 64 kB is the most, and what does not fit is not kept and `run.txt` says so. What happened in the play does not belong into it.

## What is kept with no save at all

The same line does for a game that needs no saves: the best time of each track, the level that was reached, how often somebody came. This one also says something when it is put away.

`game.blood`, at the end of the file:

```blood

/// What is kept of a player: their best seconds on each track, and how often they left.
@derive(std.Json)
pub struct Records {
    best: Vec<f32> = [],
    left: u32 = 0,
}
fn Records.beats(mut r: Records, track: u64, seconds: f32) -> bool {
    while r.best.len() <= track { r.best.push(0.0) }
    let is_better = r.best[track] == 0.0 || seconds < r.best[track]
    if is_better { r.best[track] = seconds }
    is_better
}
```

`game.blood`, into `State`:

```blood
    records: Records = Records {},
```

`door.blood`, into `table`:

```blood
    kit.settings<State, Records>(mut t, { g => g.records.clone() }, { mut g, m => g.records = m.clone(); g.records.best.truncate(20) })
```

`game.blood`, at the end of `happens`:

```blood
    if kit.leaves() { g.records.left += 1 }
```

A player can open the file and write in it. It is no proof of a time or a score, and what comes out of it is what somebody typed: the second closure is where your game bears no more than it can.

## When a game is put away

Ask `kit.leaves()` in every tick, starting with the first. Once asked, the host gives the game one tick with that answer true when the player leaves.
A game that never asks gets no extra tick. Changed settings are flushed either way. A system that kills a process without notice can lose changes since the last successful write.
The phone behavior below describes the code and still needs a device test.

| What happens | `kit.leaves()` | What is lost of the settings |
|---|---|---|
| An app: its window is closed, it is quit, its menu says leave | one tick | nothing |
| An app is killed, or the power fails | nothing | changes since the last write. The file is whole: the one before, or the new one |
| A phone: the player goes to another app, a call comes, something is drawn over it | one tick, at the first sign of it; then the phone gives it a moment and stops it | nothing |
| A phone ends the app while it is away, which is usual | nothing: it was told as it went | nothing |
| A page hidden by a tab change or minimizing the window | one tick | nothing |
| A page: the tab is closed, or it goes to another address | one tick if the browser gives the page time | changes since the last write |
| The browser breaks off | nothing | changes since the last write |
| The disk is full, or the browser keeps nothing | as above | what was set in this play. `run.txt` or the page's journal says so once, it is tried again every five seconds, and what was there stays |

While you make the game `play` does as an app does; the daemon's sessions never leave. In a script of hands `1 away` puts it away.

**When they are back** on a phone, a game that asks `kit.leaves()` and has a menu (`menu` of its screen) stands in it, and goes on when the player says so: you write nothing for that. A game with a pause of its own opens it where `kit.leaves()` is true. At a desk a game goes on by itself.

## Where the settings are

| | |
|---|---|
| An app | `settings.json` in `~/Library/Application Support/YOUR.IDENTIFIER/`, readable text by your fields' names |
| A phone | the same in the app's own folder: it goes when the app is deleted |
| A page | in the browser, for this address and your identifier. The player can throw it away with the browser's other data, and some browsers do so by themselves for a page that nobody visited for a week |
| A page in a private window | until that window is shut |
| `play`, while you make it | `.duniya/saves/settings.json` in the game's folder. Remove it to begin as somebody new. Sessions of the daemon begin without |

Nothing goes from one device to another. Of two windows with the same game the one that writes last has it.

**An older and a newer game.** What is written has your fields' names. A field that is new has its default; one that is gone is not looked at, and is not written again once the player changes something;
one that is of another kind now has its default, alone, and the journal says so. So an older game that a player goes back to forgets what only the newer one knew, from the first thing they set in it.
A file that cannot be read at all is said in the journal, and the game begins with its defaults.

What was brought is on the tape, in the first tick: a tape or a report comes to the same world on a machine with other settings. So a report has what the player set, too.

## What is on a player's disk

| | After an hour, a day, a year of play |
|---|---|
| An app | `run.txt` in `~/Library/Application Support/YOUR.IDENTIFIER/`: what the last run said, 8 kB at most, so that somebody whose game stopped can send you the reason; and `settings.json`, if your game has settings and the player changed one |
| A page | changed settings in browser storage, when allowed |
| A phone | the same two in the app's own folder |

The menu's pad strength and picture rate belong to the host (`hand.txt` on the desktop). They stay separate from game state and tapes.
No tape, no sum of the world after each tick, no plays of before. A tick is shorter by it too, the more so the larger the level is.
What goes back inside a play needs none of this and is always there: `kit.again`, points, places, a race once more.

## To have more of it

One line in `door.blood`, into `table`, says what is kept:

| | While it is made (`play`, the daemon) | In the finished app, page, phone |
|---|---|---|
| no line, or `kit.tape(mut t, .WhileMade)` | all of it | nothing |
| `kit.tape(mut t, .Last(5.0))` | all of it | the last five minutes (0.1 to 60), in memory only |
| `kit.tape(mut t, .All)` | all of it | all of it. An app and a phone write `session.tape` twice a minute, with the nine plays before it as `session-1.tape` to `session-9.tape`; a page has it in memory |
| `kit.tape(mut t, .Never)` | nothing | nothing |

The world is the same whichever it is, to the last bit. The line is read when a level is loaded: after a change of it, `load --replace`.
With `.Never` nothing can go back while you make the game: `rewind`, `film`, `listen` and `tape-save` refuse, and say that it is by this line. Points, places and `swap` work.

## A report from a player

With `.Last` or `.All` the game can hand out what it has, as the file `report.tape`. Say it in one tick, when the player chose it: by a button, or by an entry of your menu.

**A report has everything the player pressed and TYPED, letter by letter: their name, a message to somebody, whatever they wrote in your game.** They must know that before the file is made, so
tell them first, in your own words and your own language. Here the first press says it, and only a second one makes the file:

```
const REPORTS: str = "A report has everything you pressed and typed in the last minutes, names and messages too. Press again to save it."

    if kit.hand(HANDS, 0).pressed("report") { if g.say.line == REPORTS && g.say.left > 0 { g.say.hands_out_tape() } else { g.say.tells(REPORTS, 10.0) } }
```

An app and a phone put it beside `run.txt`, one file, the newest over the one before. A page gives it to whoever plays, as a download. Nothing is sent anywhere: tell your player where the file is
and whom to send it to. Beside what they pressed and typed it has the game's own state, and nothing else of them or of their machine.
A game that keeps its last minutes and stops by a fault makes the file by itself, with nobody asked: an app writes it, and a page shows `Save what happened` beside what it says, and that it has
everything that was pressed and typed. If people type in your game, say so where you say what your game keeps.

Put the file into the game's folder, and with the same sources as the game was finished from:

```sh
./duniya session-new report
./duniya tape-run report.tape --session report
./duniya look --session report
```

A tape of the last minutes begins with the world as it was then. `rewind` goes back as far as that and no further.
