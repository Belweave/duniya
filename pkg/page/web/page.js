// What a browser gives a game of ours and nothing else can: a canvas with its size, keys, mouse and pad, the files, the time, and a
// plain sentence when something is missing. `bgpu.js` beside it is bgpu's own half, unchanged. Nothing here knows which game it is.

const KEYS = ['Escape', 'Enter', ' ', 'Tab', 'Backspace', 'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Shift', 'Control', 'Alt']
/** Where a pad of the browser's `standard` mapping has the buttons of `PadButton`, in that order. */
const PAD = [0, 1, 2, 3, 4, 5, 10, 11, 12, 13, 14, 15, 9, 8]

class Missing extends Error {}

/** What this browser lacks, in one sentence, or nothing. Asked before anything large is fetched. */
async function missing() {
  if (!globalThis.isSecureContext) return 'This page has to come over https: a browser draws with WebGPU only then.'
  if (!navigator.gpu) return 'This browser has no WebGPU, which draws the picture: a current Chrome, Edge or Brave on a computer has it, and Safari from version 26 on.'
  if (!('Suspending' in WebAssembly)) return 'This browser cannot let a program wait for the picture (JSPI): Chrome, Edge and Brave can from version 137 on, Firefox from 153 and Safari from 27.'
  if (!await navigator.gpu.requestAdapter().catch(() => null)) return 'This browser has WebGPU, but found no graphics chip that it may use.'
}

/** Fetches every file, saying how far it is, and gives their bytes by name. `sizes` are those of the files, not of what is sent. */
async function fetched(sizes, say) {
  const all = Object.values(sizes).reduce((a, b) => a + b, 0), files = new Map()
  let had = 0
  await Promise.all(Object.entries(sizes).map(async ([name, size]) => {
    const answer = await fetch(name).catch(() => null)
    if (!answer?.ok) throw new Missing(`The file ${name} did not come${answer ? `: the server says ${answer.status}` : ''}. Load the page again.`)
    const bytes = new Uint8Array(size), from = answer.body.getReader()
    let at = 0
    for (let part; !(part = await from.read()).done; at += part.value.length, had += part.value.length) {
      if (at + part.value.length > size) throw new Missing(`The file ${name} is not the one this page was made with. Load the page again.`)
      bytes.set(part.value, at)
      say(`Loading: ${(had / 1e6).toFixed(1)} of ${(all / 1e6).toFixed(1)} MB`)
    }
    if (at !== size) throw new Missing(`The file ${name} came only in part. Load the page again.`)
    files.set(name, bytes)
  }))
  return files
}

