// What a browser gives a game of ours and nothing else can: a canvas with its size, keys, mouse and pad, a loudspeaker, the files, the
// time, and a plain sentence when something is missing. `bgpu.js` beside it is bgpu's own half, unchanged. Nothing here knows which game
// it is. A browser runs it twice: as the page's, and once more where sound is made, for which only `registerProcessor` below is there.

const KEYS = ['Escape', 'Enter', ' ', 'Tab', 'Backspace', 'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Shift', 'Control', 'Alt']
/** What the keys that edit write: `host.TYPED_KEYS`. */
const EDITS = { Backspace: 8, Tab: 9, Enter: 13, Delete: 0x110000, ArrowLeft: 0x110001, ArrowRight: 0x110002, ArrowUp: 0x110003, ArrowDown: 0x110004, Home: 0x110005, End: 0x110006 }
/** Where a pad of the browser's `standard` mapping has the buttons of `PadButton`, in that order. */
const PAD = [0, 1, 2, 3, 4, 5, 10, 11, 12, 13, 14, 15, 9, 8, 17]

/** How the browser makes a pipeline without anybody waiting for it, by the numbers of `MAKE` in bgpu.js. */
const MADE_BESIDE = { 7: 'createRenderPipelineAsync', 8: 'createComputePipelineAsync' }

class Missing extends Error {}

/** What the page is seen on: `apple` for an iPhone or iPad, `android`, or nothing. An iPad calls itself a Mac, and no Mac has a glass that is touched. */
const made = () => /iPhone|iPad|iPod/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1) ? 'apple' : /Android/.test(navigator.userAgent) ? 'android' : ''

/** What this browser lacks, in one sentence, or nothing. Asked before anything large is fetched. */
async function missing() {
  if (!globalThis.isSecureContext) return 'This page has to come over https: a browser draws with WebGPU only then.'
  // On an iPhone and an iPad every browser is Safari underneath: another one is no way out there, and a newer system is.
  const on = made(), newer = { apple: 'On an iPhone or iPad it takes iOS 27, whichever browser you use: Settings, General, Software Update.', android: 'On Android a current Chrome has it.' }[on]
  if (!navigator.gpu) return `This browser has no WebGPU, which draws the picture. ${newer ?? 'A current Chrome, Edge or Brave on a computer has it, and Safari from version 26 on.'}`
  if (!('Suspending' in WebAssembly)) return `This browser cannot let a program wait for the picture (JSPI). ${newer ?? 'Chrome, Edge and Brave can from version 137 on, Firefox from 153 and Safari from 27.'}`
  if (!await navigator.gpu.requestAdapter().catch(() => null)) return 'This browser has WebGPU, but found no graphics chip that it may use.' + (on ? ' An older phone or tablet may have none that is good enough: the same address plays on a newer one, or on a computer.' : '')
}

/**
 * Fetches the files called `names`, saying how far it is, and gives their bytes by name. `sizes` are those of the files, not of what is sent.
 * The one called `module` is compiled while it comes, and given as `compiled`: from the server's own answer, for only then does Chrome keep
 * the compiled program for the next visit. What is counted is a copy. `came` is told of each piece: all that is there of the file, and how much.
 */
async function fetched(names, sizes, say, { loaded = () => {}, module, came = () => {} } = {}) {
  const all = names.reduce((a, n) => a + sizes[n], 0), files = new Map()
  let had = 0
  await Promise.all(names.map(async name => {
    const size = sizes[name]
    const answer = await fetch(name).catch(() => null)
    if (!answer?.ok) throw new Missing(`The file ${name} did not come${answer ? `: the server says ${answer.status}` : ''}. Load the page again.`)
    const bytes = new Uint8Array(size), from = (name === module ? answer.clone() : answer).body.getReader()
    // A server that calls it something else than `application/wasm` is refused here; then it is compiled from the bytes.
    const compiled = name === module && WebAssembly.compileStreaming(answer).catch(() => null)
    let at = 0
    for (let part; !(part = await from.read()).done; at += part.value.length) {
      if (at + part.value.length > size) throw new Missing(`The file ${name} is not the one this page was made with. Load the page again.`)
      bytes.set(part.value, at); had += part.value.length; came(bytes, at + part.value.length)
      loaded(had / all); say(`Loading: ${(had / 1e6).toFixed(1)} of ${(all / 1e6).toFixed(1)} MB`)
    }
    if (at !== size) throw new Missing(`The file ${name} came only in part. Load the page again.`)
    files.set(name, bytes)
    if (compiled) files.compiled = await compiled ?? await WebAssembly.compile(bytes)
  }))
  return files
}

