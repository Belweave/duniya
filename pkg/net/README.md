# net: a session that guesses

One player's side of a match of 2 to 8, each with a world of their own ([chapter 12](../../docs/design/12-simulation-and-scripts.md), D-163). Only
inputs travel. The world is stepped at once with what is known; an input that has not come is guessed, and when the real one is another the world
goes back to that tick and plays again. So nobody waits for the line, and every world still ends the same.

**There is no socket here, no clock and no file.** Messages are bytes that somebody else carries. Time is ticks: whoever calls says when one has come.

```sh
blood test pkg/net                                                                     # the first ticks of each match
NET_FULL=1 blood test --release pkg/net -k "over a bad line" --show-output             # all 10,000, and prints what each match went through
python3 pkg/net/tools/plant.py                                                         # planted faults
```

## A tick

```blood
let s = net.Session.begin(net.Setup { game: match_number, me: 1, players: 4 }, mut w, game)?    // everybody with the same world and numbers

// in every tick
for data in arrived { let _ = try s.hear(data) }                 // a message that is refused was not kept; its name says why
match s.tick(mut w, game, my_input)? {
    .Stepped { .. } => {}                                        // the world is a tick on; w.frame is what to show
    .Waits { seat, .. } => {}                                    // nobody may be so far ahead: show that we wait for that player
}
for seat in 0..4u32 { if seat != 1 { out.clear(); s.say(seat, mut out); send(seat, out) } }    // always, also when it waited
let (from, to) = s.settled()
for t in from..to { for e in s.happened(t) { sound_and_score(t, e) } }                         // what can no longer be taken back
if s.parted() is .Some(p) { tell("another world than ours since tick ${p.tick}, at seat ${p.seat}") }
```

| Name | What |
|---|---|
| `Setup` | `game`, a number of the match; `me`; `players`; `delay`, 2 ticks unless said otherwise; `ahead`, 8; `events`, 64 a tick. The same for all but `me` |
| `Session.begin(setup, mut w, game)` | the players sit in seats 0 on. The world may be at any tick, the same one everywhere |
| `Session.hear(data)` | takes a message, or refuses it whole with a `Refused`. The world is not touched |
| `Session.tick(mut w, game, input)` | goes back if a guess was wrong, then steps once or waits. The input is played `delay` ticks later |
| `Session.settle(mut w, game)` | the first half of that: for the end of a match |
| `Session.say(seat, mut out)` | the message for one player: what they have not said they have. At most 1,200 bytes |
| `Session.final_tick()`, `settled()` | the last tick that is decided; the ticks that the last call decided, each told once and in order |
| `Session.happened(tick)`, `missed(tick)`, `keeps(tick)` | the events of a tick (`sim.Event`) |
| `Session.given(seat, tick)` | what a seat truly did for a tick: `tape.push_all` of all seats, for each tick that `settled` tells, writes the match as a tape |
| `Session.parted()`, `agreed()` | the first tick in which somebody's world is another; how far all are known to be one |
| `Session.count()` | how often it went back, how far, how often it waited |
| `begin_with`, `tick_with`, `settle_with` | the same with the game's half as one closure, told what is asked of it (`Ask`): for a half that is a value or lies behind a service |
| `Line`, `Weather` | a pretend network, from a seed: delay, jitter, loss, doubling, changed order, in ticks |

**What is shown is not what is decided.** `w.frame` is after the newest tick, and part of it is guessed: a step that was heard may turn out not to have been taken. A
sound that would be odd to take back, a score, a death: wait for `settled`. A game that counts in its own half needs none of this, for its
half goes back with the world.

**`delay` and `ahead`.** Each tick of delay is one less to guess, and is felt in the hand. `ahead` is what the longest gap in the line may cost before the picture stops; and
what a tick may cost at worst, for all of it is played again within one tick.

**Which tick differed.** Everybody sends the hash of each final tick. The first that is not the same is named, with whose it is. That is how a fault in determinism
is found in the field: whoever runs the session writes a tape of final ticks (`given`), and that tape, played on both kinds of machine, comes to the same tick and the same fault. Nothing
brings the worlds together again.

