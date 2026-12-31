# host

A window that shows a `gfx` scene each frame, and input sampled into plain data, and a way to the Mac's loudspeaker (`Speakers`). No game meaning, no clock. Every public name is below with one example.

## Try it

```sh
pkg/host/tools/window.sh --seconds 3     # opens a window, shows gfx's test scene with the box turning, closes it
BLOOD_NO_VERDICT_CACHE=1 blood test pkg/host   # opens no window and needs no chip
python3 pkg/host/tools/plant.py          # plants each fault in turn and shows the named test catching it
```

`window.sh` prints one line and exits 0:
`window frames=188 skipped=0 size=960x600 events=0 stopped=asked shot=pkg/host/out/window.png shot_size=960x600 check=ok chip="Apple M3 (Metal)"`.
`frames` reached the window; `events` are key, button, pointer and scroll events seen; `shot` is frame 20 as the
window was given it, read back and put through `gfx.check`. Without `--focus` the window does not take the
keyboard, so it does not steal keys from whoever is typing. Nothing in `blood test` opens a window; only this script does.

## A window and a loop

```blood
// Inside a program's main, on its first thread. The whole of it, working, is program/src/demo.blood.
provide { std.Unsafe } { provide { host.System } {
    let window = match try { host.Window.open(title: "game", width: 960, height: 600)? } {
        .Ok(w) => move w
        .Err(e) => return failed(e.why)                    // host.Error
    }
    // The Gpu presents to the window, so its `provide` is left before the window is closed.
    let ran = try { provide { gfx.Below, gfx.Gpu.Bgpu(window.target()) } {
        host.run(mut window, .Some(.Escape)) { (mut frame: host.Frame) -> host.Next =>
            let tick = frame.input.summary(host.Bindings.usual())   // eight bytes a tape can keep
            host.Next.Show(my_scene(tick))
        }?
    } }
    window.close()
    if ran is .Ok(_) { 0 } else { 1 }                      // .Err is gfx.GpuError
} }
```

| Name | What it is | Example |
|---|---|---|
| `System` | What a window needs of the system. Only `main` provides it. | `provide { host.System } { .. }` |
| `Window.open(options)` | Opens a window and shows it. On macOS, from the program's first thread. | `host.Window.open(title: "t", takes_focus: false)?` |
| `WindowOptions` | `title`, `width` 960, `height` 600 (dots of the part to draw in), `takes_focus` true. | above |
| `Window.target()` | What `gfx.Gpu.Bgpu` takes to present to this window. | `gfx.Gpu.Bgpu(window.target())` |
| `Window.size()` | The size now, in dots: `gfx.Size`. Nothing while the window is put away. | `window.size().dots()` |
| `Window.next()` | The next `Event`, or `.None`. It does not wait. Quitting the program is `.CloseAsked`. `run` calls it for you. | `while window.next() is .Some(e) { .. }` |
| `Window.close()` | Closes it. Leave the `Gpu`'s `provide` first. | above |
| `Error` | `why: str`: there is no window. | `catch { host.Error { why } => .. }` |
| `run(window, quit_key, each)` | The loop: takes events, asks `each` for a scene, shows it. Ends when the window is closed or the program is quit, `quit_key` goes down, or `each` says `.Quit`. Gives `Ran`. | above |
| `run_frames(window, quit_key, each)` | `run` for `gfx`'s deferred path: `each` says a `NextFrame`, and the `Frames` in reach presents. If it fails, leave the `Frames` layer and go on in the same window with `run`. | `host.run_frames(mut window, .None) { (mut f: host.Frame) -> host.NextFrame => .. }` |
| `NextFrame` | `.Show(frame)`, `.ShowAndKeep(frame)`, `.Quit`, of `gfx.Frame`. | `host.NextFrame.Quit` |
| `Frame` | What `each` is given: `number` (from 0), `size`, `input`, `seen`. | `frame.number` |
| `Next` | What `each` says: `.Show(scene)`, `.ShowAndKeep(scene)`, `.Quit`. | `host.Next.Quit` |
| `Seen` | After `.ShowAndKeep`, the next frame's `seen` holds what the window was given: `size`, `rgba`. | `gfx.png(seen.rgba, seen.size)` |
| `Ran` | `frames`, `skipped`, `size`, `events`, `stopped`. | `ran.frames` |
| `Stopped` | `.Closed`, `.QuitKey`, `.Asked`; `word()` gives `closed`, `quit-key`, `asked`. | `ran.stopped.word()` |
| `Loop` | The loop's own state with no window in it: `Loop.new(size, quit_key)`, `take(event)`, `stopped()`, `turn(each)`, `ran(why)`. Tests drive it with made-up events and `gfx.Gpu.TestBox`. | `l.take(.CloseAsked)` |

