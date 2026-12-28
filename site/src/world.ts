/// Holds the page's world: which tick it is at, what the camera sees, and the sky over the page.
/// There is one animation loop for the whole page, here. It reads no layout: sizes are measured when they change.
/// The world is always stepped a sixtieth at a time, whatever the display does. Only the drawing varies.
import { Batch, LIGHTS, Painter, type Eye } from "./gl"
import { glows } from "./city"
import { Feel, Spring } from "./feel"
import { FALL_TICKS, move, project, sky, still, things, type Drip } from "./scene"
import { DIYAS, HX, HZ, LAMPS, oD, oL, oW, oY, stride, TICK } from "./sim"
import { Tape } from "./tape"

export const LAST = 10000
type Shot = { at: [number, number, number]; yaw: number; pitch: number; span: number; y: number; py?: number; pspan?: number }
/// One per section. `span` is how many metres fit in the height of the window; `y` lifts the picture. Where the
/// garden stands across the window is worked out from the room its section's words leave (`measure`).
const shots: Record<string, Shot> = {
  top: { at: [0, 0, 0], yaw: .785, pitch: .46, span: 34, y: -.24, py: -.12, pspan: 44.5 },
  tape: { at: [2, 1, 2], yaw: .95, pitch: .5, span: 29, y: 0, py: .46 },
  swap: { at: [6.6, 2.2, 6.6], yaw: .16, pitch: .3, span: 15, y: -.1, py: .46, pspan: 20 },
  look: { at: [0, 0, 0], yaw: .4, pitch: .62, span: 33, y: 0, py: .46 },
  define: { at: [-2, 2, 2], yaw: 1.25, pitch: .36, span: 25, y: -.08, py: .5 },
  bits: { at: [0, 0, 0], yaw: .785, pitch: 1.2, span: 38, y: 0, py: .46 },
  kind: { at: [0, 0, 0], yaw: .785, pitch: .3, span: 20, y: 0 },
  drive: { at: [-3, 1, -3], yaw: .62, pitch: .4, span: 40, y: -.1, py: .5 },
  made: { at: [0, 1, 0], yaw: .785, pitch: .3, span: 40, y: -1.3, py: -1.05, pspan: 44 },
  today: { at: [0, 2, 0], yaw: .785, pitch: .26, span: 28, y: -.12, py: .5 },
  name: { at: [0, 1, 0], yaw: .785, pitch: .34, span: 33, y: -.92, py: -.5, pspan: 40 },
  end: { at: [0, 1.4, 0], yaw: .785, pitch: .34, span: 27, y: -.06, py: .42, pspan: 34 },
}
const FOV = .36
const calm = matchMedia("(prefers-reduced-motion: reduce)")
/// From the full picture down. Resolution goes first, then the soft shade where things meet, then how often the shadow is drawn. The last is a still picture.
const LADDER: [scale: number, shadowEvery: number, shade: number][] = [[2, 1, .8], [1.6, 1, .8], [1.3, 1, .8], [1.15, 1, .8], [1, 1, .8], [.9, 2, 0], [.78, 2, 0], [.62, 2, 0], [.48, 3, 0]]

