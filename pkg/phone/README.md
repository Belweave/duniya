# phone

A game on an iPhone from the same Blood code ([D-184](../../docs/decisions.md)). **It has run on Apple's simulator and on no phone yet.** No file of a game is changed for it, and
its `app.json` says nothing of it.

```sh
python3 pkg/phone/tools/phone.py APP.json          # makes out/phone/simulator/NAME.app and holds it to the rules below; --device for a phone, --both, --mac for its twin here
python3 pkg/phone/tools/try.py                     # everything that can be held without a phone: the gate's step `phone`
python3 pkg/phone/tools/device.py --phones         # the phones that this Mac sees
python3 pkg/phone/tools/device.py APP.json --team TEAM --phone NAME    # signs it, puts it there, has it play a minute and writes what that took
pkg/gfx/tools/weigh.sh                             # what each part of a frame writes, reads and holds, counted for a phone's screen
python3 pkg/phone/tools/plant.py                   # planted faults
```

It wants a Mac with Apple silicon and Xcode, whose SDK and simulator it uses. Nothing else is installed.

## What is Blood and what is not

All of it is Blood. Apple's linker makes the program, and no file of C, Objective-C or Swift goes in.

| Where | What it is |
|---|---|
| [`pkg/host/src/phone.blood`](../host/src/phone.blood) | the window: UIKit by Objective-C messages, a view whose own layer is a `CAMetalLayer`, the display's beat, the edges the phone keeps, turning, being put away |
| `src/phone.blood`, `src/facts.blood` | the words a program was started with, where its files are; which phone it is, its heat, memory and chip |
| [`pkg/stage/app/phone`](../stage/app/phone/src/phone.blood) | the program: `pkg/stage/app` part for part, with its two entries |
| `same/` | the gym and its tape alone, with no game and no picture |

**How it begins.** Blood makes a library for a phone and reserves the name `main`, so the linker is told that `duniya_main` is the first function. With words that ask for no window all happens there. Else it gives
the thread to UIKit, which never gives it back, and UIKit calls `duniya_phone_game` when there is a screen. A game's loop does not return either: it runs inside that call and turns UIKit's run loop
once a frame, until the display asks for a picture. So `host.run_frames` is the same loop as on a Mac.

**A function of a library that traps gives 0 and says nothing.** So a run ends with the line `ended code=`, and `phone.blood` of `host` prints the trap and ends the program with 70.

## Words

A finger on the icon says none, and the game is played. They come in the environment, `DUNIYA_WORDS`, for a library has no command line. A file that is named without a folder lies in the app's `Documents`.

| Word | What it does |
|---|---|
| `replay=FILE` | plays a tape file with no window, holds it to its hash, and keeps every tick's in `replay.log` |
| `pictures=T,T` | with it: draws those ticks with no window, at `dots=2556x1179`, as `tick-T.png` |
| `window` | with it: plays the tape in the window, a tick for each picture; `ticks=N` of them at most; the `pictures` are then read back from the window. Keeps `pace.json` |
| `timed` | waits for each picture and takes the chip's time for it and for each of its parts. With `window` it keeps `chip.json`; with `pictures` it says a line for each |
| `own`, `reckoned=N` | the engine's own upscale also where there is MetalFX; how many dots are reckoned |

## The rules an app is held to

`files`: what Info.plist lists and nothing else. `paths`: it names no place of the Mac it was made on. `making`: no compiler, daemon or MCP server, by the words of `pkg/ship`. `credits`: as there.
`libraries`: linked to `libSystem` and, where something catches what Objective-C throws, to `libobjc`, and to nothing else; the frameworks are opened while it runs. `program`: arm64, and for the kind of machine that Info.plist says.

**How the phone is held.** iOS ends an app that reads it without a sentence for the player in Info.plist. `"motion": "The phone is the wheel."` in the `app.json` is that sentence. `phone.py` says so when a game calls `wants_tilt`
and gives none; the host then reads nothing, and the game is told `Refused`.

## What holds, 28 December 2026

Apple M4, macOS 27.2, Xcode 27.3 beta, the iOS 27.3 simulator as an iPhone 15 Pro, Blood 0.0.26.

- The gym's 10,000 ticks, and Marble and the Pump House from their first tick to the last, come to the hashes of the Mac and of Linux.
- Pictures at 2556x1179 against the twin's on this Mac: two of Marble's ticks dot by dot; the Pump House's the same but for rain and steam, which are darker (0.04 to 0.9 of 255 in the mean). Their lamplight is reckoned
  in the vertex stage, where the simulator's comparison sampler always answers "in shadow"; it says itself that it has none. Every phone in use has one, by Apple's table. The simulator draws with this Mac's own
  chip, so all this says the way there is right and **nothing of what a phone's chip draws**.
- Fingers ([D-192](../../docs/decisions.md)): a kart by two thumbs at once, a slide, a tap and the menu, its controls clear of the notch on either side, turned while it was played.
- In its window it plays at the display's pace; turned on its side it takes the new size and edges; put away it takes no processor time, and it goes on from there.

## Not here

- **A phone.** `device.py` was tried up to the moment when it wants one: signing, putting it there, fetching and the times have not run.
- On 30 December 2026 on an Apple M3 all hashes held and the window played its 900 pictures, but one picture that has to be the Mac's dot by dot was not: Marble's tick 600, 2 of 3,013,524 dots, one step of 255. The Mac drew it seven times the same. Why is not known; the check is as strict as before and is red for it there.
- Sound and a knock in the hand are not heard or felt by anybody; tilt is read and the simulator has none to give; a pad is read by the same code as on a Mac, untried. An icon, being kept when the phone ends a game that was put away.
- Keeping where one was: an app that is put away and then ended by the phone begins anew, with what the player set (`kit.settings`). It keeps nothing of how it was played unless its game says so (`kit.tape`).
- iOS before 18. An icon and what a shop asks for.
- A program of a game's own (an `app.json` with a `package.blood` beside it): only the engine's is made for a phone.