/** The one canvas, and what happens on it, kept until the program asks. Numbers and order are those of `bgpu_window/web.blood`. */
function canvasOf(host, parent, begins, waits, leaves) {
  let canvas, events = [], down = new Map(), wants = false, went = [0, 0], size
  const stop = new AbortController()
  const on = (to, name, f) => to.addEventListener(name, f, { signal: stop.signal, passive: false })
  const locked = () => document.pointerLockElement === canvas
  const take = () => { canvas.focus(); if (wants && !locked()) canvas.requestPointerLock?.()?.catch?.(() => {}) }
  const number = e => { const i = KEYS.indexOf(e.key); return i >= 0 ? i : /^[a-z0-9]$/i.test(e.key) ? 256 + e.key.toUpperCase().charCodeAt(0) : 1024 + e.keyCode }
  // Whatever is down goes up: what is let go while the page does not hear it would stay down for ever.
  const release = () => { for (const e of down.values()) events.push(e); down.clear(); went = [0, 0] }
  const press = (what, kind, n, when) => { if (!down.has(what)) { down.set(what, [kind, n, 0]); events.push([kind, n, 1, when]) } }
  // What a key writes: a letter by its number, or a key that edits, by the numbers of `host.TYPED_KEYS`.
  const typed = e => { const i = EDITS[e.key]; const n = i ?? ([...e.key].length === 1 ? e.key.codePointAt(0) : 0); if (n) events.push([7, n, 0, e.timeStamp]) }
  const lift = what => { if (down.has(what)) { events.push(down.get(what)); down.delete(what) } }
  const at = e => [4, e.offsetX * canvas.width / canvas.clientWidth, e.offsetY * canvas.height / canvas.clientHeight]
  const resized = entries => {
    const e = entries[0], dots = e.devicePixelContentBoxSize?.[0]
    size = dots ? [2, dots.inlineSize, dots.blockSize] : [2, Math.round(e.contentRect.width * devicePixelRatio), Math.round(e.contentRect.height * devicePixelRatio)]
  }
  // Fingers and pens, each [its number, what it did in the order of `host.FingerDoes`, where in dots, how hard, when]. A mouse is none.
  const fingers = [], touching = new Set()
  const finger = (e, does) => {
    if (e.pointerType === 'mouse' || does && !touching.has(e.pointerId)) return
    if (does > 1) touching.delete(e.pointerId); else touching.add(e.pointerId)
    // By the same measure as `at`, and from the canvas: a finger that slid off it is still the canvas's. A glass that does not feel says one half, or one.
    const [, x, y] = at(e), hard = e.pointerType !== 'pen' && [0.5, 1].includes(e.pressure) ? 0 : e.pressure
    fingers.push([e.pointerId >>> 0, does, x, y, hard, e.timeStamp])
  }
  // Whoever is not looked at has no finger on the glass. The browser does not always say so.
  const lose = () => { for (const id of touching) fingers.push([id >>> 0, 3, 0 / 0, 0 / 0, 0, 0]); touching.clear() }
  const glass = deviceOf(stop.signal)
  return {
    bgpu_window_open: (title, length, width, height) => {
      if (canvas) return 0
      canvas = document.createElement('canvas')
      Object.assign(canvas, { width, height, tabIndex: 0 })
      canvas.dataset.rawHandle = 1
      canvas.setAttribute('aria-label', host.text(title, length))
      // A key with Command or Control is the browser's. macOS never says that a key went up that was held with Command.
      on(canvas, 'keydown', e => { if (e.metaKey || e.ctrlKey && e.key !== 'Control' || e.key === 'Tab' && e.shiftKey) return; press(e.code, 3, number(e), e.timeStamp); typed(e); if (number(e) < 1024) e.preventDefault() })
      on(canvas, 'keyup', e => { if (e.key === 'Meta') release(); else lift(e.code) })
      on(canvas, 'mousedown', e => { take(); events.push(at(e)); press(e.button, 5, e.button, e.timeStamp); e.preventDefault() })
      // The first click or key is where it begins for the player. A button that the game's own front has is one too.
      on(window, 'mousedown', e => { begins(); if (e.target !== canvas && e.target.closest?.('#front')) { take(); e.preventDefault() } })
      on(window, 'keydown', e => { if (!['Meta', 'Control', 'Alt', 'Shift'].includes(e.key)) begins() })
      on(window, 'mouseup', e => lift(e.button))
      // Neither a zoom nor a scroll nor a selection comes of it, and no made-up mouse after it.
      on(canvas, 'touchstart', e => e.preventDefault())
      on(document, 'gesturestart', e => e.preventDefault())
      on(window, 'pointerdown', e => { if (e.pointerType !== 'mouse') begins() })
      on(canvas, 'pointerdown', e => { if (e.pointerType === 'mouse') return; canvas.focus({ preventScroll: true }); finger(e, 0); e.preventDefault() })
      on(canvas, 'pointermove', e => finger(e, 1))
      on(canvas, 'pointerup', e => finger(e, 2))
      on(canvas, 'pointercancel', e => finger(e, 3))
      on(window, 'blur', lose)
      on(document, 'visibilitychange', () => { if (document.hidden) lose() })
      glass.of(canvas)
      on(canvas, 'mousemove', e => { if (locked()) { went[0] += e.movementX; went[1] += e.movementY } else events.push(at(e)) })
      on(canvas, 'wheel', e => { events.push([6, -e.deltaY / (e.deltaMode ? 1 : 40), 0]); e.preventDefault() })
      on(canvas, 'contextmenu', e => e.preventDefault())
      on(canvas, 'blur', release)
      on(window, 'blur', release)
      on(document, 'visibilitychange', release)
      parent.prepend(canvas)
      canvas.focus()
      const watch = new ResizeObserver(resized)
      try { watch.observe(canvas, { box: 'device-pixel-content-box' }) } catch { watch.observe(canvas) }
      stop.signal.addEventListener('abort', () => watch.disconnect())
      size = [2, Math.round(canvas.clientWidth * devicePixelRatio), Math.round(canvas.clientHeight * devicePixelRatio)]
      return 1
    },
    bgpu_window_close: () => { stop.abort(); if (locked()) document.exitPointerLock(); canvas.remove() },
    bgpu_window_resize: () => {}, // The page says how large it is.
    bgpu_window_next: (_, to) => {
      const e = size ?? events.shift()
      size = undefined
      if (!e) return 0
      new Float64Array(host.program.memory.buffer, to >>> 0, 4).set([e[0], e[1], e[2], e[3] ? Math.max(0, performance.now() - e[3]) / 1000 : 0])
      return 1
    },
    duniya_host_pointer: (_, want, to) => {
      if (wants !== !!want) { wants = !!want; if (!wants && locked()) document.exitPointerLock() }
      new Float64Array(host.program.memory.buffer, to >>> 0, 2).set(went)
      went = [0, 0]
      return (locked() ? 1 : 0) | (waits() ? 2 : 0) | (leaves() ? 4 : 0)
    },
    duniya_host_finger: to => {
      const f = fingers.shift()
      if (!f) return 0
      new Float64Array(host.program.memory.buffer, to >>> 0, 6).set([...f.slice(0, 5), f[5] ? Math.max(0, performance.now() - f[5]) / 1000 : 0])
      return 1
    },
    duniya_host_device: (wants, to) => new Float64Array(host.program.memory.buffer, to >>> 0, 16).set(glass.now(!!wants)),
    duniya_host_knock: knock,
  }
}

