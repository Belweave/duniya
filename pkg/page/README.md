# page

A game in a browser from the same Blood code ([D-164](../../docs/decisions.md)): a folder that any plain web server can serve. Its first user is the
grey room: `pkg/walk/tools/page.sh` makes `out/page` and proves it, and `page.sh --look` serves it on this machine alone.

```sh
python3 pkg/page/tools/page.py APP.json            # makes out/page, holds it to the rules below, says its size by part
python3 pkg/page/tools/page.py --check out/page    # holds a folder to the rules again
python3 pkg/page/tools/plant.py                    # planted faults for the rules: a second, no build, no browser
pkg/walk/tools/page.sh --plants                    # everything, in a real browser with no window
```

A game of your own needs none of this by hand: `duniya page` in its folder makes the page and tries it. Its `app.json` names no page package, so it gets the
engine's (`pkg/stage/app/page`). `tools/trying.py` is the trying: a real browser with no window, a server that has the folder under a path of its own,
`--tape` to hold it to a hash, `--times` for its frames.

On Linux the merge gate links Hop with the installed `wasm-ld` (`tools/check.sh --only page`).
Without that linker it says why the check did not run. The full gate instead builds the games of
`places.py`, `tape.py` and `settings.py` and plays them in headless Chromium where installed.

## What is Blood and what is not

The window, the loop, input, the simulation and both renderers are the ones a Mac runs. A game asks `host` for a window and never learns
that it got a canvas. A program cannot reach a browser without JavaScript, so there are two files of it and no more:

| File | What it is |
|---|---|
| `bgpu.js` | bgpu's own half of WebGPU, taken from `vendor/bgpu` as it is |
| [`web/page.js`](web/page.js) | ours: the canvas and its size, keys, mouse and pad, the loudspeaker and the player on the browser's sound thread, the files, the time, and a sentence when something is missing |

No package, no framework, nothing of another server. [`web/index.html`](web/index.html) is the page around the canvas; `page.py` fills it.

| In Blood | What it is |
|---|---|
| `page.Clock`, `page.Stdio` | layers for `std.sys.Clock` and `std.sys.Stdio`: the page's clock, and its console |
| `page.unpack(folder)` | puts the files that were fetched where the program reads files (provide `std.sys.MemFs`). `words` is one of them: what a terminal would give the program |
| `page.hand_over(folder)` | gives the files that the program made back to the page |
| `page.chip_errors()` | how many errors the graphics chip has told the page of. In a browser they reach Blood in no other way |

`host` asks the page for four things more, in its own files: how far a held mouse went, the pad, to shake it, and to play samples.

## What a game brings

The `app.json` it ships with (`pkg/ship`), and in it `page`: a folder with a package of its own and the `entry`, and what stands before the game (below). The entry is an exported function with the wiring of `main`, for Blood lets only such a function provide layers;
`pkg/walk/app/page` is one, of 66 lines. The game half is linked in by the same door as in an app (`ship.Linked`), and has the same id.

