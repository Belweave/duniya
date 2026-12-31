# A page for friends to play

Asked as: web page, share with friends, browser game, publish, html5, webgl, webgpu, itch.io, host my game, let friends play, link to my game, play online in a browser

One command makes a folder. Any web server shows it, from any path, and whoever opens it plays: nothing to install.

```sh
./duniya page
```

The folder is `out/page`. The answer gives its size, the browser that tried it here and a picture from that browser. If no browser was found, the answer says so.

**Look at it yourself first**, for a file opened by a double click does not run, as with every page of this kind:

```text
python3 -m http.server -b 127.0.0.1 -d out/page 8000
```

Open `http://127.0.0.1:8000/`. Stop the server with Ctrl-C.

**Then put the folder somewhere.** Any place that shows plain files will do: itch.io (a zip of what is IN the folder, "This file will be played in the browser"), GitHub Pages, Netlify, your own server. `.wasm` must be sent as `application/wasm`, which all of
these do. It is your decision and your account: the engine publishes nothing.

**What your friends need:** a browser with WebGPU and WebAssembly JSPI, a secure connection (HTTPS or localhost) and a keyboard or a pad. We tried Chromium browsers on Mac and Linux. On a phone
nothing happens under a finger unless the game says what: [on-a-phone.md](on-a-phone.md).

**What is different there:** no sound and no mouse before the first click, so `f.waits` in `words.blood` is true until then: say what the hands do. While it loads there is a plain line; `"page": { "front": "page/front.html" }` in `app.json` puts HTML of yours before it.

Each visit starts a new world. The browser can keep preferences and records named by `kit.settings` in local storage, under the game's identifier. If it refuses storage, the game still plays.

| It is refused | Do |
|---|---|
| `wasm-ld` was not found | Install LLVM's linker with `apt install lld` on Ubuntu or `brew install lld` on a Mac. Run `./duniya doctor` to see which linker answers. To choose one, set `BLOOD_WASM_LD` to its path, e.g. `export BLOOD_WASM_LD=/usr/bin/wasm-ld-21` on Ubuntu 26.04. |
| `symbol type mismatch: duniya_image` | Update the engine and rebuild the page. Older engines could fail even with LLD 21 and 22. The game's `door.blood` stays as it is. |
| no `credits.txt` | each folder of models, pictures, faces or sounds says whose they are |
| no browser here to try it in | Set `DUNIYA_BROWSER` to a Chromium executable or try the folder yourself. |

Together over a line, each at home, is not there yet: [choose.md](../choose.md).
