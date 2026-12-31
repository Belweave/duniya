"""A real browser with no window, for the page's check: a Chromium that is installed, a profile of its own that is removed, and a server on this
machine alone. It is spoken to through two pipes (the DevTools protocol), so no port is open for it. Python's own library and nothing else."""
import http.server, json, os, queue, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path

PLACES = ["/Applications/Brave Browser.app/Contents/MacOS/Brave Browser", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
          "/Applications/Chromium.app/Contents/MacOS/Chromium", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
          "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "brave-browser"]


def found():
    """The browser to use: DUNIYA_BROWSER if it is set, or else the first that is installed. Nothing if there is none."""
    for p in [os.environ["DUNIYA_BROWSER"]] if os.environ.get("DUNIYA_BROWSER") else PLACES:
        if (at := shutil.which(p)): return at


# In headless Chrome on Linux, ANGLE and WebGPU must share the canvas. With only WebGPU on Vulkan, Chrome 159 fails to
# create the shared image on the first frame. Draw fewer pixels on the software adapter, keeping the same layout.
DRAWS = [] if sys.platform == "darwin" else [
    "--enable-unsafe-webgpu", "--enable-unsafe-swiftshader", "--use-webgpu-adapter=swiftshader",
    "--use-angle=vulkan", "--use-vulkan=swiftshader", "--disable-vulkan-surface", "--enable-features=Vulkan,VulkanFromANGLE",
    "--force-device-scale-factor=0.5",
]

# In every page of a check, before anything of its own: a loudspeaker that is none, which plays into nothing at a loudspeaker's pace. `--mute-audio` below says it a
# second time. `loud` holds what was opened.
SILENT = """window.loud = []; if (globalThis.AudioContext) { const Real = AudioContext
window.AudioContext = class extends Real { constructor(how) { super({ ...how, sinkId: { type: 'none' } }); loud.push(this) } } }
"""


class Broke(Exception): pass
class Gone(Broke):
    """The browser itself is no more: that says nothing of the page."""


class Browser:
    def __init__(self, flags=()):
        self.profile = tempfile.mkdtemp(prefix="duniya-page-profile-")
        ours, theirs = os.pipe(), os.pipe()  # to it, from it
        words = [found(), "--headless=new", "--remote-debugging-pipe", f"--user-data-dir={self.profile}", "--no-first-run", "--no-default-browser-check", "--mute-audio", "--disable-background-networking",
                 "--disable-component-update", "--disable-sync", "--disable-extensions", "--use-mock-keychain", "--password-store=basic", "--disable-features=Translate", *DRAWS, *flags, "about:blank"]
        self.process = subprocess.Popen(["/bin/sh", "-c", f'exec "$@" 3<&{ours[0]} 4>&{theirs[1]}', "sh", *words], pass_fds=(ours[0], theirs[1]), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        os.close(ours[0]); os.close(theirs[1])
        self.to, self.of = os.fdopen(ours[1], "wb", 0), os.fdopen(theirs[0], "rb", 0)
        self.last, self.answers, self.heard, self.more = 0, {}, [], threading.Condition()
        threading.Thread(target=self.listen, daemon=True).start()

    def listen(self):
        rest = b""
        while (part := self.of.read(1 << 16)):
            *whole, rest = (rest + part).split(b"\0")
            with self.more:
                for w in whole:
                    m = json.loads(w)
                    if "id" in m: self.answers[m["id"]] = m
                    else: self.heard.append(m)
                self.more.notify_all()
        with self.more: self.answers[None] = True; self.more.notify_all()

    def call(self, method, params=None, session=None, limit=60):
        self.last += 1; me = self.last
        try: self.to.write(json.dumps({"id": me, "method": method, "params": params or {}, **({"sessionId": session} if session else {})}).encode() + b"\0")
        except OSError: raise Gone(f"the browser ended before it was asked {method}")
        with self.more:
            if not self.more.wait_for(lambda: me in self.answers or None in self.answers, limit): raise Broke(f"{method} was not answered in {limit} s")
            if me not in self.answers: raise Gone(f"the browser ended before it answered {method}")
            m = self.answers.pop(me)
        if "error" in m: raise Broke(f"{method}: {m['error'].get('message')}")
        return m["result"]

    def close(self):
        try: self.call("Browser.close", limit=5)
        except (Broke, OSError): pass
        try: self.process.wait(10)
        except subprocess.TimeoutExpired: os.killpg(self.process.pid, 9); self.process.wait()
        # Its helpers may write for a moment more.
        for _ in range(50):
            shutil.rmtree(self.profile, ignore_errors=True)
            if not os.path.exists(self.profile): break
            time.sleep(0.1)

    def __enter__(self): return self
    def __exit__(self, *_): self.close()


class Tab:
    """One page. `first` is JavaScript that runs before any of the page's own."""
    def __init__(self, browser, url, first="", size=(1280, 800)):
        self.b = browser
        self.target = browser.call("Target.createTarget", {"url": "about:blank"})["targetId"]
        self.session = browser.call("Target.attachToTarget", {"targetId": self.target, "flatten": True})["sessionId"]
        for d in ("Page", "Runtime", "Network", "Log"): self.call(f"{d}.enable")
        self.resize(size)
        self.call("Emulation.setFocusEmulationEnabled", {"enabled": True})
        self.call("Page.addScriptToEvaluateOnNewDocument", {"source": SILENT + first})
        self.went = time.monotonic()
        self.call("Page.navigate", {"url": url})

    def call(self, method, params=None, limit=60): return self.b.call(method, params, self.session, limit)
    # How many dots a point has is the browser's own (0 here; `--force-device-scale-factor`): a canvas is not told of one that is made up.
    def resize(self, size): self.call("Emulation.setDeviceMetricsOverride", {"width": size[0], "height": size[1], "deviceScaleFactor": 0, "mobile": False})

    def eval(self, text, limit=60):
        r = self.call("Runtime.evaluate", {"expression": text, "awaitPromise": True, "returnByValue": True}, limit)
        if "exceptionDetails" in r: raise Broke(f"the page: {r['exceptionDetails'].get('exception', {}).get('description') or r['exceptionDetails'].get('text')}")
        return r["result"].get("value")

    def until(self, text, limit=60):
        """Waits, in the page itself, until this is true there."""
        end = time.monotonic() + limit
        while time.monotonic() < end:
            # A page that works on without a pause, as one that plays a tape does, answers only when it is done.
            if (got := self.eval(text, max(1, end - time.monotonic()))): return got
            time.sleep(0.05)
        raise Broke(f"it did not come to be in {limit} s: {text}. The page says: {self.eval('document.body.innerText')!r}")

    def events(self, *kinds):
        with self.b.more: return [m for m in self.b.heard if m.get("sessionId") == self.session and m["method"] in kinds]

    def asked_for(self): return [m["params"]["request"]["url"] for m in self.events("Network.requestWillBeSent")]
    def said(self): return [" ".join(str(a.get("value", a.get("description", ""))) for a in m["params"]["args"]) for m in self.events("Runtime.consoleAPICalled")]

    KEYS = {"Escape": 27, "Tab": 9, "Shift": 16, "Meta": 91, " ": 32, "ArrowDown": 40, "Enter": 13}
    def key(self, name, down, code=None, **more):
        n = self.KEYS.get(name) or ord(name.upper())
        self.call("Input.dispatchKeyEvent", {"type": "rawKeyDown" if down else "keyUp", "key": name, "code": code or (f"Key{name.upper()}" if len(name) == 1 and name.isalpha() else name), "windowsVirtualKeyCode": n, **more})

    def mouse(self, kind, x, y, **more): self.call("Input.dispatchMouseEvent", {"type": kind, "x": x, "y": y, **more})
    def close(self): self.b.call("Target.closeTarget", {"targetId": self.target})


class Server:
    """Serves one folder, and `more` files by name that are in no folder (None: one that is not to be there), on 127.0.0.1 and a free port, as a plain server does: with gzip, and with names that have a hash kept for ever.
    `under` is a folder of the server's that the page lies in (`demos/one/`); outside it nothing is there."""
    TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript", ".wasm": "application/wasm", ".txt": "text/plain; charset=utf-8"}

    def __init__(self, folder, more=None, gzip=True, under=""):
        import gzip as pack
        kept, more = {}, more or {}
        class Answer(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            def log_message(self, *_): pass
            def do_GET(self):
                name = self.path.split("?")[0].lstrip("/")
                if not name.startswith(under): self.send_error(404); return
                name = name[len(under):] or "index.html"
                f = Path(folder) / name
                if more.get(name, b"") is None or name not in more and (".." in name or not f.is_file()): self.send_error(404); return
                if name not in kept: data = more[name] if name in more else f.read_bytes(); kept[name] = data, pack.compress(data, 9)
                raw, small = kept[name]
                squeeze = gzip and "gzip" in self.headers.get("Accept-Encoding", "")
                data = small if squeeze else raw
                self.send_response(200)
                self.send_header("Content-Type", self.TYPES.get(f.suffix, "application/octet-stream"))
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-cache" if f.suffix in (".html", ".txt") else "public, max-age=31536000, immutable")
                if squeeze: self.send_header("Content-Encoding", "gzip")
                try: self.end_headers(); self.wfile.write(data)
                except OSError: self.close_connection = True  # the browser went away in the middle of it
        Answer.TYPES = self.TYPES
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Answer)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/{under}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self): self.server.shutdown(); self.server.server_close()
    def __enter__(self): return self
    def __exit__(self, *_): self.close()
