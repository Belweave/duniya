/// The exhibits. Each works on the one world behind the page, and each computes what it shows.
import { asGuide, asHelp, asTool, read } from "./define"
import type { Eye } from "./gl"
import { names } from "./figure"
import { FALL_TICKS } from "./scene"
import { DRIFTERS, FLOAT_AT, oD, oW, PEOPLE, PUSH, stride } from "./sim"
import type { World } from "./world"

declare const HASHES: string[]
const $ = <T extends HTMLElement = HTMLElement>(q: string, root: ParentNode = document) => root.querySelector<T>(q)!
const n = (v: number) => Math.round(v).toLocaleString("en-US")
/// Which parts of the page are in the window. Told by the browser, so that no frame has to ask.
const inView = new Set<Element>()
const eyes = new IntersectionObserver(es => { for (const e of es) e.isIntersecting ? inView.add(e.target) : inView.delete(e.target) })
const seen = (el: Element) => inView.has(el)

const folk = new Set(names.map(n => `garden/${n}`))
export function exhibits(w: World) {
  for (const e of document.querySelectorAll("section, .seen canvas")) eyes.observe(e)
  bar(w); tape(w); swap(w); look(w); define(w); bits(w); kind(w); drive()
}

function bar(w: World) {
  const tick = $("#bar-tick"), hash = $("#bar-hash"), play = $<HTMLButtonElement>("#play"), reel = $<HTMLInputElement>("#reel")
  let last = 0
  const paint = (_?: World, now = performance.now()) => {
    if (now - last < 66 && w.playing && last) return
    last = now; tick.textContent = n(w.tick); hash.textContent = w.tape.hash()
    if (document.activeElement !== reel || !reel.matches(":active")) reel.value = String(Math.min(10000, w.tick))
    reel.style.setProperty("--at", Math.min(100, w.tick / 100) + "%")
    reel.setAttribute("aria-valuetext", `tick ${n(w.tick)}`)
  }
  const label = () => { play.setAttribute("aria-label", w.playing ? "Pause the world" : "Let the world run"); play.dataset.on = w.playing ? "1" : "" }
  play.onclick = () => { w.playing = !w.playing; label(); paint() }
  reel.oninput = () => { const max = document.documentElement.scrollHeight - innerHeight; w.extra = 0; scrollTo({ top: Number(reel.value) / 10000 * max, behavior: "instant" as ScrollBehavior }) }
  label(); w.listeners.add(paint); paint()
}

function tape(w: World) {
  const root = $("#tape"), log = $("ol", root), first = new Map<number, string>(), clock = $(".clock", root)
  const note = (did: string) => {
    const t = w.tick, h = w.tape.hash(), was = first.get(t); if (!was) first.set(t, h)
    const li = document.createElement("li"), same = was === h
    li.innerHTML = `<span>${did}</span><b>tick ${n(t)}</b><code>${h}</code><i>${was ? same ? "same as first" : "a new future" : "first time here"}</i>`
    if (was) li.className = same ? "same" : "new"
    first.set(t, h); log.prepend(li); while (log.children.length > 4) log.lastChild!.remove()
  }
  const hold = () => { if (w.playing) $<HTMLButtonElement>("#play").click() }
  let mark = -1
  $("[data-do=push]", root).onclick = () => {
    hold(); mark = w.tick
    note("before")
    w.edited(); w.tape.edit(...Array.from({ length: DRIFTERS }, (_, i) => { const o = oD + i * stride.D, s = w.tape.state, a = i * 7 % DRIFTERS; return { tick: w.tick, kind: "push" as const, thing: i, x: (s[o]! - 7) * 2.2 + (a - 4) * .7, y: 6 + a * .5, z: (s[o + 2]! - 7) * 2.2 + (4 - a) * .6 } }))
    for (const k of first.keys()) if (k > w.tick) first.delete(k)
    w.run(90, () => note("pushed, then 90 ticks")); arm()
  }
  const back = $<HTMLButtonElement>("[data-do=back]", root), on = $<HTMLButtonElement>("[data-do=on]", root)
  const arm = () => { back.disabled = on.disabled = mark < 0 }
  back.onclick = () => { hold(); w.slide(mark, () => note("rewound")) }
  on.onclick = () => { hold(); w.slide(mark, () => w.run(90, () => note("90 ticks again"))) }
  arm()
  w.listeners.add(() => { if (seen(root)) clock.textContent = n(w.tick) })
}

