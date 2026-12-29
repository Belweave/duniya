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

## What is Blood and what is not

The window, the loop, input, the simulation and both renderers are the ones a Mac runs. A game asks `host` for a window and never learns
that it got a canvas. A program cannot reach a browser without JavaScript, so there are two files of it and no more:

| File | What it is |
|---|---|
| `bgpu.js` | bgpu's own half of WebGPU, taken from `vendor/bgpu` as it is |
| [`web/page.js`](web/page.js) | ours: the canvas and its size, keys, mouse and pad, the files, the time, and a sentence when something is missing |

No package, no framework, nothing of another server. [`web/index.html`](web/index.html) is the page around the canvas; `page.py` fills it.

| In Blood | What it is |
|---|---|
| `page.Clock`, `page.Stdio` | layers for `std.sys.Clock` and `std.sys.Stdio`: the page's clock, and its console |
| `page.unpack(folder)` | puts the files that were fetched where the program reads files (provide `std.sys.MemFs`). `words` is one of them: what a terminal would give the program |
| `page.hand_over(folder)` | gives the files that the program made back to the page |
| `page.chip_errors()` | how many errors the graphics chip has told the page of. In a browser they reach Blood in no other way |

`host` asks the page for three things more, in its own files: how far a held mouse went, the pad, and to shake it.

## What a game brings

The `app.json` it ships with (`pkg/ship`), and in it `page`: a folder with a package of its own, the `entry` and the `hint` a player sees
until the mouse is held. The entry is an exported function with the wiring of `main`, for Blood lets only such a function provide layers;
`pkg/walk/app/page` is one, of 66 lines. The game half is linked in by the same door as in an app (`ship.Linked`), and has the same id.

**A scene with no game in it** says `"half": null`, brings a program of its own and a page package, and is asked for no id: `examples/ramen` is one.
`tools/demos.py` makes the pages of [duniya.belweave.com/demos](https://duniya.belweave.com/demos/), and tries each.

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
**Memory.** In seven minutes of walking round, 25,000 frames, what the page and the chip's process hold did not grow. The program's went from 57 to 72 MB: that is no
page's doing but the game's, which keeps about 450 bytes for each tick, more than its tape and its hashes are, and natively it does the same. So an hour would
take some 100 MB. Who holds them has not been looked for.

`--lto full` is needed: with the thin one Blood 0.0.25 does not link the room (`duniya_image` is taken for data in one part and for a function in another).

## The rules

| Rule | Holds |
|---|---|
| files | only what the page lists is there, all of it, and no link |
| names | each file but `index.html` and `notices.txt` has its own hash in its name, so a server may let a browser keep it for ever |
| sizes | the page knows how long each file is, and says so when one comes in part |
| paths | nothing names a place of the machine it was made on |
| elsewhere | neither the page nor its JavaScript names another server |
| root | every file is asked for from beside the page, never from the server's root, so the folder may lie under any path |
| policy | the page tells the browser to refuse every server but its own, and every script but these |
| asks | the program asks for no function that the page does not give. So it can fetch nothing, whatever it holds |
| making | no compiler, daemon or MCP server is in it, by the words of `pkg/ship` |

## How it is

**Time.** The browser asks for a frame when its display wants one, and `walk.Hand` makes the ticks that are due, sixty a second, as in a window. A tab
that is hidden is asked for none; when it is back, a long stop is not caught up with.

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

**Nothing is kept.** A visitor's session ends with the page.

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

- **Sound.** Its place: `pkg/sound` mixes with no device, so what is missing is a `Speakers` layer for wasm and, in `page.js`, an `AudioContext` with a small
  worklet that takes blocks of samples. A browser lets sound begin only from a click or a key, and the click that takes the mouse is one.
  Until then the sounds of a game are left out of its page (`page.py`, `stage.sounds_of`), so nobody waits for what they cannot hear.
- Touch, phones, saving, and playing with others.
- A folder is served uncompressed by the plainest servers (`python3 -m http.server`): then all of it is sent.
