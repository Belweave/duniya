# On a phone: a thumb to walk, a thumb to look

Asked as: phone, touch, touch controls, mobile, tablet, virtual joystick, on screen buttons, iphone, android, touchscreen, tilt

![the yard on an upright phone, with a ring under the left thumb](pictures/on-a-phone.webp)

Parts of the picture get a name, and are inputs like a key. The left half walks from wherever the thumb comes down, the right half looks about, a short touch there uses what is near.

```blood
// feel.blood, into `ways`:
        kit.way("thumbs", [kit.by("walk", "touch.left"), kit.by("look", "touch.right"), kit.by("use", "touch.right.tap"), kit.by("jump", "touch.jump")])

// words.blood, into `screen`:
    if f.fingers {
        out.areas.push(kit.area("left").part(0.0, 0.2, 0.45, 0.8).reach(14.0))
        out.areas.push(kit.area("right").part(0.45, 0.2, 0.55, 0.8))
        // `f.mm` is a millimetre of the glass: a thumb wants nine of them, on every phone.
        out.marks.push(kit.on_screen("jump", 1.0, 0.9, kit.words("jump", LETTERS).lies(.Middle).least(14.0 * f.mm, 14.0 * f.mm).on(kit.Plate { tone: DARK.thin(0.5), round: 1000.0, pad: 0.0, pad_high: 0.0 })))
        out.areas.push(kit.area("jump").on_mark("jump").spare(2.0))
        out.areas.push(kit.area("stop").part(0.4, 0.0, 0.2, 0.15).pauses())
        if f.touched("left") is .Some(t) { out.marks.push(kit.at_spot("from", t.from_x, t.from_y, kit.ring(1.0, 28.0 * f.mm, 2.0, PALE.thin(0.4), kit.CLEAR))) }
    }
```

```sh
./duniya swap
./duniya step 60 --touch "left>0.2,0.4" --screen 1170x2532
./duniya look --fingers --screen 1170x2532   # says "areas"
```

`look --fingers` draws the areas and the fingers, and says what is too small for a thumb, lies under the notch or in another's way.

**How it gets onto a phone today:** as a page in its browser, [page-for-friends.md](page-for-friends.md): Chrome on newer Android phones, Safari from 26 on. An app for an iPhone was built and tried on Apple's simulator alone, silent; none for Android. **Nobody of us has held any of it on a real phone**: how fast it is and how it feels is for you to find out.

**To change:** every finger by itself, for things that are dragged, pinched, drawn: `kit.Fingers`. The phone tilted as a wheel, `"tilt.roll"`. A menu that a finger chooses from. All of it is in `TOUCH.md` of the new game, with code.
**What can go wrong:** upright and lying down are two pictures: look at both. A phone's chip is far smaller than a computer's: begin with `fine: lighter(2)` in `LIGHT`, and `rain: 0.0`.