function swap(w: World) {
  const root = $("#swap"), box = $<HTMLTextAreaElement>("textarea", root), say = $(".receipt", root), go = $<HTMLButtonElement>("[data-do=swap]", root)
  const num = (name: string) => { const m = box.value.match(new RegExp(`^\\s*(?:pub\\s+)?const\\s+${name}\\s*:\\s*f32\\s*=\\s*(-?\\d+(?:\\.\\d+)?)\\s*$`, "m")); return m ? Number(m[1]) : NaN }
  const run = () => {
    const f = num("FLOAT_AT"), p = num("PUSH"), bad = Number.isNaN(f) ? "FLOAT_AT" : Number.isNaN(p) ? "PUSH" : ""
    if (bad) { say.className = "receipt refused"; say.textContent = `Refused: ${bad} is not a number I can read. Nothing was changed, and the old code still runs.`; return }
    if (Math.abs(f) > 12 || Math.abs(p) > 20) { say.className = "receipt refused"; say.textContent = "Refused: this small garden takes FLOAT_AT up to 12 and PUSH up to 20. The old code still runs."; return }
    const at = w.tick + FALL_TICKS, had = w.tape.state[FLOAT_AT]!, hadP = w.tape.state[PUSH]!
    w.edited(); w.tape.edit({ tick: at, kind: "swap", floatAt: f, push: p })
    if (!w.playing) w.run(300)
    say.className = "receipt"
    const what = [had !== f && `FLOAT_AT ${had} → ${f}`, hadP !== p && `PUSH ${hadP} → ${p}`].filter(Boolean).join(", ") || "the same numbers"
    say.textContent = `New rule from tick ${n(at)}: ${what}. The world was not restarted: ${DRIFTERS} loose things and ${PEOPLE} people went on from where they were.`
  }
  go.onclick = run
  box.onkeydown = e => { if ((e.metaKey || e.ctrlKey) && e.key === "Enter") { e.preventDefault(); run() } }
  for (const b of root.querySelectorAll<HTMLButtonElement>("[data-set]")) b.onclick = () => {
    const [k, v] = b.dataset.set!.split("=") as [string, string]
    box.value = box.value.replace(new RegExp(`(const ${k}: f32 = ).*`), `$1${v}`); run()
  }
}

function look(w: World) {
  const root = $("#look"), canvas = $<HTMLCanvasElement>("canvas", root), rows = $("tbody", root), miss = $(".missed", root), ctx = canvas.getContext("2d")!
  const W = canvas.width, H = canvas.height
  let yaw = .5, pitch = .3, picked = "", dirty = true, last = 0, shot: ReturnType<World["look"]> = null
  const image = ctx.createImageData(W, H)
  const eye = (): Eye => {
    const s = w.tape.state, x = s[oW]!, y = s[oW + 1]! + 1.6, z = s[oW + 2]!, d = 11
    return { eye: [x + d * Math.sin(yaw) * Math.cos(pitch), y + d * Math.sin(pitch), z + d * Math.cos(yaw) * Math.cos(pitch)], at: [x, y, z], fov: .85 }
  }
  const paint = () => {
    if (!shot) return
    const want = picked ? shot.things.indexOf(picked) : 0, d = image.data
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const a = ((H - 1 - y) * W + x) * 4, b = (y * W + x) * 4, bg = shot.col[a + 3] === 0, id = shot.id[a + 3]!
      let r = bg ? 200 : shot.col[a]!, g = bg ? 226 : shot.col[a + 1]!, l = bg ? 222 : shot.col[a + 2]!
      if (want) { if (id === want) { r = Math.min(255, r + 60) } else { const q = (r + g + l) / 3 * .35 + 20; r = q; g = q; l = q * 1.7 } }
      d[b] = r; d[b + 1] = g; d[b + 2] = l; d[b + 3] = 255
    }
    ctx.putImageData(image, 0, 0)
  }
  const take = () => {
    shot = w.look(eye(), W, H); if (!shot) return
    const count = new Map<number, number>(); let sky = 0
    for (let i = 3; i < shot.id.length; i += 4) { const t = shot.id[i]!; if (shot.col[i] === 0) sky++; else if (t) count.set(t, (count.get(t) ?? 0) + 1) }
    const all = W * H, top = [...count].sort((a, b) => b[1] - a[1])
    // the people and the loose things are what an agent asks about; the ground is always there
    const live = (t: number) => folk.has(shot!.things[t]!) || /crate|ball|drop|kite-\d|bird$/.test(shot!.things[t]!)
    const show = [...top.filter(([t]) => live(t)).slice(0, 5), ...top.filter(([t]) => !live(t)).slice(0, 3)].sort((a, b) => b[1] - a[1])
    rows.innerHTML = show.map(([t, c]) => { const name = shot!.things[t]!; return `<tr${name === picked ? ' class="on"' : ""}><td><button type="button" data-t="${name}" aria-pressed="${name === picked}">${name}</button></td><td>${n(c)}</td><td>${(c / all * 100).toFixed(1)}%</td></tr>` }).join("")
    const not = shot.things.filter((_, i) => i && live(i) && !count.has(i)).map(t => t.replace("garden/", ""))
    miss.textContent = `${n(all)} dots, ${n(all - sky)} on something. ${not.length ? `Not in the picture: ${not.slice(0, 6).join(", ")}${not.length > 6 ? ` and ${not.length - 6} more` : ""}.` : "Every person and loose thing is in the picture."}`
    paint()
  }
  rows.onclick = e => { const b = (e.target as HTMLElement).closest<HTMLElement>("[data-t]"); if (b) { picked = picked === b.dataset.t ? "" : b.dataset.t!; take(); rows.querySelector<HTMLElement>(`[data-t="${b.dataset.t}"]`)?.focus() } }
  let held: [number, number] | null = null
  canvas.onpointerdown = e => { held = [e.clientX, e.clientY]; canvas.setPointerCapture(e.pointerId) }
  canvas.onpointermove = e => { if (!held) return; yaw -= (e.clientX - held[0]) * .009; pitch = Math.min(1.35, Math.max(.08, pitch + (e.clientY - held[1]) * .006)); held = [e.clientX, e.clientY]; dirty = true }
  canvas.onpointerup = canvas.onpointercancel = () => { held = null }
  canvas.onkeydown = e => {
    const d = { ArrowLeft: [-.15, 0], ArrowRight: [.15, 0], ArrowUp: [0, .1], ArrowDown: [0, -.1] }[e.key]; if (!d) return
    e.preventDefault(); yaw += d[0]!; pitch = Math.min(1.35, Math.max(.08, pitch + d[1]!)); dirty = true
  }
  let at = -1
  w.each.add(t => {
    // looked at four times a second, and at once when the reader turns it
    if (seen(canvas) && !rows.matches(":hover") && (dirty ? t - last > 40 : t - last > 250 && w.tick !== at)) { last = t; at = w.tick; dirty = false; if (!rows.contains(document.activeElement)) take() }
  })
}