**Pacing** (`src/pacer.blood`). `each` says in `frame.rate` how many pictures a second it wants (`core.Rate`), in any frame anew. `.Display`, which is there with nothing said: `gfx` waits for the display's next refresh, so there is one frame a
refresh. `.AtMost(n)`: the loop waits before it reads the hands, never after, so that a picture shows the newest; up to 60 the display is waited for as well. `.Free`: nobody waits. `gfx.Frames.shown_by()` says how the system really
shows them: on a Mac without display sync, elsewhere `Mailbox` or `Immediate`, and by the display where there is no other way. With `frame.calm` (a menu that stands still) or behind another window a game that is faster than its display makes
30 a second, and one that nobody can see 15 turns. A page and a phone follow their screen, a phone's up to 120 a second. The 60 Hz tick is not this package's: `each` decides how many ticks a frame takes.

**Quitting, and the menu** (macOS). `Window.open` gives the program a menu under its name: Hide (Command-H), full screen
(Control-Command-F) and Quit (Command-Q). Quit there, the Dock's Quit and a log-out all end the loop as closing the window does:
`run` returns `.Closed`, and what the program does after it is done. The system is never let to end the program by itself. So end
soon after `run`: a log-out waits for that. A key that goes down with Command held is the menu's and never in `Input`; one that comes up
is always told, so none stays held. The code is `src/app_menu.blood`.

**On a page.** Built for WebAssembly the same `Window`, `run` and `run_frames` work on a canvas, with keys, mouse, a held mouse and a pad, if
the page gives what `package.blood` names: [`pkg/page`](../page/README.md) does. There is one window then, and its size is the page's.
Sound is `Speakers.Page` there, below.