export class World {
  tape = new Tape()
  painter: Painter | null = null
  playing = !calm.matches
  extra = 0
  /// The drop that carries a new rule in. It is read from the tape, so it falls again when the tape comes past it again.
  get drip(): Drip { const t = this.tick + FALL_TICKS; for (let i = this.tape.edits.length - 1; i >= 0; i--) { const e = this.tape.edits[i]!; if (e.kind === "swap" && e.tick <= t) return t - e.tick < 400 ? { tick: e.tick - FALL_TICKS } : null } return null }
  /// Set by the section on play and scenes: the camera then follows the traveller.
  view: "play" | "scene" | null = null
  rung = 0
  /// A camera and an hour set by hand, for taking pictures of the page.
  film: { eye: Eye; day?: number } | null = null
  private batch = new Batch()
  private lamps = new Float32Array(LIGHTS * 4)
  private shown = 0; private lastY = -1; private W = 1; private H = 1; private room = 1; private phone = false
  private keys: { y: number; cam: number[]; id: string }[] = []
  /// What stands on the sky's own colour: on a phone the words' panels, everywhere the page itself.
  private panels: { el: HTMLElement; top: number; end: number; css: string }[] = []
  private cam: number[] = []; private speed: number[] = []
  /// Springs for the eye and the hand. They read the world and never write to it.
  feel = new Feel()
  private pointer: { x: number; y: number; moved: boolean; mouse: boolean } | null = null
  private drag: { x: number; y: number; far: number; id: number } | null = null; private turnX = new Spring(6, .72); private turnY = new Spring(6, .8); private leanX = new Spring(4); private leanY = new Spring(4)
  private eye: Eye | null = null; private lost = 0; private inSight = true
  private last = 0; private n = 0; private times: number[] = []; private since = 0; private climbs = 0
  private css = ""; private dirty = true; private warm = false
  private job: { to: number; from: number; at: number; len: number; then?: () => void } | null = null
  listeners = new Set<(w: World, now: number) => void>()
  /// Work of the exhibits that wants a frame of its own. Run after the world is drawn.
  each = new Set<(now: number) => void>()

  constructor(private canvas: HTMLCanvasElement) {
    try { this.painter = new Painter(canvas); this.painter.still(still) } catch (e) { this.giveUp() }
    // the graphics chip can be taken away (a laptop that changes chips, a phone that is short of memory). Wait for it, and go on
    canvas.addEventListener("webglcontextlost", e => { e.preventDefault(); if (!this.painter) return; this.painter = null; this.lost = window.setTimeout(() => { this.lost = 0; this.giveUp() }, 5000) })
    canvas.addEventListener("webglcontextrestored", () => { if (!this.lost) return; clearTimeout(this.lost); this.lost = 0; try { this.painter = new Painter(canvas); this.painter.still(still); this.drawn = 0; this.dirty = true } catch { this.giveUp() } })
    new IntersectionObserver(e => { this.inSight = e[e.length - 1]!.isIntersecting; this.dirty = true }).observe(canvas)
    this.hands()
    while (this.rung + 1 < LADDER.length && LADDER[this.rung]![0] > Math.max(1.3, devicePixelRatio)) this.rung++
    this.top = this.rung
    let wait = 0
    const later = () => { cancelAnimationFrame(wait); wait = requestAnimationFrame(() => this.measure()) }
    addEventListener("resize", later); new ResizeObserver(later).observe(document.body); document.fonts?.ready.then(later)
    this.measure()
    this.shown = scrollY / this.room * LAST
    this.tape.to(this.shown)
    const loop = (t: number) => { requestAnimationFrame(loop); if (!document.hidden) this.frame(t); else this.last = 0 }
    requestAnimationFrame(loop)
  }
  private top = 0
  private giveUp() { this.painter?.gl.getExtension("WEBGL_lose_context")?.loseContext(); this.painter = null; this.playing = false; this.view = null; document.documentElement.classList.add("no-world")
    // the gaps kept for the garden close only while the reader is at the top, so the page never moves under them
    const close = () => { if (scrollY > innerHeight * .4) return; document.documentElement.classList.add("tight"); removeEventListener("scroll", close) }
    addEventListener("scroll", close, { passive: true }); close()
  }