/** Shakes the phone once, where the browser can: Android's can, and Safari does not. How strongly cannot be said, so a weak one is a row of short ones. */
function knock(strong, weak, seconds) {
  const how = Math.min(1, Math.max(strong, weak))
  if (!navigator.vibrate || how < 0.05) return
  const row = []
  if (seconds < 0.03) row.push(Math.round(8 + 12 * how)); else for (let ms = seconds * 1000; ms > 0; ms -= 20) row.push(Math.round(20 * how), 20 - Math.round(20 * how))
  navigator.vibrate(row)
}

/** The device round the canvas: the edges it keeps for itself, how large it is, and, for a game that wants to know, how it is held (`host.GlassSystem.device`). */
function deviceOf(signal) {
  // A browser's own dot is a 160th of an inch on Android, about a 157th on an iPhone and a 132nd on an iPad; on the glass of a laptop about a 125th. No glass, no size.
  const mm = !navigator.maxTouchPoints ? 0 : 25.4 / ({ apple: /iPhone|iPod/.test(navigator.userAgent) ? 157 : 132, android: 160 }[made()] ?? 125)
  const fingers = matchMedia('(pointer: coarse)')
  const probe = document.createElement('div')
  probe.style.cssText = 'position:fixed;visibility:hidden;pointer-events:none;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)'
  let canvas, edges
  let is = 0, wanted = false, since = 0, weight = [0, -1, 0], turned = [0, 0, 0], pushed = [0, 0, 0]
  // Some have to be asked, and Safari from inside a touch. Chrome has the question too, so it does not tell who one is.
  const asks = () => globalThis.DeviceMotionEvent?.requestPermission
  const heard = e => {
    const g = e.accelerationIncludingGravity, a = e.acceleration, r = e.rotationRate, apple = made() === 'apple', sign = apple ? 1 : -1
    // Safari counts a weight the way it pulls and not the way it is held up, and names the turns by x, y, z.
    if (typeof g?.x !== 'number') return
    is = 3
    // The axes are the device's own; the picture may lie across it.
    const angle = (screen.orientation?.angle ?? globalThis.orientation ?? 0) * Math.PI / 180, c = Math.round(Math.cos(angle)), s = Math.round(Math.sin(angle))
    const across = (x, y, z) => [x * c - y * s, x * s + y * c, z]
    const long = Math.hypot(g.x, g.y, g.z) || 1
    weight = across(sign * g.x / long, sign * g.y / long, sign * g.z / long)
    if (typeof a?.x === 'number') across(a.x, a.y, a.z).forEach((x, i) => { const by = -sign * x / 9.80665; if (Math.abs(by) > Math.abs(pushed[i])) pushed[i] = by })
    // Old ones say how long it was in seconds and not in thousandths.
    const time = (e.interval < 1 ? e.interval : e.interval / 1000) * Math.PI / 180
    if (typeof r?.alpha === 'number') across(...(apple ? [r.alpha, r.beta, r.gamma] : [r.beta, r.gamma, r.alpha])).forEach((x, i) => { turned[i] += x * time })
  }
  const listens = () => { since = performance.now(); window.addEventListener('devicemotion', heard, { signal }) }
  const ask = () => { if (wanted && is === 1) asks()().then(x => { if (x === 'granted') { is = 0; listens() } else is = 2 }, () => {}) }
  for (const what of ['touchend', 'click']) window.addEventListener(what, ask, { signal, capture: true })
  return {
    of: c => { canvas = c; document.body.append(probe); const old = () => { edges = undefined }; window.addEventListener('resize', old, { signal }); signal.addEventListener('abort', () => probe.remove()) },
    now: wants => {
      const dots = canvas.width / (canvas.clientWidth || 1)
      if (!edges) { const p = getComputedStyle(probe); edges = [p.paddingTop, p.paddingLeft, p.paddingBottom, p.paddingRight].map(x => parseFloat(x) || 0) }
      const begins = wants && !wanted
      if (!wants && wanted) { window.removeEventListener('devicemotion', heard); is = is === 2 ? 2 : 0 }
      wanted = wants
      // Who said yes once is not asked again, so it is tried without a touch first.
      if (begins) { if (!globalThis.DeviceMotionEvent) is = 2; else if (!asks()) listens(); else { is = is === 2 ? 2 : 1; ask() } }
      // A computer lets us listen, and nothing ever comes.
      if (wants && is === 0 && since && performance.now() - since > 1500) is = 2
      const all = [...edges.map(x => x * dots), mm / dots, wants ? is : 0, ...weight, ...turned, ...pushed, +fingers.matches]
      turned = [0, 0, 0]; pushed = [0, 0, 0]
      return all
    },
  }
}