function define(w: World) {
  const root = $("#define"), box = $<HTMLTextAreaElement>("textarea", root), outs = root.querySelectorAll<HTMLElement>("[data-out]"), err = $(".receipt", root)
  let was: string[] = []
  const make = () => {
    const c = read(box.value)
    if (typeof c === "string") { err.className = "receipt refused"; err.textContent = `It would not build: ${c}. All three still say what they said.`; return }
    err.className = "receipt"; err.textContent = "Change a word or add an argument. All three follow."
    const now = [asHelp(c), asTool(c), asGuide(c)]
    outs.forEach((o, i) => {
      const old = new Set((was[i] ?? now[i]!).split("\n")); o.textContent = ""
      for (const line of now[i]!.split("\n")) { const s = document.createElement("span"); s.textContent = line + "\n"; if (!old.has(line)) s.className = "fresh"; o.append(s) }
    })
    was = now
  }
  box.oninput = make; make()
  const add = $<HTMLButtonElement>("[data-do=add]", root)
  add.onclick = () => {
    if (/\bspin\b/.test(box.value)) box.value = box.value.replace(/\n    \/\/\/ Turn it as well\.[^\n]*\n[^\n]*/, "")
    else box.value = box.value.replace(/\n\}\s*$/, "\n    /// Turn it as well.\n    spin: f32 = 0.0,\n}")
    make(); add.textContent = /\bspin\b/.test(box.value) ? "Take it out again" : "Add an argument"
  }
  void w
}

/// A hundred hashes, woven: each knot's shape and colour are read from one hash.
function weave(c: HTMLCanvasElement, hashes: (string | undefined)[], against?: string[], from = 0) {
  const g = c.getContext("2d")!, k = c.width / 10, ink = ["#ffb627", "#c20f28", "#17a398", "#fbe9cd", "#f3909c", "#f0603f"]
  if (!from) { g.fillStyle = "#101744"; g.fillRect(0, 0, c.width, c.height) }
  hashes.forEach((h, i) => {
    if (!h || i < from) return
    const x = (i % 10 + .5) * k, y = (Math.floor(i / 10) + .5) * k, d = [...h].map(v => parseInt(v, 16)), wrong = against && against[i] !== h
    g.save(); g.translate(x, y); g.fillStyle = wrong ? "#3a0610" : ["#17205c", "#0f3f52", "#5a0d22", "#24409f"][d[0]! & 3]!; g.fillRect(-k / 2 + 1, -k / 2 + 1, k - 2, k - 2)
    const star = (r: number, turn: number, col: string) => { g.fillStyle = col; for (let t = 0; t < 2; t++) { g.save(); g.rotate(turn + t * Math.PI / 4); g.fillRect(-r, -r, r * 2, r * 2); g.restore() } }
    star(k * (.24 + (d[1]! & 3) * .025), 0, ink[d[2]! % 6]!); star(k * (.13 + (d[3]! & 3) * .02), (d[4]! & 1) * Math.PI / 8, ink[(d[2]! + 1 + d[5]! % 5) % 6]!); star(k * .055, 0, ink[(d[6]!) % 6]!)
    for (let q = 0; q < 4; q++) { g.rotate(Math.PI / 2); g.fillStyle = ink[d[7 + (d[8]! & 1) * (q & 1)]! % 6]!; const e = k * (.05 + (d[9]! & 3) * .02); g.fillRect(k * .5 - 1 - e, k * .5 - 1 - e, e, e) }
    g.restore()
  })
}