  measure() {
    const W = this.W = innerWidth, H = this.H = this.canvas.clientHeight || innerHeight, view = innerHeight
    this.phone = W < 860; this.room = Math.max(1, document.documentElement.scrollHeight - view)
    this.keys = [...document.querySelectorAll<HTMLElement>("[data-shot]")].map(e => {
      const id = e.dataset.shot!, s = shots[id]!, words = e.querySelector<HTMLElement>("[data-words]") ?? e
      const c = Math.cos(s.yaw), n = Math.sin(s.yaw), across = [[-13, -13], [-13, 13], [13, -13], [13, 13]].map(([x, z]) => (x! - s.at[0]) * c - (z! - s.at[2]) * n)
      let span = this.phone ? s.pspan ?? s.span * 1.15 : s.span, cx = W / 2
      const side = this.phone && W > H && id === "top" // a phone on its side: the name on the left, the city on the right
      if (side) { cx = W * .76; span = 38 }
      else if (this.phone) span = Math.max(span, 36 * H / W * (s.span < 20 ? .5 : 1))
      else if (id === "drive") { const free = words.getBoundingClientRect().left - W * .018; span = Math.max(36, 37 * H / (free * 1.12)); cx = free - 18 * H / span } // all of the city, in the room beside the panel
      else if (id !== "name" && id !== "kind" && id !== "made") {
        const box = words.getBoundingClientRect(), gap = W * .018, near = 1.05
        if (box.left < W * .3) { // words on the left: the garden's left corner stands clear of them
          const tip = -Math.min(...across) * near, free = W * .84 - box.right - gap
          span = Math.max(span, tip * H / free); cx = box.right + gap + tip * H / span
        } else { const tip = Math.max(...across) * near, free = box.left - gap - W * .1; span = Math.max(span, tip * H / free); cx = box.left - gap - tip * H / span }
      }
      // the last letter of the name may lean on the roofs, but it is never lost behind them
      if (id === "top" && !this.phone) cx = Math.max(cx, e.querySelector("h1")!.getBoundingClientRect().right + 12.8 * H / span)
      return { id, y: e.offsetTop + e.offsetHeight / 2 - view / 2, cam: [...s.at, s.yaw, s.pitch, span, cx / W * 2 - 1, this.phone && !side ? s.py ?? .45 : s.y, FOV, 2] }
    })
    this.panels = this.phone ? [...document.querySelectorAll<HTMLElement>("section > .text, footer")].map(el => { const r = el.getBoundingClientRect(), top = r.top + scrollY; return { el, top: top - view, end: top + r.height, css: "" } }) : []
    this.dirty = true
  }

  /// The reader's hand on the garden. It never keeps a press from the page's own words and buttons, and never stops a scroll.
  private hands() {
    const free = (e: Event) => { const t = e.target as Element; return !!t.closest && !t.closest("a,button,input,textarea,select,summary,canvas:not(#world),pre,table,.text,[data-words],header,footer,nav") }
    const at = (e: PointerEvent) => { const b = this.canvas.getBoundingClientRect(); this.pointer = { x: (e.clientX - b.left) / this.W * 2 - 1, y: 1 - (e.clientY - b.top) / this.H * 2, moved: true, mouse: e.pointerType === "mouse" }; this.dirty = true }
    addEventListener("pointermove", e => { at(e); const d = this.drag; if (d && d.id === e.pointerId) { d.far += Math.abs(e.clientX - d.x) + Math.abs(e.clientY - d.y); this.pullX -= (e.clientX - d.x) * .0036; this.pullY += (e.clientY - d.y) * .0025; d.x = e.clientX; d.y = e.clientY } }, { passive: true })
    addEventListener("pointerdown", e => { if (e.button || !free(e)) return; at(e); if (e.pointerType === "mouse") { this.drag = { x: e.clientX, y: e.clientY, far: 0, id: e.pointerId }; e.preventDefault() } })
    addEventListener("pointerup", e => { const d = this.drag; this.drag = null; this.pullX = this.pullY = 0; this.dirty = true; if (d && d.far < 8) this.press(); if (e.pointerType !== "mouse") this.pointer = null })
    addEventListener("pointercancel", () => { this.drag = null; this.pullX = this.pullY = 0; this.pointer = null; this.feel.gone() })
    addEventListener("click", e => { if ((e as PointerEvent).pointerType === "touch" && free(e)) { at(e as PointerEvent); this.look1(); this.press(); this.pointer = null } })
    document.documentElement.addEventListener("pointerleave", () => { this.pointer = null; this.feel.gone(); this.dirty = true })
  }
  private pullX = 0; private pullY = 0
  private look1() { const p = this.pointer; if (p && this.eye) { this.feel.aim(this.eye, this.W / this.H, p.x, p.y); this.feel.point(this.tape.state, p.moved); p.moved = false } }
  /// A press on a loose thing is a push, and goes onto the tape like any other. On all else it is only for the eye.
  private press() {
    const i = this.feel.over; if (i < 0 || !this.eye) { this.feel.press(); this.dirty = true; return }
    const s = this.tape.state, o = oD + i * stride.D, dx = s[o]! - this.eye.eye[0]!, dz = s[o + 2]! - this.eye.eye[2]!, l = Math.hypot(dx, dz)
    this.edited(); this.tape.edit({ tick: this.tick, kind: "push", thing: i, x: dx / l * 3.4, y: 5.4, z: dz / l * 3.4 }); this.feel.knock(s[o]!, s[o + 2]!, .8)
    if (!this.playing && !this.job) this.run(120)
  }