/** Frames over which sound glides to nothing where there is no more of it, and comes back. */
const GLIDE = 128

/** The loudspeaker's end, on the browser's own sound thread: plays what it is handed, in order. Of voices and rooms it knows nothing. */
if (globalThis.registerProcessor) registerProcessor('duniya-out', class extends AudioWorkletProcessor {
  constructor() {
    super()
    // `parts`: left and right by turns, not played yet. `level`: 0 still to GLIDE as it is. `past`: what was played last, a ring.
    Object.assign(this, { parts: [], at: 0, level: 0, goes: false, rests: false, ends: false, begun: false, played: 0, missed: 0, ghost: 0, past: new Float32Array(4 * GLIDE), kept: 0, told: 0 })
    this.port.onmessage = ({ data }) => {
      if (data instanceof Float32Array) { this.parts.push(data); return }
      if (data === 'rest') this.rests = true
      if (data === 'go on') this.rests = false
      if (data === 'end') this.ends = true
      // What was handed over before a long stop is of a time that is past.
      if (data === 'afresh') { for (const p of this.parts) this.played += p.length / 2; this.played -= this.at; this.parts = []; this.at = 0; this.begun = false }
      this.tell()
    }
  }
  tell() { this.told = this.played; this.port.postMessage([this.played, this.missed, currentFrame, this.goes ? 1 : 0]) }
  process(_, [[left, right]]) {
    const was = this.goes
    for (let i = 0; i < left.length; i++) {
      const part = this.parts[0]
      if (this.goes && (!part || this.rests)) { this.goes = false; this.ghost = 0 }
      else if (!this.goes && this.level === 0 && part && !this.rests) this.goes = this.begun = true
      const { past, kept } = this, mask = past.length - 1
      let l = 0, r = 0
      if (this.goes) {
        l = past[kept & mask] = part[this.at * 2]; r = past[kept + 1 & mask] = part[this.at * 2 + 1]
        this.kept = kept + 2; this.played++
        if (++this.at * 2 >= part.length) { this.parts.shift(); this.at = 0 }
        if (this.level < GLIDE) this.level++
      } else {
        // The wave goes on as it came, turned about its last sample: neither where it is nor where it goes has a step.
        if (this.level > 0) {
          const back = kept - 4 - 2 * this.ghost++, on = side => Math.max(-1, Math.min(1, 2 * past[kept - 2 + side & mask] - past[back + side & mask]))
          l = on(0); r = on(1); this.level--
        }
        if (this.begun && !this.rests && !this.ends) this.missed++
      }
      const x = this.level / GLIDE, by = x * x * (3 - 2 * x)
      left[i] = l * by; right[i] = r * by
    }
    if (was !== this.goes || this.played - this.told >= 1024) this.tell()
    return true
  }
})

