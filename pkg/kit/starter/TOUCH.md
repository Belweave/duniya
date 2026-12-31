# Under fingers

A phone, a tablet and a page opened on one have no keys. **The engine has no stick, no button and no layout for them**: where a finger does something, what it does and what is seen of it are lines of this game's
files, and a new game has none. Decide it as you decide the camera: one thumb, two, all ten, or the phone itself as a wheel.

There are two things. A game takes one, both or neither.

| | What it is | For |
|---|---|---|
| **Areas** | parts of the picture with a name. They are inputs like a key: `"touch.NAME"` in `HANDS` | a pedal, a stick, a road one slides on, a look, a horn, the menu |
| **Fingers** | every finger that is in no area, one by one, as a plain list in your state | things that are taken, drawn, thrown, turned, pinched |

All of it lies on the tape and comes to the same hash on every machine. A game that names no area and asks for no finger writes nothing there.

## This game, by two thumbs

An example and **nobody's layout to keep**: the left thumb walks from wherever it comes down, the right one looks about, a short touch of it uses what is there. First what the hands do, one more way in `HANDS` (`feel.blood`):

```blood hands
        kit.way("thumbs", [kit.by("walk", "touch.left"), kit.by("look", "touch.right"), kit.by("use", "touch.right.tap"), kit.by("jump", "touch.jump")])
```

Then where, in `screen` (`words.blood`), just before its last line. `f.fingers` is true with fingers in the hand, `f.mm` is a millimetre of the glass:

```blood screen
    if f.fingers {
        out.areas.push(kit.area("left").part(0.0, 0.2, 0.45, 0.8).reach(14.0))
        out.areas.push(kit.area("right").part(0.45, 0.2, 0.55, 0.8).called("tap").gives(0))
        out.marks.push(kit.on_screen("jump", 1.0, 0.9, kit.words("jump", LETTERS).lies(.Middle).least(14.0 * f.mm, 14.0 * f.mm).on(kit.Plate { tone: DARK.thin(0.5), round: 1000.0, pad: 0.0, pad_high: 0.0 })))
        out.areas.push(kit.area("jump").on_mark("jump").spare(2.0))
        out.areas.push(kit.area("stop").part(0.4, 0.0, 0.2, 0.15).pauses())
        // A ring where the thumb came down, and a disc under it.
        if f.touched("left") is .Some(t) {
            out.marks.push(kit.at_spot("from", t.from_x, t.from_y, kit.ring(1.0, 28.0 * f.mm, 2.0, PALE.thin(0.4), kit.CLEAR)))
            out.marks.push(kit.at_spot("knob", t.x, t.y, kit.disc(10.0 * f.mm, PALE.thin(0.4))))
        }
    }
```

And the menu, which a finger chooses from by the areas that say `picks`. This takes the place of the whole function `pause`:

```blood pause
fn pause(at: u32, _f: kit.Frame) -> kit.Screen {
    let out = kit.Screen { menu: [.GoesOn, .Leaves], marks: [kit.over_all("veil", kit.space(0.0, 0.0).on(kit.Plate { tone: DARK.thin(0.62) }))] }
    for i in 0..2u32 {
        let (name, says) = if i == 0 { ("on", "Go on") } else { ("leave", "Leave") }
        out.marks.push(kit.on_screen(name, 0.5, 0.35 + 0.3 * i.to_f32(), kit.words(says, kit.Ink { size: 30.0, tone: if i == at { AMBER } else { PALE }, ..LETTERS }).lies(.Middle).least(420.0, 110.0)))
        out.areas.push(kit.area("pick-$name").on_mark(name).picks(i))
    }
    out
}
```

Of `stop`, at the top in the middle, nothing is seen until you put a mark there. `area("right")` also `gives(0)`: its fingers are told to the first player one by one as well. So the same touch can ask what it is on. In `State`, and in `happens` after `g.say.begin()`:

```blood state
    touch: kit.Fingers = kit.Fingers {},
```

```blood fingers
    g.touch.takes(kit.hand(HANDS, 0))
    if g.touch.tapped() is .Some(x) { let name = x.on(LEVEL); if !name.is_empty() { g.say.tells("That is the $name.", 2.0) } }
```

## What an area says

| In `HANDS` | for | |
|---|---|---|
| `touch.NAME` | a button | a finger is there |
| | a stick | how far it slid from where it came down, all the way after `.reach(14.0)` millimetres |
| | a look | the look goes with it, `finger` degrees a millimetre in `kit.View` |
| `touch.NAME.x`, `.y` | an axis | the same way as the stick, each alone |
| `touch.NAME.turn` | an axis | how far it went round the middle, all the way after `.turns(90.0)` degrees |
| `touch.NAME.tap` | a button | a short touch in one place, told when it is lifted; `.taps(0.25, 3.0)` says how short and how still |
| `touch.NAME.push` | a look | the look goes on while the finger is held aside, as with a pad's stick |