function bits(w: World) {
  const root = $("#bits"), [ours, yours] = root.querySelectorAll("canvas"), say = $(".receipt", root), h1 = $("[data-h=ours]", root), h2 = $("[data-h=yours]", root)
  weave(ours!, HASHES); weave(yours!, []); h1.textContent = HASHES[99]!
  let worker: Worker | null = null, step: () => void = () => {}
  const run = (flip: number) => {
    worker?.terminate(); worker = new Worker("./twin.js", { type: "module" })
    const got: string[] = []; say.className = "receipt"; h2.textContent = "…"
    const paced = matchMedia("(prefers-reduced-motion: reduce)").matches ? 100 : 2; let shown = 0, ms = 0
    worker.onmessage = (e: MessageEvent<{ i: number; hash: string; ms: number }>) => { got[e.data.i] = e.data.hash; ms = e.data.ms }
    w.each.delete(step)
    step = () => {
      if (shown >= got.length) return
      const old = shown; shown = Math.min(got.length, shown + paced); weave(yours!, got.slice(0, shown), HASHES, old); h2.textContent = got[shown - 1] ?? "…"
      if (shown < 100) return
      w.each.delete(step)
      const bad = got.findIndex((h, i) => h !== HASHES[i])
      if (bad < 0) say.innerHTML = `<b>100 of 100 hashes are the same.</b> Your machine took ${ms.toFixed(0)} ms for 10,000 ticks.`
      else { say.className = "receipt refused"; say.innerHTML = `<b>They part at tick ${n((bad + 1) * 100)}.</b> ${flip ? `One bit of one crate was flipped just before. Of the ${100 - bad} hashes from there on, ${got.filter((h, i) => i >= bad && h === HASHES[i]).length || "none"} match.` : "That should not happen. Please tell us which browser this is."}` }
    }
    worker.postMessage({ flip }); w.each.add(step)
  }
  $("[data-do=again]", root).onclick = () => run(0); $("[data-do=flip]", root).onclick = () => run(4950)
  new IntersectionObserver((e, o) => { if (e.some(x => x.isIntersecting)) { o.disconnect(); run(0) } }, { threshold: .3 }).observe(yours!)
}

/// The aim, shown on the page's own garden: the camera behind you, then the scene's, then behind you again, with no cut.
function kind(w: World) {
  const root = $("#kind"), go = $<HTMLButtonElement>("[data-do=scene]", root), say = $(".receipt", root), html = document.documentElement
  let timer: ReturnType<typeof setTimeout>
  const mode = (scene: boolean) => {
    w.view = scene ? "scene" : "play"; html.classList.toggle("scene", scene); w.wake()
    go.textContent = scene ? "Give me back the stick" : "Let the scene take over"
    say.textContent = scene ? "The scene has the camera. The world has not stopped." : "You have the camera. It walks behind the traveller."
    clearTimeout(timer); if (scene) timer = setTimeout(() => mode(false), 7000)
  }
  go.onclick = () => { if (!w.playing) $<HTMLButtonElement>("#play").click(); mode(w.view !== "scene") }
  new IntersectionObserver(es => { const on = es.some(e => e.isIntersecting); clearTimeout(timer); if (on) mode(false); else { w.view = null; html.classList.remove("scene") } }, { rootMargin: "-45% 0px -45% 0px" }).observe(root)
}

function drive() {
  const root = $("#drive"), tabs = [...root.querySelectorAll<HTMLButtonElement>("[role=tab]")], panes = [...root.querySelectorAll<HTMLElement>("[role=tabpanel]")]
  const pick = (i: number, focus = false) => { tabs.forEach((t, k) => { t.setAttribute("aria-selected", String(k === i)); t.tabIndex = k === i ? 0 : -1 }); panes.forEach((p, k) => { p.hidden = k !== i }); if (focus) tabs[i]!.focus() }
  tabs.forEach((t, i) => { t.onclick = () => pick(i); t.onkeydown = e => { const d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); pick((i + d + tabs.length) % tabs.length, true) } } })
  pick(0)
}