**Bytes from outside are hostile.** A message is read to its end and held against all that is known before any of it is kept. `Refused` names what was wrong: too short or too
long, not ours, another version, damaged, another match, another's seat, no player, broken, too far ahead, a gap, something I never sent, something else than was said before. The
sum at its end finds damage and no malice: that a message is truly from that player is for the transport to know. A player who lies about their own inputs plays
badly; one who tells two others different things makes their worlds part, and that is seen.

## What it was put through

Each player a world of `sim.testmany` with 24 crates and a game half, 10,000 ticks, `delay` 2, `ahead` 14, on an Apple M4 with Blood 0.0.25. Every world ended with the hash
of one that was given the true inputs from the start, and every player was told the same events of final ticks. Ticks one way: 3 and up to 2 more by chance, or 6 and up
to 4 more; some messages came twice; the chance of each message made their order change.

| Players | Line | Went back, of 10,000 ticks a player | Ticks each time | At most | Waited | A message |
|---|---|---|---|---|---|---|
| 2 | 100 ms, 5% lost | 1,726 times | 2.2 | 5 | never | 83 bytes |
| 2 | 200 ms, 20% lost | 1,316 | 6.2 | 12 | never | 130 |
| 4 | 100 ms, 5% lost | 4,519 | 2.3 | 6 | never | 83 |
| 4 | 200 ms, 20% lost | 3,590 | 6.3 | 13 | never | 130 |
| 8 | 100 ms, 5% lost | 7,618 | 2.4 | 6 | never | 83 |
| 8 | 200 ms, 20% lost | 6,509 | 6.7 | 13 | twice in all | 130 |

A player of 8 sends 7 messages a tick: 35 KB a second on the better line, 55 on the worse, before what the transport adds. Rubbish of every kind (cut, bent, made up, also with a right sum) is refused and leaves nothing behind.

**What going back costs**: eight players in the gym (`pkg/world`), no game half, one thread, a snapshot after every tick played, on a quiet Apple M4 (macOS 27.2.1, Blood 0.0.25, a
release build, `tools/quiet.sh run pkg/headless/tools/back.py`): a tick is 24 µs, and one that goes back 8 ticks and plays them again 231 µs, of the 16,667 it has. With two players 11 and 117.
A game half of your own comes on top, nine times.

## What it is right for, and what it is not

**2 to 8 players** whose worlds are cheap to step: every machine plays everybody, and each player sends to each other one.

**Not 128.** Going back would play 128 players again on every machine whenever one of them turned; the slowest line of 128 would hold up all; and every machine would know everything. That
wants a server that decides: it alone steps the world, takes each player's inputs, and sends each of them what is near them, and a player's own machine guesses only their own walker. It is not built.
Of this package it would share the message of inputs (changes only, several ticks in each, sent again until they are had), the refusals, `Line`, and going back for the player's own walker; from `sim`
the seats, the snapshot and the tape. The hashes would stay a tool for tests.

## What it does not do

- **Nothing carries the messages.** There is no transport, no handshake, no meeting of players, no encryption.
- **Nobody leaves.** When a player is gone for good all others wait, and are told for whom. To go on, everybody has to empty that seat in the same tick, and who
  says in which is not designed.
- Nobody joins a match that runs. A snapshot could be sent; it is not.
- Nobody is held back to keep all clocks together: who runs ahead goes back more often than the others, until `ahead` stops them.
- **A pointer and letters go over the line as all inputs do**, but a guess never has a press, a letter or a turn of the wheel in it twice (`sim.Input.rest`).
- Edits do not travel. A world is changed by inputs and by the game.
- Nobody has played with it. Whether 200 ms feels bearable is not known.
- With a hot image as the game half it was tried for two players and 120 ticks (`pkg/play/src/net_tests.blood`), and its cost was not measured: an image packs itself as text.