/** The one canvas, and what happens on it, kept until the program asks. Numbers and order are those of `bgpu_window/web.blood`. */
function canvasOf(host, parent, hint) {
  let canvas, events = [], down = new Map(), wants = false, went = [0, 0], size
  const stop = new AbortController()
  const on = (to, name, f) => to.addEventListener(name, f, { signal: stop.signal, passive: false })
  const locked = () => document.pointerLockElement === canvas
  const tell = () => { hint(wants && !locked()) }
  const number = e => { const i = KEYS.indexOf(e.key); return i >= 0 ? i : /^[a-z0-9]$/i.test(e.key) ? 256 + e.key.toUpperCase().charCodeAt(0) : 1024 + e.keyCode }
  // Whatever is down goes up: what is let go while the page does not hear it would stay down for ever.
  const release = () => { for (const e of down.values()) events.push(e); down.clear(); went = [0, 0] }
  const press = (what, kind, n) => { if (!down.has(what)) { down.set(what, [kind, n, 0]); events.push([kind, n, 1]) } }
  const lift = what => { if (down.has(what)) { events.push(down.get(what)); down.delete(what) } }
  const at = e => [4, e.offsetX * canvas.width / canvas.clientWidth, e.offsetY * canvas.height / canvas.clientHeight]
  const resized = entries => {
    const e = entries[0], dots = e.devicePixelContentBoxSize?.[0]
    size = dots ? [2, dots.inlineSize, dots.blockSize] : [2, Math.round(e.contentRect.width * devicePixelRatio), Math.round(e.contentRect.height * devicePixelRatio)]
  }
  return {
    bgpu_window_open: (title, length, width, height) => {
      if (canvas) return 0
      canvas = document.createElement('canvas')
      Object.assign(canvas, { width, height, tabIndex: 0 })
      canvas.dataset.rawHandle = 1
      canvas.setAttribute('aria-label', host.text(title, length))
      // A key with Command or Control is the browser's. macOS never says that a key went up that was held with Command.
      on(canvas, 'keydown', e => { if (e.metaKey || e.ctrlKey && e.key !== 'Control' || e.key === 'Tab' && e.shiftKey) return; press(e.code, 3, number(e)); if (number(e) < 1024) e.preventDefault() })
      on(canvas, 'keyup', e => { if (e.key === 'Meta') release(); else lift(e.code) })
      on(canvas, 'mousedown', e => { canvas.focus(); events.push(at(e)); press(e.button, 5, e.button); if (wants && !locked()) canvas.requestPointerLock()?.catch?.(() => {}) ; e.preventDefault() })
      on(window, 'mouseup', e => lift(e.button))
      on(canvas, 'mousemove', e => { if (locked()) { went[0] += e.movementX; went[1] += e.movementY } else events.push(at(e)) })
      on(canvas, 'wheel', e => { events.push([6, -e.deltaY / (e.deltaMode ? 1 : 40), 0]); e.preventDefault() })
      on(canvas, 'contextmenu', e => e.preventDefault())
      on(canvas, 'blur', release)
      on(window, 'blur', release)
      on(document, 'visibilitychange', release)
      on(document, 'pointerlockchange', tell)
      parent.prepend(canvas)
      canvas.focus()
      const watch = new ResizeObserver(resized)
      try { watch.observe(canvas, { box: 'device-pixel-content-box' }) } catch { watch.observe(canvas) }
      stop.signal.addEventListener('abort', () => watch.disconnect())
      size = [2, Math.round(canvas.clientWidth * devicePixelRatio), Math.round(canvas.clientHeight * devicePixelRatio)]
      return 1
    },
    bgpu_window_close: () => { stop.abort(); if (locked()) document.exitPointerLock(); hint(false); canvas.remove() },
    bgpu_window_resize: () => {}, // The page says how large it is.
    bgpu_window_next: (_, to) => {
      const e = size ?? events.shift()
      size = undefined
      if (!e) return 0
      new Float64Array(host.program.memory.buffer, to >>> 0, 3).set(e)
      return 1
    },
    duniya_host_pointer: (_, want, to) => {
      if (wants !== !!want) { wants = !!want; if (!wants && locked()) document.exitPointerLock(); tell() }
      new Float64Array(host.program.memory.buffer, to >>> 0, 2).set(went)
      went = [0, 0]
      return locked() ? 1 : 0
    },
  }
}

const padNow = () => navigator.getGamepads?.().filter(p => p?.connected && p.mapping === 'standard').sort((a, b) => b.timestamp - a.timestamp)[0]
const pads = host => ({
  duniya_host_pad: to => {
    const p = document.hasFocus() && padNow()
    if (!p) return 0
    const bits = PAD.reduce((all, from, i) => all | (p.buttons[from]?.pressed ? 1 << i : 0), 0)
    new Float64Array(host.program.memory.buffer, to >>> 0, 7).set([p.axes[0], -p.axes[1], p.axes[2], -p.axes[3], p.buttons[6]?.value ?? 0, p.buttons[7]?.value ?? 0, bits])
    return 1
  },
  duniya_host_shake: (strongMagnitude, weakMagnitude, seconds) => {
    const by = padNow()?.vibrationActuator
    by?.playEffect?.('dual-rumble', { duration: seconds * 1000, strongMagnitude, weakMagnitude }).catch(() => {})
    return by?.playEffect ? 1 : 0
  },
})