/** The page's end: opens the loudspeaker when it is first asked for, wakes it at a click or a key, lets it rest while the page is hidden. */
function soundOf(host) {
  let context, node, why = '', wanted = false, given = 0, ran = 0, heard = false, tried = -Infinity, told = [0, 0, 0, 0]
  const now = () => performance.now()
  const lose = text => { why = text; const c = context; context = node = undefined; heard = false; c?.close?.()?.catch?.(() => {}) }
  const open = async () => {
    tried = now(); why = ''
    // Chrome starts its sound service at the first context, and stops a picture for as long as half a second for it (Bones measured that).
    // Asked for the devices first it starts beside the pictures. Nobody reads the answer.
    await Promise.race([navigator.mediaDevices?.enumerateDevices?.().catch(() => {}), new Promise(r => setTimeout(r, 2000))])
    try {
      const mine = context = new AudioContext({ sampleRate: 48000 })
      mine.addEventListener('error', () => { if (context === mine) lose('the loudspeaker was lost') })
      await mine.audioWorklet.addModule(import.meta.url)
      if (context !== mine) return
      node = new AudioWorkletNode(mine, 'duniya-out', { numberOfInputs: 0, outputChannelCount: [2] })
      node.port.onmessage = ({ data }) => { told = data }
      node.addEventListener('processorerror', () => { if (context === mine) lose('the browser stopped its sound') })
      node.connect(mine.destination)
      told = [0, 0, 0, 0]; given = 0
      // Somebody may have clicked while it opened.
      if (navigator.userActivation?.hasBeenActive) wake()
    } catch (e) { lose(`this browser opens no loudspeaker: ${e.message}`) }
  }
  const wake = () => {
    if (!wanted || document.hidden) return
    if (why) { if (now() - tried > 10000) open().then(wake); return }
    if (context && context.state !== 'running') context.resume().catch(() => {})
  }
  for (const what of ['mousedown', 'pointerup', 'touchend', 'keydown']) window.addEventListener(what, wake, true)
  document.addEventListener('visibilitychange', () => {
    if (!node) return
    node.port.postMessage(document.hidden ? 'rest' : 'go on')
    if (document.hidden) setTimeout(() => { if (document.hidden) context?.suspend().catch(() => {}) }, 100)
    else { ran = now(); if (heard) context.resume().catch(() => {}) }
  })
  return {
    rest: () => node?.port.postMessage('rest'),
    calls: {
      duniya_host_sound_state: to => {
        if (!wanted) { wanted = true; open() }
        const t = now()
        if (node && context.state === 'running') { heard = true; ran = t }
        // It stood still for longer than a moment: a call came, or the system took it. What plays then begins from where the game is.
        if (heard && t - ran > 500) { heard = false; node.port.postMessage('afresh') }
        const [played, missed, frame, goes] = told, since = goes && node ? Math.max(0, Math.round(context.currentTime * context.sampleRate) - frame) : 0
        new Float64Array(host.program.memory.buffer, to >>> 0, 6).set([t, heard ? 1 : 0, given - Math.min(given, played + since), played, missed, context?.outputLatency || context?.baseLatency || 0])
      },
      duniya_host_sound_push: (at, n) => { if (!node) return; const part = new Float32Array(host.program.memory.buffer, at >>> 0, n >>> 0).slice(); given += n / 2; node.port.postMessage(part, [part.buffer]) },
      duniya_host_sound_why: (at, n) => { const words = new TextEncoder().encode(why).subarray(0, n >>> 0); host.bytes(at, n).set(words); return words.length },
      duniya_host_sound_close: () => { wanted = false; node?.port.postMessage('end'); const c = context; setTimeout(() => c?.close().catch(() => {}), 500) },
    },
  }
}