Where it is: `.part(left, top, wide, high)` by shares of the picture without its notch, `.disc(x, y, millimetres)`, `.on_mark("jump")` where that mark is and as large, `.all()` from rim to rim. The last in the list is on top.

A finger is of the area it came down in until it is lifted, wherever it slides. `.lets_go()` lets it go at the edge; `.goes_on()` hands it on to the next area that says so too: piano keys, or a pedal beside a pedal.
`.from_middle()` counts from the area's middle and not from where the finger came down, `.follows()` takes that place along. **Several fingers in one area:** it is held while any is there, each that comes down presses it again, and
how far is said by the one that has been there longest. To have them one by one, let the area `.gives(SEAT)`.

## Fingers one by one

`g.touch.all` has each with its `number`, which no other finger of this game has had, `x` and `y` and where it `began`, `ticks`, how it went (`right`, `down`, `away`, `furthest`, in millimetres), how `hard` it presses (0 where the
glass does not say) and which area it is in (`x.is_in("right")`). `x.on(LEVEL)` is the thing under it, `x.at_height(0.0)` where it meets the ground.
`g.touch.tapped()`, `.flicked()`, `.pair()` (two that slide, pinch and turn), `.round(x, 0.5, 0.5)` (a crank) and `.rests(x, 0.5)` read them, each by numbers you can change.

**`x.lost` is no lifting.** A call, or the phone's own swipe, took the finger away: put back what it held. After `kit.again` those that the point remembers are lost too.

`g.say.lets_go()` in a tick lets go of everything that is down, fingers and keys, until it is lifted: for a menu that shuts under a thumb, or a new place. Without it a finger goes on for as long as its area is there.

A mouse whose pointer is free (`g.say.frees_pointer()`) is a finger while its button is down, so such a game is played at a desk too. Ten fingers a player; in a game for several at one screen each area gives its own to one of them.

## The phone itself

Say `g.say.wants_tilt()` in every tick in which the game wants to know how the phone is held. Then `"tilt.roll"` is an axis, its right side down; `"tilt.pitch"` its upper side; `"tilt"` both as a stick; `"gyro"` a look that turns as the
phone is turned; `"shake"` a button that a knock presses, `"shake.x"`, `.y`, `.z` how hard. `g.say.levels_tilt()` in one tick makes how it is held just then level. **The player is asked, and may say no**: `f.tilt` in `screen` is
`.Asks`, `.Refused` or `.There`, so have another way too. An iPhone's app wants a sentence for the player in `app.json`: `"motion": "The phone is the wheel."`

`g.say.rumbles = .Some(kit.Rumble { strong: 0.6, weak: 0.2, seconds: 0.0 })` is one knock in the hand, on a pad and on a phone; what lasts, and all else a hand can feel, is in `HAND.md`. Where nothing can shake nothing does: an iPhone's browser has no way to.

## How large, and where

A finger wants 9 millimetres and hides what it is on. `look` says in `advice` what is smaller, what lies under the notch or by the edge where the phone has its own swipe, and which areas run into each other. It is advice and
refuses nothing; `.meant()` on an area says that you know. Size things by `f.mm`, not by the picture: a tablet is no large phone. `f.high > f.wide` is a phone held upright, and it can be turned while one plays.

```sh
./duniya step 5
./duniya look --fingers --screen 2532x1170      # the areas are drawn, with their names; and 1170x2532
./duniya step 40 --touch "left>0.2,0.3" --screen 2532x1170
./duniya step 10 --tap jump --screen 2532x1170
./duniya step 20 --touch "right>0.8,0.5 left" --screen 2532x1170
```

`--touch` lays a finger on an area or a thing by its name, or on X,Y, and `A>B` slides it there; several at once, with blanks between. One that begins where the last step left it goes on, every other is lifted. `--lean 20,0` tilts the
phone, `--shake 2` knocks on it, both only while the game wants to know. `play --unseen FILE` has `finger=0.2,0.8>0.4,0.8`, `finger2=`, `tilt=` and `shake=` in its lines.

## On a page and on a phone

`./duniya page` makes one page for a desk and a phone. It does not zoom, scroll or select under a finger, and its sound begins when the first touch is lifted. On a laptop with a glass that can be touched, the first touch only brings
the areas: it is itself in none. Whether a phone's browser has what the picture needs, the page says itself in a sentence. **Tried** in a Chromium that takes itself for a phone, and as an app in Apple's simulator; nobody has held it on a phone.