**On an iPhone** (run on Apple's simulator only). `host.on_phone(count, words, game)` gives the program's first thread to UIKit, which calls `game` when there is a screen; in there the same `Window`, `run` and `run_frames`
work. There is one window, as large as the screen; `Window.next` waits for the display once a frame, and for as long as the game is put away. `Frame.edges` says how many dots of each side the phone covers or keeps
for itself: nothing on a Mac and on a page. The code is `src/phone.blood`; [`pkg/phone`](../phone/README.md) makes the app.

**Put away.** `Frame.put_away` is true in one frame when a phone goes back to its other apps or a page goes out of sight, and nobody knows whether another frame comes. A phone lets nobody draw then:
answer `.Nothing`, which shows nothing and goes on. A window that is closed ends the loop instead. In a hands file `1 away` does it.

**Fingers** (`src/glass.blood`). `Input.fingers` has each with a number of its own, where it began, where it is in dots, its age, how hard it presses, and whether it was lifted or lost. They come from an iPhone's view, from a page and
from a hands file. `Frame.mm` is a millimetre in dots where the device says it, `Frame.by_fingers` that there is nothing else to play with, and `Frame.motion` how it is held, turned and pushed, in the axes of the picture, only while `Frame.wants_motion`.

## Gamepad

```blood
// In the loop: `frame.pad` is the pad as it was when the frame began.
let move = frame.pad.left.shaped(host.Feel { dead: 0.15, full: 0.95, bend: 0.3 })
let record = (host.rounded(move.x), host.rounded(move.y))        // whole numbers: THE rounding, once, before the tape
if frame.pad.is_down(.South) { frame.rumble = .Some(host.Rumble { strong: 0.6, seconds: 0.15 }) }
```

| Name | What it is | Example |
|---|---|---|
| `PadState` | A pad at one look, as plain data: `there`, `left` and `right` (`Stick`, up is positive), `left_trigger`, `right_trigger` (0 to 1), `buttons`, the `finger` on its touchpad and how far it `swept`, whose signs are on it (`make`). The default is no pad, all at rest: one pulled out leaves nothing held. | `frame.pad.left.y` |
| `PadButton`, `bit()`, `word()`, `PAD_BUTTONS` | Fifteen buttons by where they lie: `.Touch`, the click of a touchpad, and `.South .East .West .North .LeftShoulder .RightShoulder .LeftStick .RightStick .Up .Down .Left .Right .Menu .Options`. | `frame.pad.is_down(.South)` |
| `Stick.shaped(feel)` | After a round dead zone and a curve. Grows from nothing at the zone's edge, never longer than 1. | above |
| `Feel` | The caller's numbers: `dead`, `full`, `bend` (0 even, 1 the third power). | `host.Feel { bend: 0.5 }` |
| `rounded(x)`, `rounded_trigger(x)` | -127 to 127, and 0 to 255. | `host.rounded(1.0) == 127` |
| `Frame.pad`, `Frame.pad_change` | The pad, and `.Plugged`, `.Unplugged` or `.Same` since the frame before. | `if frame.pad_change is .Unplugged { .. }` |
| `Frame.rumble` | Set it to shake the pad once: `Rumble { strong, weak, seconds }`. | above |
| `Frame.felt`, `Feels`, `felt.Out` | Set it in every picture: how each hand feels until the next one, mixed by `felt.Mix`: a hum for each grip, knocks, triggers that push back, the lamp. **What is not said again stops**, and so it does when the window is not the one that is used, when a pad is pulled out and when the loop ends. | `frame.felt.push(host.Feels { to: .Pad, out: mix.tick(said, dt) })` |
| `Gamepads.feel(mut feeling, said)` | The same without the loop. | `demo --pads 6` |
| `PadScript` | Stand-in hands from text, for tests and runs with no hardware: pads (`pad2.south` for the second), keys (`key=W`), the pointer (`mouse=0.5,0.25 click`), letters (`type=Mia`), a pad pulled out (`gone`). `parse(text)`, `len()`, `at(look)`, `hold(looks, state)`; `play(look, mut frame)` puts all of a look into a frame. The words are at the top of `script.blood`. | `PadScript.parse("60 left=0,1 south")?.at(3)` |
| `Gamepads.open()`, `read()`, `shake(r)`, `why()` | The system's pads. `run` does this for you. macOS, Linux and a page have them; elsewhere `why()` says "no gamepad here: ..." and `read()` is no pad. | `pads.read()` |
| `Frame.pads`, `PadOne` | Every pad that is there, each with an `id` of its own while it is plugged in and the `kind` of its make, by which one that comes back is known. | `for p in frame.pads { .. p.state .. }` |
| `Gamepads.all(mut out)`, `shake_one(id, r)` | The same without the loop, and a rumble for one of them. | `pads.all(mut frame.pads)` |
| `Loop.take_pad(state)` | What `run` calls once a frame; a test calls it with a script. | `l.take_pad(script.at(n))` |

What each system can do for a hand, and what not:

| | Hums | Knocks | Triggers push back | Lamp, player's lamps | Touchpad, turning |
|---|---|---|---|---|---|
| macOS | one for each grip, where the pad has both; dull to sharp | each at its moment | DualSense | where the pad has them | DualSense, DualShock 4 |
| Linux (`linux_pads.blood`) | a heavy and a light motor; a side only leans to one of them | as a swell of 1/20 s | no | no | no |
| A page | the same two motors; a motor in each trigger only as a stand-in for a push | the same | no | no | where the browser tells of it |

On macOS a grip waits for its own successful start callback. A knock while waiting is dropped. A stop, reset or failed call retires its players, with a fresh start on later demand. Disconnect drops both grips. The loop keeps going even if the system never answers or raises while making a player.

**A picture that does not come** (a place that loads, a game that hangs): `fork { host.watches(window.watched(), done) }` beside the loop lets a pad on a Mac fall silent after half a second, and the next picture has the hum again. Elsewhere what a pad is told ends by itself after a fifth of a second.

Tried without a hand: the Mac's messages against a made-up Objective-C (`feels_tests.blood`), Linux against a pad made of the kernel's own parts (`blood build host.demo.main -o out/demo; sudo out/demo --made-pad`), which reads what the motors are told. **No real pad has been felt yet.**

`Frame.pad` is the pad that was used last; `Frame.pads` has them all. It is looked at once a frame: a press shorter than a frame is not seen.

**Input to presentation.** After `run` or `run_frames`, `ran.delay.words()` gives the count, mean and worst delay from the oldest dated key or pointer event to the next successful return from presentation. Minimized windows keep the oldest event pending. A missing or capped age gives no sample. This measures queueing and work up to submission. It cannot tell whether the game has acted, what a pad took to report, or when the screen lit up.

**Holding the pointer** (macOS). Set `frame.hold_pointer = true` and from the next frame the pointer is hidden and kept in
the window, and `frame.turned` is how far the mouse went since the frame before, without end. `frame.pointer_held` says
whether it is held: never while another window has the keyboard. It is let go when the loop ends.

## Sound

```blood
provide { std.tasks.PoolTasks, host.SoundSystem, host.RingMemory, host.Speakers.IfAny(host.AHEAD, .On) } { scope {
    let feeder = fork { host.keep_fed(mixer, done) }                   // `mixer` is a Mutex<sound.Mixer>, `done` an Atomic<bool>
    if host.Speakers.silent() is .Some(why) { say(why) }               // no loudspeaker: the game goes on
    // the game's loop, which changes the mixer with `mixer.with`
    done.store(true, .Release)
    std.tasks.Task.join_ok(move feeder)
} }
```

On a page the game's frame feeds the loudspeaker itself, once and before anything that waits, and `keep_fed` is not used: a page has no thread for it.

```blood
provide { host.OnPage, host.PageSound.Browser, host.Speakers.Page } {
    // in each frame, when its ticks are made:
    let _ = host.feed(mixer)
}
```

`Speakers.Page` keeps 60 ms ready, 25 more after each stretch that was missed (160 at most), and 10 less after each 20 seconds in which nothing was; `state().ahead` says how
much it is now, in frames. Before the first click or key, and while the system has taken the loudspeaker, the time passes in the mixer and nothing is handed over.
`PageSound` is a service of its own, so the rule is tested on a Mac with a page that is made up (`sound_page_tests.blood`).

| Name | What it is | Example |
|---|---|---|
| `Speakers` | Where sound goes: `wants()`, `play(samples)`, `state()`, `silent()`. | `Speakers.state().missed` |
| `Speakers.IfAny(ahead, loud)` | The machine's own, or nothing if it cannot be had. `Loud` is `.On`, `.Off` (no device is opened) or `.Zeros` (it is opened and gets zeros whatever is played). | above |
| `Speakers.System(ahead)` | The same for a program that is nothing without sound: fails with `NoSound`. | |
| `Speakers.Kept(kept, at_once)` | For tests: keeps every sample. | |
| `keep_fed(mixer, done)`, `feed(mixer)` | Mixes ahead of the device until told to stop; once. Have every sound made before the device is opened: a mixer that is held for long leaves a gap. | above |

## Input

```blood
let i = host.Input {}
i.take(.Key { key: .Char(87), down: true })      // W went down
i.take(.PointerMoved { x: 400.0, y: 300.0 })
assert i.is_held(.Char(87)) && i.was_pressed(.Char(87))
let tick = i.summary(host.Bindings.usual())      // move_y == 1; the changes are now settled
```

| Name | What it is | Example |
|---|---|---|
| `Key` | `.Escape .Enter .Space .Tab .Backspace .Left .Right .Up .Down .Shift .Control .Alt`, `.Char(u8)` (digit or capital letter), `.Other(u32)`. | `.Char(65)` is A |
| `Button` | `.Left .Right .Middle`; `bit()` is 1, 2, 4. | `host.Button.Left.bit()` |
| `Event` | `.CloseAsked`, `.Resized { width, height }`, `.Key { key, down }`, `.PointerMoved { x, y }`, `.Button { button, down }`, `.Scrolled(lines)`. | above |
| `Input` | What is held (`held`, `buttons`, `pointer_x/y`) and what changed since the last settle (`pressed`, `released`, `buttons_pressed`, `buttons_released`, `look_dx/dy`, `scrolled`), `close_asked`, `events`. | above |
| `Input.typed`, `key_ages`, `button_ages` | The letters written since the last settle, by their Unicode numbers, and the keys that edit from `TYPED_KEYS` on (8, 9 and 13 as they are); and how many seconds before it was told each press came, where the system says so. | `for c in frame.input.typed { .. }` |
| `Input.take(event)` | Folds one event in. The system's repeats of a held key are not changes. | above |
| `Input.settle()` | Forgets the changes, keeps what is held. | `frame.input.settle()` |
| `take_press` | Of one key: did it go down since the last settle? That press is then forgotten. For what a frame does by itself, as frames may come faster than ticks. | `if i.take_press(.Tab) { .. }` |
| `is_held`, `was_pressed`, `was_released`, `is_active` | Of one key. `is_active`: held now, or pressed since the last settle. | `i.is_active(.Space)` |
| `Bindings` | Which keys make which part of a summary: `left right forward back`, and up to `BOUND_KEYS` (13) `buttons`. Data: a game brings its own. | `host.Bindings.usual()` (W A S D, arrows) |
| `Input.summary(bindings)` | Cuts one tick's `Summary` and settles. Call it once a tick. | above |
| `Summary` | `move_x`, `move_y` (-1, 0, 1), `buttons` (bits 0–2 the mouse, bit `3 + k` the `k`th bound key), `look_dx`, `look_dy` (quarter dots, `LOOK_PER_DOT`). | `tick.buttons & 1 != 0` |
| `Summary.bytes()`, `Summary.from_bytes(b)` | The `SUMMARY_BYTES` (8) a tape keeps, and back. The same on every machine. | `host.Summary.from_bytes(tick.bytes())` |

Changes stay until they are settled, so a frame that takes no tick loses none; a key that went down and up between
two looks is in both `pressed` and `released`, and counts in the next summary once. Summaries of the pointer add up
to the whole way it went, to the quarter dot.

## Grants (`caps`) and why

| Grant | Why |
|---|---|
| `.Env` | bgpu and the window code read the environment (`WGPU_*`, the Linux display). |
| `.Stdio`, `.Fs` | `gfx` must be granted them. The library uses neither. `host.demo.main`, a package of its own (`program/`), prints one line, looks for the stop file, and writes the PNG of the frame it read back. |
| `ffi` symbols | The gamepad and the held pointer find Apple's frameworks with `dlopen` and `dlsym`, as the window does. The window code calls the system's window API. They are the vendored window package's list, and `duniya_host_quit`, which the system calls when the program is asked to quit. |

## Two things to know

1. **The window code is a copy.** `src/bgpu_window/` is `vendor/bgpu/pkg/bgpu-window` at bgpu-native-v0.1.3 with
   the namespace renamed to `host.bgpu_window`, keys with Command given to the menu, and one line changed, because Blood 0.0.24 refuses that line and so
   refuses to build anything that opens a window through the vendored package (see [`COPIED.md`](src/bgpu_window/COPIED.md)). When the
   vendored package builds, delete the folder, depend on `bgpu_window`, and drop the `ffi` symbols; only
   `src/window.blood` names it. `diff -r vendor/bgpu/pkg/bgpu-window pkg/host/src/bgpu_window` shows the whole change.
2. **No clock.** `window.sh` keeps the seconds: it makes a file the demo looks for once a frame. While a window is
   put away the loop has nothing to wait on and turns without rest; a wait from the platform would end that.

## Not here

Game meaning for keys, the 60 Hz tick, text, mixing ([`sound`](../sound/README.md) does it), more than one window or gamepad, gamepads off macOS.
**Letters, what is missing:** a key is taken by the letter it writes by itself. Dead keys (´ then e), the Mac's input methods for Chinese, Japanese and Korean, and its accent list want the window to be an `NSTextInputClient`, which it is not; a page has what the browser gives as one letter. Linux and Windows
tell neither letters nor the time of a press yet.
**Not tried by a person yet:** a real pad in the hand, its rumble, the held pointer, and the menu: Command-Q, the Dock's Quit, a log-out,
Hide and full screen. The reading of a pad is tested through Apple's own framework with a controller made in memory; a rumble's pattern is
made by the system in a test and played on nothing. The menu is tested through AppKit with no window: a Command-Q made in memory goes
the way of a real one from the event queue on, and a quit event goes through the system's own dispatcher. That `Window.next` asks for the
note, and that the bar shows, no test holds.
**Weak:** a key that is held while the program is hidden or another is chosen stays held until it is pressed again, for the system
never tells that it came up.
