# After three seconds, every ten seconds

Asked as: timer, wait, delay, after three seconds, every ten seconds, countdown, cooldown, something happens later, how many seconds

There is no timer to set and no callback. `happens` runs sixty times a second, always, so time is a number of your state that you count; then `rewind`, a tape and a swap know of it too.

```blood
// game.blood, into `State`:
    /// Ticks until the gate groans, and since this began.
    fuse: u32 = 180,
    since: u32 = 0,
    groans: u32 = 0,
    drips: u32 = 0,

// game.blood, at the end of `happens`:
    // ONCE, after three seconds: 60 ticks are one.
    if g.fuse > 0 {
        g.fuse -= 1
        if g.fuse == 0 { g.groans += 1; g.say.plays(.Creak, kit.at(0.0, 1.5, 6.2), 0.8); g.say.tells("What was that?", 3.0) }
    }
    // EVERY ten seconds.
    g.since += 1
    if g.since % 600 == 0 { g.drips += 1; g.say.plays(.Drip, kit.at(2.9, 0.1, 5.6), 0.7) }

// words.blood, into `screen`:
    // A countdown on the screen, as 0:03.
    if g.fuse > 0 { out.marks.push(kit.on_screen("fuse", 0.5, 0.0, kit.words(kit.clock_text((g.fuse + 59).to_f32() / 60.0), LETTERS))) }
```

```sh
./duniya swap
./duniya step 180
./duniya game-state groans   # says 1
./duniya step 1020
./duniya game-state drips   # says 2
```

**A wait after something** (a gun that must cool, a step that cannot be repeated) is the same number set again: `if hand.pressed("fire") && g.cool == 0 { g.cool = 20 }`, and `if g.cool > 0 { g.cool -= 1 }` in every tick.
**Something that goes over in so many seconds** is `kit.fade(mut g.part, on, 0.5, 2.0)`: a number that goes to 1 in half a second while `on`, and back to 0 in two. `kit.eased(g.part)` is slow at both ends.
**A row of things, one after the other** (somebody comes in, says a line, goes) is a scene: `kit.Scene`, in the new game's `MORE.md`.

**What can go wrong:** do not ask the machine for the time: the game cannot, on purpose, for a tape would then not play again. `kit.seconds()` is how long the world has gone on. When the game is stopped by Escape no tick runs, so
nothing here goes on either.