/** Gives what lies in a file one behind the other, [name, bytes]..., to `take`, each as soon as it is all there. */
function partsOf(parts, take) {
  let n = 0, from = 0
  return (bytes, there) => { for (; n < parts.length && from + parts[n][1] <= there; from += parts[n++][1]) take(parts[n][0], bytes.slice(from, from + parts[n][1])) }
}

/** Fetches the files that nothing waits for, one after another. One that does not come after three tries is done without. */
async function comeLater(later, sizes, take) {
  for (const [file, parts] of Object.entries(later)) {
    const came = partsOf(parts, take)
    for (let n = 1; n <= 3; n++) {
      try { await fetched([file], sizes, () => {}, { came }); break }
      catch (e) { if (n === 3) console.error(`The game goes on without sounds of its own. ${e.message}`); else await new Promise(r => setTimeout(r, 2000 * n)) }
    }
  }
}

const padNow = () => navigator.getGamepads?.().filter(p => p?.connected && p.mapping === 'standard').sort((a, b) => b.timestamp - a.timestamp)[0]
// Whose signs are on it: 1 letters with A below, 2 a cross and a circle, 3 letters with B below.
const make = p => /054c|dualsense|dualshock|playstation|sony/i.test(p.id) ? 2 : /057e|nintendo|switch|joy-con/i.test(p.id) ? 3 : /045e|xbox|xinput/i.test(p.id) ? 1 : 0
const finger = p => { const at = p.touches?.[0]?.position; return at ? [1, at[0], -at[1]] : [0, 0, 0] }
const numbers = p => [p.axes[0], -p.axes[1], p.axes[2], -p.axes[3], p.buttons[6]?.value ?? 0, p.buttons[7]?.value ?? 0, PAD.reduce((all, from, i) => all | (p.buttons[from]?.pressed ? 1 << i : 0), 0)]
// How each pad feels, for as long as it is said anew: the browser is asked again when it changed, or ten times a second, for a fifth of a second each. A page that hangs falls silent by itself.
const felt = new Map()
const feels = (place, heavy, light, left, right) => {
  const pad = place < 0 ? padNow() : navigator.getGamepads?.()[place], by = pad?.vibrationActuator
  if (!by?.playEffect || !document.hasFocus()) return
  const was = felt.get(pad.index), t = performance.now(), now = [heavy, light, left, right], still = !now.some(x => x > 0)
  if (still) { if (was) { felt.delete(pad.index); (by.reset?.() ?? by.playEffect('dual-rumble', { duration: 0, strongMagnitude: 0, weakMagnitude: 0 })).catch(() => {}) } return }
  if (was && t - was.t < 100 && (t - was.t < 30 || !now.some((x, i) => Math.abs(x - was.now[i]) > 0.02))) return
  felt.set(pad.index, { t, now })
  const triggers = (left > 0 || right > 0) && by.effects?.includes('trigger-rumble')
  by.playEffect(triggers ? 'trigger-rumble' : 'dual-rumble', { duration: 200, strongMagnitude: heavy, weakMagnitude: light, ...(triggers && { leftTrigger: left, rightTrigger: right }) }).catch(() => {})
}
/** How strongly the player wants a pad to shake, the one thing that a page keeps for the next visit: a number that they chose themselves, in this browser and for this game. A browser that keeps nothing begins at 100. */
const hand = {
  key: () => `duniya hand ${location.pathname}`,
  keep: line => { try { localStorage.setItem(hand.key(), line.trim()) } catch {} },
  words: () => { try { const n = /^feels (\d{1,3})$/.exec(localStorage.getItem(hand.key()) ?? '')?.[1]; return n && +n <= 100 ? ` feels=${+n}` : '' } catch { return '' } },
}
const pads = (host, begins) => ({
  duniya_host_feels: feels,
  duniya_host_pad_at: (place, to) => {
    const p = document.hasFocus() && navigator.getGamepads?.()[place]
    if (!p?.connected || p.mapping !== 'standard') return 0
    const all = numbers(p)
    if (all[6]) begins()
    const kind = [...p.id].reduce((all, c) => Math.imul(all, 31) + c.codePointAt(0) >>> 0, 7)
    new Float64Array(host.program.memory.buffer, to >>> 0, 12).set([...all, kind, ...finger(p), make(p)])
    return 1
  },
  duniya_host_pad: to => {
    const p = document.hasFocus() && padNow()
    if (!p) return 0
    const all = numbers(p)
    if (all[6]) begins()
    new Float64Array(host.program.memory.buffer, to >>> 0, 12).set([...all, 0, ...finger(p), make(p)])
    return 1
  },
  duniya_host_shake: (strongMagnitude, weakMagnitude, seconds, place) => {
    const by = (place < 0 ? padNow() : navigator.getGamepads?.()[place])?.vibrationActuator
    by?.playEffect?.('dual-rumble', { duration: seconds * 1000, strongMagnitude, weakMagnitude }).catch(() => {})
    return by?.playEffect ? 1 : 0
  },
})