  get tick() { return this.tape.at }
  /// Lets a held world run for some ticks, then says so.
  run(ticks: number, then?: () => void) { this.job = { to: this.tick + ticks, from: this.tick, at: 0, len: ticks / 60, then } }
  /// Winds to a tick quickly enough to see it go.
  slide(to: number, then?: () => void) { this.job = { to, from: this.tick, at: 0, len: Math.min(.9, Math.abs(to - this.tick) / 150), then } }
  /// Asks for one more picture, when something changed that the clock does not show.
  wake() { this.dirty = true }

  private camera(dt: number): Eye {
    if (this.film) return this.film.eye
    const y = this.lastY, k = this.keys
    let i = 0; while (i + 1 < k.length && k[i + 1]!.y <= y) i++
    const a = k[i]!, b = k[Math.min(i + 1, k.length - 1)]!
    let f = b.y > a.y ? Math.min(1, Math.max(0, (y - a.y) / (b.y - a.y))) : 0
    if (calm.matches) f = f < .5 ? 0 : 1; else { f = Math.min(1, Math.max(0, (f - .26) / .48)); f = f * f * (3 - 2 * f) }
    let want = a.cam.map((v, n) => v + (b.cam[n]! - v) * f), pull = 9
    if (this.view && (f < .3 ? a.id : f > .7 ? b.id : "") === "kind") {
      const s = this.tape.state, face = Math.atan2(s[oW + HX]!, s[oW + HZ]!), play = this.view === "play"
      let turn = face + (play ? Math.PI : -1.05); const now = this.cam[3] ?? 0; turn -= Math.round((turn - now) / (Math.PI * 2)) * Math.PI * 2
      // what stands between the camera and them is cut away: the near edge of the picture reaches almost to their backs
      want = [s[oW]!, s[oW + 1]! + (play ? 1.35 : 1.5), s[oW + 2]!, turn, play ? .2 : .05, play ? 4.9 : 2.9, this.phone ? 0 : .36, this.phone ? .34 : -.06, play ? .75 : .5, play ? 4.2 : 4]
      pull = play ? 3.4 : 2.6
    }
    if (!this.cam.length || calm.matches) this.cam = want
    else { // the camera is on springs: it sets off gently, arrives a hair late, and may be called elsewhere on the way
      for (let left = dt; left > 0; left -= 1 / 120) { const h = Math.min(left, 1 / 120); for (let n = 0; n < want.length; n++) { const v = this.speed[n] ?? 0; this.speed[n] = v + ((want[n]! - this.cam[n]!) * pull * pull - v * 1.8 * pull) * h; this.cam[n]! += this.speed[n]! * h } }
    }
    const calmly = calm.matches ? 0 : 1, p = this.pointer, m = p?.mouse && !this.view ? calmly : 0
    this.turnX.rate = this.turnY.rate = this.drag ? 18 : 6
    this.turnX.step(dt, this.pullX * calmly); this.turnY.step(dt, this.pullY * calmly); this.leanX.step(dt, m * (p?.x ?? 0) * -.035); this.leanY.step(dt, m * (p?.y ?? 0) * -.018)
    const [tx, ty, tz, yaw, pitch, span, sx, sy, fov, near] = [this.cam[0], this.cam[1], this.cam[2], this.cam[3]! + this.turnX.x + this.leanX.x, Math.min(1.4, Math.max(.06, this.cam[4]! + this.turnY.x + this.leanY.x)), ...this.cam.slice(5)] as [number, number, number, number, number, number, number, number, number, number]
    this.moving = this.cam.some((v, n) => Math.abs(v - want[n]!) > .0008) || !this.turnX.still(this.pullX * calmly) || !this.turnY.still(this.pullY * calmly) || !this.leanX.still(m * (p?.x ?? 0) * -.035) || !this.leanY.still(m * (p?.y ?? 0) * -.018)
    const dist = span / (2 * Math.tan(fov / 2))
    return { eye: [tx + dist * Math.sin(yaw) * Math.cos(pitch), ty + dist * Math.sin(pitch), tz + dist * Math.cos(yaw) * Math.cos(pitch)], at: [tx, ty, tz], fov, sx, sy, near: Math.max(1, Math.min(near, dist - 1.3)) }
  }
  private moving = false