/**
 * Plays. `Host` is bgpu.js's, `module` the name of the program, `packs` its files as {name on the server: name for the program},
 * `sizes` the bytes of all of them. `words` are what a terminal would give the program. Answers what became of it.
 */
export async function play({ Host, module, packs, sizes, words = '', parent = document.body }) {
  const line = parent.querySelector('#says'), hint = parent.querySelector('#hint')
  const say = (text, stays = false) => { if (line.textContent === text) return; line.textContent = text; line.hidden = !text; line.classList.toggle('stays', stays) }
  const done = { code: null, said: [], kept: new Map(), wrong: 0, why: '' }
  const over = why => { done.why ||= why; hint.hidden = true; say(done.why, true) }
  try {
    const lacks = await missing()
    if (lacks) throw new Missing(lacks)
    const files = await fetched(sizes, say)
    say('Starting')
    const host = new Host(), given = Object.entries(packs).map(([from, name]) => [new TextEncoder().encode(name), files.get(from)])
    given.push([new TextEncoder().encode('words'), new TextEncoder().encode(words)])
    // bgpu.js wraps what waits; the device is wanted bare, to be wrapped with a watch on it.
    const device = host.imports(f => f).bgpu_web_device, theirs = host.imports()
    let lost, rest = '', frame = 0
    const wrong = text => { done.wrong++; console.error(text) }
    const watched = device => {
      device.addEventListener('uncapturederror', e => wrong(e.error.message))
      device.lost.then(({ reason, message }) => { if (reason !== 'destroyed') { lost = true; over(`The graphics chip was taken away from this page${message ? ` (${message})` : ''}. Load the page again.`) } })
    }
    const env = {
      ...theirs, ...canvasOf(host, parent, yes => { hint.hidden = !yes }), ...pads(host),
      // bgpu.js keeps an error of the chip to itself and does not hear that the chip is gone.
      bgpu_web_device: new WebAssembly.Suspending(async (...a) => { const id = await device(...a); if (id) watched(host.things[id]); return id }),
      // A frame that was shown is never let go of by bgpu 0.1.3: the next one's coming lets go of it, or the page grows with every picture.
      bgpu_web_frame: surface => { if (frame) theirs.bgpu_web_drop(frame); return frame = theirs.bgpu_web_frame(surface) },
      bgpu_web_drop: id => { if (id === frame) frame = 0; theirs.bgpu_web_drop(id) },
      bgpu_web_next_frame: new WebAssembly.Suspending(() => new Promise(r => requestAnimationFrame(() => { if (lost) return; say(''); r() }))),
      duniya_page_now: () => performance.now(),
      duniya_page_say: (at, n, bad) => {
        const lines = (rest + host.text(at, n)).split('\n')
        rest = lines.pop()
        for (const l of lines) { done.said.push(l); console[bad ? 'error' : 'log'](l); if (l.startsWith('STOPPED ')) over(`The game stopped: ${l.slice(8)}`) }
      },
      duniya_page_wrong: () => done.wrong,
      duniya_page_files: () => given.length,
      duniya_page_name_len: i => given[i][0].length,
      duniya_page_name: (i, at, n) => { host.bytes(at, n).set(given[i][0]) },
      duniya_page_file_len: i => given[i][1].length,
      duniya_page_file: (i, at, n) => { host.bytes(at, n).set(given[i][1]); given[i][1] = null },
      duniya_page_keep: (name, n, at, m) => { done.kept.set(host.text(name, n), host.bytes(at, m).slice()) },
    }
    const { instance } = await WebAssembly.instantiate(files.get(module), { env })
    files.clear()
    host.program = instance.exports
    instance.exports.__wasm_call_ctors?.()
    done.code = await WebAssembly.promising(instance.exports.duniya_start)()
    over('The game has ended. Load the page again to begin anew.')
  } catch (e) {
    if (!(e instanceof Missing)) console.error(e)
    over(e instanceof Missing ? e.message : `The game broke off: ${e.message}`)
  }
  return done
}