**A scene with no game in it** says `"half": null`, brings a program of its own and a page package, and is asked for no id: `examples/ramen` is one.
`tools/demos.py` makes the pages of [duniya.belweave.com/demos](https://duniya.belweave.com/demos/), and tries each.

## What stands before the game

**Words** before the first click are the game's own marks, as all its words are: `kit.Frame.waits` is true on a page until somebody clicks, presses a key or a button of a pad. The page puts nothing over a game.

**Before the first picture** nothing can be drawn by the game. There the page has one plain line, how much has come, and what the game brings: `"front": "page/front.html"` in `page` is a piece of HTML of its
own with its `<style>`. It lies over the whole page from the first moment and is gone when the game begins.

A front has these to go by: `body[data-now=...]` is `loading`, `ready` when the first picture is there, `playing` and `over`; `--loaded` goes from 0 to 1. `#says` is the page's own
line (how much has come, or why it cannot be played) and `#notices` the link in the corner: both can be given another look or place. Clicks go through it to the game, except
where it says `pointer-events: auto`: a button there begins the game as a click on it does. It is no program and fetches nothing, so pictures and letters are inside it as
`data:`, and `page.py` refuses what is not.

The mouse is taken at a click only while the mouse turns the look (`mouse` or `mouse_up` in the game's `kit.View` is not 0), and not asked for otherwise.

## Sound

**The way of a sample.** The game's frame mixes in Blood (`host.feed`, `Speakers.Page` in [`pkg/host`](../host/README.md#sound)) and hands the samples over in one piece; a player in `page.js`, which the
browser runs once more on its sound thread, plays them in order. It knows of no voice. When it has none it goes on with the wave as it came, turned about its last sample, and
glides to nothing over 128 frames, and in again when there are more: nothing steps. What it had to do without is counted, and the console says so: `sound missed=11392 ahead=4080`.

| When | What happens |
|---|---|
| Before the first click or key | a browser lets nothing be heard. The time passes in the mixer, so a loop is where it would have been and not all begins at once |
| A frame is late | up to about 60 ms nobody hears it. Later there is a gap that glides, and more is kept ready afterwards |
| The page is hidden | it glides out, the loudspeaker rests, and it goes on from there |
| No loudspeaker, or it dies | the game plays on and the console says why. The next click after ten seconds tries again |
| The game has only noises that it plays (`g.say.plays`) | nothing is made or mixed until the first of them |
| No word in the game's sources asks for a sound | the mixer is not in its page, and no loudspeaker is opened |

**What it costs a visitor.** The sound makes a new game's program 7.20 MB from 7.09, and 46 KB more to fetch, gzipped (Blood 0.0.25). A game that can ask for none has 7.13, 18 KB more. Its own sounds come on top.

**The files.** `page.py` asks the level which sounds it names, packs them ([QOA](../sound/README.md), a fifth of a 16-bit WAV) and lays them one behind the other in one file, which is fetched when the first picture is
there. Each is given to the game as soon as it is there, and read a piece a picture. What the level wants `first` (`kit.sound(..).first()`) lies in a file of its own, fetched before it. So no sound lies on the server by itself, which the terms of some makers of sounds ask for. Packing changes a sound a little: 61 dB under a bell, but only 17 under rain, for noise packs worst; `"whole": ["sounds/rain.wav"]` in `page`
sends that one as it is. A page whose sound is missing or cut short is refused.

```sh
python3 pkg/page/tools/sound_check.py all              # order, a tape against `duniya listen`, played, broken, silent; it makes three pages first
python3 pkg/page/tools/sound_check.py live --tone DIR  # one part, on a page that is made
```
Every check gives the browser a loudspeaker that is none (`sinkId: none`), so nothing is ever heard of it.

## Size and speed

The grey room, Blood 0.0.25: 6.2 MB, of which 5.0 are the program and 1.1 the clips; 3.0 gzipped. The program is built with `--opt s`, which an app is not
(D-155), because a page is fetched by everybody who opens it. What the compiler's settings weigh and cost, on a MacBook Air M3 in Brave 158 with other work beside
it, best of four:

| `--opt` | Program | Gzipped | A tick of the grey room, figure and camera with it |
|---|---|---|---|
| none given | 6.9 MB | 2.4 MB | 93 us |
| `s` | 5.0 MB | 1.9 MB | 99 us |
| `z` | 4.2 MB | 1.7 MB | 143 us |

At 1920×1200 the page showed 60 frames a second, its own work 0.6 ms of each at the median. With no rate to hold to, a frame followed the last after 5.5 ms at the
median and 17.6 for the 99th of 100. That is a browser with no window: what a display adds is not in it. The first picture was asked for 0.5 s after the address was opened, 1.2 s over a line of
25 Mbit/s, and 0.1 s at a second visit, which fetches one kilobyte.

**The start.** The program is compiled while it comes, a browser keeps it for the next visit, the pipelines are made side by side, and the engine's own sounds are made after the first picture. When the first
picture was asked for, before that and now, in ms (Apple M4, Chrome 159 with no window, a server on the same machine, Blood 0.0.25, median of three):

| Page | A new visitor | One who comes back |
|---|---|---|
| A new game | 755, now 657 | 595, now 558 |
| Marble | 556, now 548 | 532, now 460 |
| The Pump House | 1020, now 924 | 869, now 755 |

**Memory.** In seven minutes of walking round, 25,000 frames, what the page and the chip's process hold did not grow. The program's
went from 57 to 72 MB: that was what was kept for every tick. A finished game keeps none of it ([D-194](../../docs/decisions.md)): a new game's program has 14.8 MB after ten minutes and the same after an hour, both by a script of as
many lines (`python3 -B pkg/kit/tools/tape.py --only --page --hour`). With all of it kept it had 27 and 73.

We build with `--lto full`. In Blood 0.0.26 even full LTO can leave the game's door in a different object from its caller. `ship.half` calls the door directly for its version before passing its address on. See [how to choose a linker](../../docs/how/page-for-friends.md).

## The rules

| Rule | Holds |
|---|---|
| files | only what the page lists is there, all of it, and no link |
| names | each file but `index.html` and `notices.txt` has its own hash in its name, so a server may let a browser keep it for ever |
| sizes | the page knows how long each file is, and says so when one comes in part |
| sounds | every sound that the level names is there, and whole |
| front | what stands before the game is no program |
| paths | nothing names a place of the machine it was made on |
| elsewhere | neither the page nor its JavaScript names another server |
| root | every file is asked for from beside the page, never from the server's root, so the folder may lie under any path |
| policy | the page tells the browser to refuse every server but its own, and every script but these |
| asks | the program asks for no function that the page does not give. So it can fetch nothing, whatever it holds |
| making | no compiler, daemon or MCP server is in it, by the words of `pkg/ship` |

## How it is

**Time.** The browser asks for a frame when its display wants one, and `walk.Hand` makes the ticks that are due, sixty a second, as in a window. A tab
that is hidden is asked for none; when it is back, a long stop is not caught up with. As it goes out of sight, is closed or goes to another address, the picture that is waited for comes at once, a
single time: the program runs within the browser's own call, a game that asks `kit.leaves()` is told, and what the player set is written.

**What it keeps.** What a player set (`kit.settings`) is one text in the browser's `localStorage`, by the game's identifier, for other games may be at the same address. A browser that keeps nothing
throws, and the page plays on and says so on the console. The hand menu keeps its own preferences separately.

**Input.** Keys are told apart by where they are on the board, so one pressed as `a` and let go as `A` does not stick. What is down goes up when the
page loses the focus, is hidden, or Command is let go, for no browser on a Mac says that a key went up that was held with it. A click takes the
mouse, because a browser gives it only then; Escape gives it back, and Escape again opens the pause menu, which can end the game (that a
browser keeps the first one for itself is its own rule, and was not tried by hand).

**The picture** has the canvas's own dots, whatever the scale, also while the window is dragged larger. The deferred frame draws it, enlarged by our own upscale
([`gfx`](../gfx/README.md)). If the browser refuses it, at the start or in the middle, the small renderer goes on from the same tick.

**A wait gives the turn back to the browser** (JSPI), and a canvas's texture is gone after that. So everything that waits for the chip waits before the
texture is taken: `Studio.wait_for_room`.

**Who cannot play is told why** in one sentence, before anything large is fetched: no https, no WebGPU, no JSPI, no chip. So is one whose file
did not come or came in part, and one whose chip is taken away in the middle.

**Nothing is kept.** A visitor's session ends with the page. A game that keeps its last minutes (`kit.tape`) hands them out as a download when it says so, and beside the words when it stops by a fault.

## Fingers

`page.js` hands every touch to the host with its number, its place and how hard it presses, and keeps from it what a browser would do with it: zoom, scroll, select, a second tap. A finger that the browser takes away, or that is down when the page
loses the front, is told as lost and not as lifted. Where the first pointer is a coarse one the game is told that it is played with fingers before anything was touched. Sound begins when the first touch is **lifted**: before that no
browser takes it for a wish. How the phone is held is asked for when the game first wants it (`Say.wants_tilt`), and again at the next touch where the browser wants one. Safari counts the acceleration the other way round, and Chrome has Safari's question too,
so it is told by its engine and not by the question.

`python3 -B pkg/kit/tools/touch.py --page` plays two games so and measures: from a finger to the picture that has it 18 ms, from a mouse 18 (the middle of 30 each, MacBook Air M3, a browser with no window), and with a finger that is held still each frame
asks the chip for what it asks for with none. `touch_plant.py` beside it plants six faults here.

## Which browsers

Run: Chromium 158 (Brave) and Chrome 159 on a MacBook Air M3, with no window. Everything else in this table is what the makers say, read on 27 December 2026.

| Browser | WebGPU | JSPI |
|---|---|---|
| Chrome, Edge, Brave | since 113 on Windows and macOS ([web.dev](https://web.dev/blog/webgpu-supported-major-browsers)) | since 137 ([Chrome](https://developer.chrome.com/release-notes/137)) |
| Safari | since 26, on macOS 26 and later ([web.dev](https://web.dev/blog/webgpu-supported-major-browsers)) | since 27.0 ([WebKit](https://webkit.org/blog/18325/webkit-features-for-safari-27-0/)) |
| Firefox | Windows since 141 ([web.dev](https://web.dev/blog/webgpu-supported-major-browsers)); every macOS on Apple silicon since 147 ([MDN](https://developer.mozilla.org/en-US/docs/Mozilla/Firefox/Releases/147)); Linux in progress when web.dev wrote | since 153 ([MDN](https://developer.mozilla.org/en-US/docs/Mozilla/Firefox/Releases/153)) |

So by their makers' word a current Safari and a current Firefox have what the page needs. Neither was tried: Safari cannot run with no window, and no
Firefox was at hand.

## Not here

- Saving, and playing with others. A phone that somebody held: fingers were tried in a Chromium that takes itself for one, and on WebKit not at all.
- A folder is served uncompressed by the plainest servers (`python3 -m http.server`): then all of it is sent.