  light(p: number) {
    const day = sky(p), s = this.tape.state
    const drip = this.drip; move(this.batch, s, drip, this.lamps, day.light.night, day.light.night, this.feel)
    let wave: [number, number] = [0, 0]
    if (drip) { const age = (s[TICK]! - drip.tick - FALL_TICKS) / 60; if (age > 0 && age < 1.8) wave = [age * 14, 1 - age / 1.8] }
    return { day, light: { ...day.light, lamps: this.lamps, wave, ripples: this.feel.ripples, touch: this.feel.touch, drop: this.feel.drop, poke: this.feel.poke, wob: this.feel.wob } }
  }
  get dayPart() { return this.film?.day ?? Math.min(1, Math.max(0, (this.shown + Math.min(150, Math.max(-150, this.extra))) / LAST)) }

  private frame(now: number) {
    const real = this.last ? now - this.last : 16.7, dt = Math.min(.1, real / 1000); this.last = now
    const y = scrollY, scrolled = y !== this.lastY
    let target = y / this.room * LAST
    if (calm.matches && this.keys.length) { let k = 0; while (k + 1 < this.keys.length && (this.keys[k]!.y + this.keys[k + 1]!.y) / 2 < y) k++; target = this.keys[k]!.y / this.room * LAST } // no winding: one picture a section
    if (scrolled && this.lastY >= 0) { this.extra *= Math.exp(-Math.abs(y - this.lastY) / 260); if (Math.abs(this.extra) < .5) this.extra = 0 }
    this.lastY = y
    this.shown += (target - this.shown) * (calm.matches ? 1 : 1 - Math.exp(-dt * 11)); if (Math.abs(target - this.shown) < .5) this.shown = target
    const j = this.job; let done = false
    if (j) {
      if (scrolled && Math.abs(target - this.shown) > 40) this.job = null // the reader scrolled: the scroll has the tape
      else { j.at = Math.min(1, j.at + (j.len ? dt / j.len : 1)); this.extra = j.from + (j.to - j.from) * j.at - this.shown; done = j.at >= 1; if (done) { this.extra = j.to - this.shown; this.job = null } }
    } else if (this.playing) this.extra += dt * 60
    const want = Math.max(0, Math.floor(this.shown + this.extra + 1e-6)), before = this.tick
    if (want !== before) this.tape.to(want)
    if (!this.warm && !scrolled && real < 20) this.warm = this.tape.warm(LAST, 1.5)
    const changed = this.tick !== before
    const drip = this.drip; if (drip && this.tick > before && before < drip.tick + FALL_TICKS && this.tick >= drip.tick + FALL_TICKS) this.feel.land(this.tape.state)
    if (changed || scrolled || this.moving || this.dirty || this.feel.busy) { this.dirty = false; this.paint(dt); if (this.painter) this.judge(real, now) }
    if (changed || scrolled) for (const f of this.listeners) f(this, now)
    for (const f of this.each) f(now)
    if (done) j!.then?.()
  }
  /// The kept copies are only good up to an edit.
  edited() { this.warm = false }