/**
 * Plays. `Host` is bgpu.js's, `module` the name of the program, `packs` its files as {name on the server: name for the program}, or where
 * several lie in one, [name, bytes] of each in their order; `later` those of the second kind that are fetched when the first picture is there; `sizes` the bytes of all. `words` are what a terminal would give the program. Answers what became of it.
 */
export async function play({ Host, module, packs, later = {}, sizes, words = '', parent = document.body }) {
  const line = parent.querySelector('#says')
  // What the page is doing, for the style of the game's own front: `loading`, `ready` when the first picture is there, `playing` from the first
  // click, key or button on, `over`. `--loaded` goes from 0 to 1 meanwhile.
  const now = what => { parent.dataset.now = what }, begins = () => { if (parent.dataset.now === 'ready') now('playing') }, waits = () => ['loading', 'ready'].includes(parent.dataset.now)
  const say = (text, stays = false) => { if (line.textContent === text) return; line.textContent = text; line.hidden = !text; line.classList.toggle('stays', stays) }
  const done = { code: null, said: [], kept: new Map(), given: new Map(), wrong: 0, why: '' }
  let sound
  // A file for whoever plays, which only they can send on: nothing of it leaves the page by itself.
  const linked = (name, bytes) => Object.assign(document.createElement('a'), { href: URL.createObjectURL(new Blob([bytes])), download: name, textContent: 'Save what happened' })
  const over = why => {
    sound?.rest(); done.why ||= why; now('over'); say(done.why, true)
    if (!line.querySelector('a')) for (const [name, { bytes, now }] of done.given) if (!now) line.append(' ', linked(name, bytes), ' It has everything you pressed and typed in the last minutes, names and messages too.')
  }
  try {
    const lacks = await missing()
    if (lacks) throw new Missing(lacks)
    const files = await fetched([module, ...Object.keys(packs)], sizes, say, { module, loaded: k => parent.style.setProperty('--loaded', k.toFixed(3)) })
    say('Starting')
    const host = new Host(), given = []
    const give = (name, bytes) => { given.push([new TextEncoder().encode(name), bytes]) }
    for (const [from, name] of Object.entries(packs)) if (typeof name === 'string') give(name, files.get(from)); else partsOf(name, give)(files.get(from), sizes[from])
    given.push([new TextEncoder().encode('words'), new TextEncoder().encode(words + hand.words())])
    // bgpu.js wraps what waits; the device is wanted bare, to be wrapped with a watch on it.
    const device = host.imports(f => f).bgpu_web_device, theirs = host.imports()
    const making = new Set()
    let lost, rest = '', frame = 0, shown = false
    // A hidden tab gets no more frames. Wake the game now if it is waiting, or when the chip lets it ask for a frame.
    let next, away = false, leaving = false
    const leaves = () => { const was = leaving; leaving = false; return was }
    const hides = () => { if (away) return; away = leaving = true; next?.() }
    document.addEventListener('visibilitychange', () => { if (document.hidden) hides(); else away = false })
    window.addEventListener('pagehide', hides)
    window.addEventListener('pageshow', () => { if (!document.hidden) away = false })
    const first = () => {
      shown = true; say(''); now('ready')
      comeLater(later, sizes, give)
    }
    sound = soundOf(host)
    const wrong = text => { done.wrong++; console.error(text) }
    const watched = device => {
      device.addEventListener('uncapturederror', e => wrong(e.error.message))
      device.lost.then(({ reason, message }) => { if (reason !== 'destroyed') { lost = true; over(`The graphics chip was taken away from this page${message ? ` (${message})` : ''}. Load the page again.`) } })
    }
    const env = {
      ...theirs, ...canvasOf(host, parent, begins, waits, leaves), ...pads(host, begins), ...sound.calls,
      // bgpu.js keeps an error of the chip to itself and does not hear that the chip is gone.
      bgpu_web_device: new WebAssembly.Suspending(async (...a) => { const id = await device(...a); if (id) watched(host.things[id]); return id }),
      // A frame that was shown is never let go of by bgpu 0.1.3: the next one's coming lets go of it, or the page grows with every picture.
      // It waits for what is still being made first: after a wait the canvas's picture would be gone.
      bgpu_web_frame: new WebAssembly.Suspending(surface => {
        const take = () => { if (frame) theirs.bgpu_web_drop(frame); return frame = theirs.bgpu_web_frame(surface) }
        return making.size ? Promise.all(making).then(take) : take()
      }),
      // Pipelines are made side by side and not one after another. The number is there at once, and whatever is recorded waits for them.
      bgpu_web_make: (device, kind, at, n) => {
        const how = MADE_BESIDE[kind]
        if (!how) return theirs.bgpu_web_make(device, kind, at, n)
        const id = host.keep({}), mine = host.things[id]
        const made = host.things[device][how](host.json(at, n)).then(x => { if (host.things[id] === mine) host.things[id] = x }, e => wrong(e.message)).then(() => { making.delete(made) })
        making.add(made)
        return id
      },
      bgpu_web_record: new WebAssembly.Suspending((...a) => (making.size ? Promise.all(making).then(() => theirs.bgpu_web_record(...a)) : theirs.bgpu_web_record(...a))),
      bgpu_web_drop: id => { if (id === frame) frame = 0; theirs.bgpu_web_drop(id) },
      bgpu_web_next_frame: new WebAssembly.Suspending(() => new Promise(r => {
        if (leaving && !lost) { r(); return }
        next = () => { if (!lost) r() }
        requestAnimationFrame(() => { if (lost) return; if (!shown) first(); r() })
      })),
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
      duniya_page_give: (name, n, at, m, now) => {
        const called = host.text(name, n), bytes = host.bytes(at, m).slice()
        done.given.set(called, { bytes, now: !!now })
        if (now) { const a = linked(called, bytes); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 60000) }
      },
      duniya_page_keep: (name, n, at, m) => { const called = host.text(name, n), bytes = host.bytes(at, m).slice(); done.kept.set(called, bytes); if (called === 'hand.txt') hand.keep(new TextDecoder().decode(bytes)) },
      // What a player set for themselves, in this browser's own drawer for this address. A browser that is told to keep nothing throws instead.
      duniya_page_stored: (name, n, to, most) => {
        try {
          const text = localStorage.getItem(host.text(name, n))
          if (text === null) return -1
          const bytes = new TextEncoder().encode(text)
          if (bytes.length <= most) host.bytes(to, bytes.length).set(bytes)
          return bytes.length
        } catch { return -2 }
      },
      duniya_page_store: (name, n, at, m) => { try { localStorage.setItem(host.text(name, n), host.text(at, m)); return 1 } catch { return 0 } },
    }
    const instance = await WebAssembly.instantiate(files.compiled, { env })
    files.clear(); files.compiled = null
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
