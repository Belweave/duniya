# Other keys, a gamepad, keys the player chooses

Asked as: keys, controls, key bindings, rebind keys, gamepad, controller, input, keyboard, change the controls, xbox controller, mouse buttons

See [show the controls and soften a key](controls.md) for a live legend and gradual input.

Every action has a name of your own, and lines say what does it. The game asks for the name, never for a key, so keyboard, mouse and pad come together. Here a new action, `whistle`, on `Q` or the right mouse button and on the pad, and `F2`-like: the player may choose another key while the game runs.

```blood
// feel.blood, into `does`:
kit.button("whistle"), kit.button("choose")

// feel.blood, into the way `keys`:
            kit.by("whistle", "T RightClick"), kit.by("choose", "K")

// feel.blood, into the way `pad`:
            kit.by("whistle", "pad.north"), kit.by("choose", "pad.up")

// game.blood, into `State`:
    whistles: u32 = 0,
    /// Keys that the player chose, and whether the next key that goes down is a choice.
    mine: Vec<kit.Rebound> = [],
    asks: bool = false,

// game.blood, at the end of `happens`:
    let hand = kit.hand(HANDS, 0)
    if hand.pressed("whistle") { g.whistles += 1; g.say.plays(.Chime, kit.player(), 1.0) }
    // Said in every tick: what they chose is in force.
    g.say.hands = g.mine.clone()
    if g.asks {
        if hand.heard() is .Some(key) {
            g.asks = false
            // Refused, with the reason in words, when another action has it.
            match HANDS.rebinds(mut g.mine, "keys", "whistle", key) { .Some(why) => g.say.tells(why, 4.0), .None => g.say.tells("Whistle is on $key now.", 3.0) }
        } else { g.say.hears_input(0); g.say.tells("Press the key to whistle with.", 1.0) }
    } else if hand.pressed("choose") { g.asks = true }
```

```sh
./duniya swap
./duniya step 2 --press whistle
./duniya game-state whistles --equals 1
```

| For | Write |
|---|---|
| a stick, or four keys | `kit.stick("walk")`, `kit.by("walk", "W A S D")` or `"pad.lstick"`; read it with `hand.stick("walk").x` |
| one way and back, a pedal | `kit.axis("steer")`, `"A D"` or `"pad.lstick.x"`, `"pad.rt"`; `hand.axis("steer")` |
| held down, not pressed | `hand.down("run")` |
| what is written on the key, on the screen | `kit.cap("whistle", LETTERS)`: the key's or the pad's, whichever was used last |

**Every key there is by name:** `./duniya words INPUTS`. The pad's are by their place, `pad.south` is A or the cross. Escape and the pad's Menu are the pause's.
**What can go wrong:** two actions on one key, a key that does nothing and an action that nobody does are refused by `swap`, with their names. A letter with an accent and a layout that is not Latin: keys go by their place on the board of a US keyboard. What was chosen is forgotten when the program
ends ([saving.md](saving.md)). Areas under a finger: [on-a-phone.md](on-a-phone.md).