  /// Watches how long frames take, not what the device calls itself.
  private awful = 0; private dead = 0; private drawn = 0
  private judge(ms: number, now: number) {
    // no graphics chip at all, or nearly: do not make the reader sit through the ladder
    // (the first frame holds the shaders' compiling, so it is not counted)
    if (this.drawn++ < 1) return
    this.dead = ms > 450 ? this.dead + 1 : 0
    if (this.dead >= 2) return this.giveUp()
    this.awful = ms > 110 ? this.awful + 1 : 0
    if (this.awful >= 3) { this.awful = 0; this.times = []; if (this.rung === LADDER.length - 1) this.giveUp(); else this.rung = LADDER.length - 1; return }
    this.times.push(ms); if (this.times.length < 24) return
    const mid = this.times.sort((a, b) => a - b)[12]!, bad = this.times[19]!; this.times = []
    if (mid > 19.5 || bad > 27) {
      if (this.rung + 1 < LADDER.length) { this.rung++; this.since = now }
      else if (mid > 60) this.giveUp() // even the smallest is a slide show: the still picture is better
    } else if (this.rung > this.top && mid < 17.5 && bad < 19 && now - this.since > 5000 && this.climbs < 2) { this.rung--; this.climbs++; this.since = now }
  }

  private hot = false
  private paint(dt: number) {
    this.feel.step(this.tape.state, dt, calm.matches, (d => d ? (this.tick - d.tick - FALL_TICKS) / 60 : -1)(this.drip))
    const { day, light } = this.light(this.dayPart), root = document.documentElement
    if (this.css !== day.css) {
      this.css = day.css; document.body.style.backgroundColor = day.css
      const dark = day.lum < .1791
      if (root.classList.contains("dark") !== dark || !root.dataset.lit) { root.classList.toggle("dark", dark); root.dataset.lit = "1" }
    }
    for (const q of this.panels) if (q.css !== day.css && this.lastY > q.top - 200 && this.lastY < q.end + 200) { q.css = day.css; q.el.style.setProperty("--sky", day.css) }
    const e = this.camera(dt), p = this.painter; if (!p || !this.inSight) return
    this.eye = e; this.look1(); const over = this.feel.over >= 0 && !!this.pointer; if (over !== this.hot) { this.hot = over; root.classList.toggle("can-push", over) }
    const time = this.tick / 60, vp = p.vp(e, this.W / this.H), s = this.tape.state, discs = day.discs
    for (let i = 0; i < LAMPS; i++) { const on = s[oL + i]!; if (on) { const [x, y, w] = project(vp, this.lamps[i * 4]!, 2.15, this.lamps[i * 4 + 2]!); discs.push([x, y, 9 / w, 1, .5, .14, .55 * on, 0, 0]) } }
    for (let i = 0; i < DIYAS; i++) { const o = oY + i * stride.Y; if (s[o + 4]) { const [x, y, w] = project(vp, s[o]!, .05, s[o + 1]!); discs.push([x, y, 5 / w, 1, .5, .14, .5 * s[o + 4]!, 0, 0]) } }
    for (const [x, y, z, r, at] of glows) { const on = Math.min(1, Math.max(0, (light.night * 1.1 - at) * 8)); if (on) { const [a, b, q] = project(vp, x, y, z); discs.push([a, b, r / q, 1, .42, .1, .34 * on, 0, 0]) } }
    if (light.night) { const [x, y, w] = project(vp, 0, 3.6, 0); discs.push([x, y, 34 / w, .8, .02, .05, .42 * light.night, 0, 0]); const [a, b, c] = project(vp, s[oW]!, 1.1, s[oW + 2]!); discs.push([a, b, 9 / c, 1, .5, .14, .5 * light.night, 0, 0]) }
    const [scale, every, shade] = LADDER[this.rung]!
    p.moving(this.batch); if (this.n++ % every === 0) p.sun(light, time)
    p.frame(e, light, time, Math.min(scale, Math.max(1.3, devicePixelRatio)), discs, this.W, this.H, shade)
  }

  /// What an agent gets for `look`: a small picture and what was counted in it.
  look(e: Eye, w: number, h: number) {
    if (!this.painter) return null
    const { light } = this.light(this.dayPart), time = this.tick / 60
    this.painter.moving(this.batch)
    return { ...this.painter.look(e, light, time, w, h), things }
  }
}
