/// What answers the eye and the hand, and nothing else. The drop that rings where it is touched, lanterns that swing,
/// heads that turn: springs that read the world and never write to it, so the tape and its hashes know nothing of them.
/// They run on the reader's own time, not the tape's, and may be pushed again at any moment.
import type { Eye } from "./gl"
import { RIPPLES } from "./gl"
import type { Gaze } from "./figure"
import { DRIFTERS, KITES, LAMPS, lamps, oD, oL, oW, PEOPLE, SQV, stride, TICK } from "./sim"

/// `rate` is how quickly it comes home (per second), `ease` 1 is without any overshoot, less is a little under.
export class Spring {
  v = 0
  constructor(public rate: number, public ease = 1, public x = 0) {}
  step(dt: number, to = 0) {
    for (let left = dt; left > 0; left -= 1 / 120) { const h = Math.min(left, 1 / 120); this.v += ((to - this.x) * this.rate * this.rate - this.v * 2 * this.ease * this.rate) * h; this.x += this.v * h }
    return this.x
  }
  still(to = 0) { return Math.abs(this.x - to) < 4e-4 && Math.abs(this.v) < 2e-3 }
}

/// How the great drop drips, as a function of the tick alone: so it drips backwards when the tape goes back.
export const DRIP = 330, LETS_GO = 236, LANDS = 266
export function drip(tick: number) {
  const t = tick % DRIP, a = Math.max(0, (t - LETS_GO) / 60)
  let neck = 0, pull = 0, y = -1
  if (t < LETS_GO) { const f = t / LETS_GO; neck = .16 * f * f * f + .03 * f * f; pull = .045 * f * f }
  else { neck = .19 * Math.exp(-a * 8) * Math.cos(a * 27); pull = .045 * Math.exp(-a * 3.4) * Math.cos(a * 15); if (t < LANDS) y = (t - LETS_GO) / (LANDS - LETS_GO) }
  return { neck, pull, fall: y, age: (t - LANDS) / 60 }
}
export const dropY = (t: number) => 2.05 + Math.sin(t * .9) * .14

type Ring = { x: number; z: number; age: number; power: number }
export class Feel {
  ripples = new Float32Array(RIPPLES * 4); touch = new Float32Array(4); drop = new Float32Array(4); poke = new Float32Array([0, 1, 0, 9]); wob = new Float32Array(2)
  gaze: Gaze = new Float32Array(PEOPLE * 4)
  /// How far each lantern hangs from upright, and how fast that changes: x, z, then the two speeds.
  swing = new Float32Array(LAMPS * 4)
  busy = false
  /// The loose thing under the pointer, or -1.
  over = -1
  private pull = new Spring(9, .22); private leanX = new Spring(6, .3); private leanZ = new Spring(6, .3); private ring = new Spring(15, .09); private hand = new Spring(7)
  private rings: Ring[] = []; private at: [number, number] | null = null; private was: [number, number] | null = null; private fresh = 0; private onDrop = false; private lit = new Float32Array(LAMPS)
  private looks = Array.from({ length: PEOPLE }, () => ({ x: 0, y: 0, z: 0, until: 0 })); private now = 0; private last = 0
  private ray: { o: number[]; d: number[] } | null = null

  /// A line from the eye through a place in the window, `x` and `y` from -1 to 1.
  aim(e: Eye, aspect: number, x: number, y: number) {
    const f = [0, 1, 2].map(i => e.at[i]! - e.eye[i]!), l = Math.hypot(...f), [fx, fy, fz] = f.map(v => v / l) as [number, number, number], g = Math.hypot(fx, fz) || 1, rx = -fz / g, rz = fx / g
    const ux = -rz * fy, uy = rz * fx - rx * fz, uz = rx * fy, t = Math.tan(e.fov / 2), a = (x - (e.sx ?? 0)) * t * aspect, b = (y - (e.sy ?? 0)) * t, up = uy < 0 ? -1 : 1
    const d = [fx + rx * a + ux * b * up, fy + uy * b * up, fz + rz * a + uz * b * up], m = Math.hypot(...d)
    this.ray = { o: e.eye, d: d.map(v => v / m) }; return this.ray
  }
  /// The pointer moved, or the world moved under it.
  point(s: Float64Array, moved: boolean) {
    const r = this.ray; if (!r) return
    const { o, d } = r, hit = (cx: number, cy: number, cz: number, rad: number) => { const x = o[0]! - cx, y = o[1]! - cy, z = o[2]! - cz, b = x * d[0]! + y * d[1]! + z * d[2]!, q = b * b - (x * x + y * y + z * z - rad * rad); return q < 0 ? -1 : -b - Math.sqrt(q) }
    this.over = -1; let near = 1e9
    for (let i = 0; i < DRIFTERS; i++) { const p = oD + i * stride.D, t = hit(s[p]!, s[p + 1]!, s[p + 2]!, s[p + 16]! * 1.25); if (t > 0 && t < near) { near = t; this.over = i } }
    const base = dropY(s[TICK]! / 60), t = hit(0, base + 1.5, 0, 1.6), on = t > 0 && t < near
    if (on && moved) {
      const q = [(o[0]! + d[0]! * t) / 3.5, (o[1]! + d[1]! * t - base) / 4 - .5, (o[2]! + d[2]! * t) / 3.5], m = Math.hypot(...q)
      if (!this.onDrop || this.poke[3]! > .5) this.prod(q.map(v => v / m), this.onDrop ? .35 : .7)
    }
    this.onDrop = on
    const g = d[1]! < -.02 ? (.1 - o[1]!) / d[1]! : -1, x = o[0]! + d[0]! * g, z = o[2]! + d[2]! * g
    if (g < 0 || Math.abs(x) > 14 || Math.abs(z) > 14) { this.at = null; return }
    if (moved) {
      this.fresh = 1.6
      const w = this.was, far = w ? Math.hypot(x - w[0], z - w[1]) : 9
      if (far > .7) { this.was = [x, z]; if (this.wet(x, z) && this.rings.length < 9) this.rings.push({ x, z, age: 0, power: .45 }) }
      for (let i = 0; i < LAMPS; i++) { const [lx, lz] = lamps[i]!, k = hit(lx, 2.4, lz, .8); if (k > 0) { this.swing[i * 4 + 2]! += (this.at ? x - this.at[0] : 0) * 1.6; this.swing[i * 4 + 3]! += (this.at ? z - this.at[1] : 0) * 1.6 } }
    }
    this.at = [x, z]
  }
  gone() { this.ray = null; this.at = null; this.over = -1; this.onDrop = false }
  private wet(x: number, z: number) { return (Math.abs(x) < 1.05 && Math.abs(z) < 13) || (Math.abs(z) < 1.05 && Math.abs(x) < 13) || Math.hypot(x, z) < 2.4 }
  /// Touches the drop at a place on its skin.
  prod(q: number[], power: number) {
    this.poke.set([q[0]!, q[1]!, q[2]!, 0]); this.ring.v += 1.5 * power; this.wob[1] = Math.atan2(q[0]!, q[2]!); this.leanX.v -= q[0]! * .32 * power; this.leanZ.v -= q[2]! * .32 * power; this.pull.v -= .34 * power
  }
  /// A press of the pointer on the garden. True when it landed on something that answers.
  press() {
    if (this.onDrop && this.ray) { const { o, d } = this.ray; const q = [-d[0]! + o[0]! * .01, .2, -d[2]! + o[2]! * .01], m = Math.hypot(...q); this.prod(q.map(v => v / m), 1.8); return true }
    if (!this.at) return false
    const [x, z] = this.at; if (this.wet(x, z)) this.rings.push({ x, z, age: 0, power: 1.2 })
    this.hand.v += 9; this.knock(x, z, 1); return true
  }
  /// Something struck the ground here: lanterns near it swing, and those who are near look round.
  knock(x: number, z: number, power: number) {
    for (let i = 0; i < LAMPS; i++) { const [lx, lz] = lamps[i]!, dx = lx - x, dz = lz - z, d = Math.hypot(dx, dz) + .4; this.swing[i * 4 + 2]! += dx / d * power * 3 / (1 + d * .4); this.swing[i * 4 + 3]! += dz / d * power * 3 / (1 + d * .4) }
  }
  /// Something for everybody near to look at.
  see(s: Float64Array, x: number, y: number, z: number, within: number, seconds: number) {
    for (let i = 0; i < PEOPLE; i++) { const o = oW + i * stride.W; if (Math.hypot(s[o]! - x, s[o + 2]! - z) < within) this.looks[i] = { x, y, z, until: this.now + seconds + (i * 7 % 5) * .13 } }
  }
  land(s: Float64Array) { this.pull.v += .5; this.knock(0, 0, 1.2); this.see(s, 0, 2.2, 0, 11, 1.7) }

  step(s: Float64Array, dt: number, calm: boolean, newDrop: number) {
    const tick = s[TICK]!, d = drip(tick), run = tick !== this.last; this.last = tick
    if (calm) dt = 0
    this.now += dt
    // the drop: what the tick says of it, and on top of that what the hand did
    if (newDrop > 0 && newDrop < .1) this.pull.v += dt * 6
    this.pull.step(dt); this.leanX.step(dt); this.leanZ.step(dt); this.ring.step(dt); this.poke[3] = Math.min(9, this.poke[3]! + dt)
    this.drop.set([Math.max(-.3, Math.min(.3, d.pull + this.pull.x)), this.leanX.x + Math.sin(tick / 60 * .8) * .012, this.leanZ.x + Math.sin(tick / 60 * .63 + 1) * .012, d.neck]); this.wob[0] = this.ring.x
    // rings on the water: the drip's own first, then the newest of the hand's
    this.ripples.fill(0); let n = 0
    if (d.age > 0) { this.ripples.set([0, 0, d.age, 1.5 * Math.max(0, 1 - d.age / 3)]); n++ }
    if (newDrop > 0) { this.ripples.set([0, 0, newDrop, 2 * Math.max(0, 1 - newDrop / 4)], n * 4); n++ }
    for (const r of this.rings) r.age += dt
    this.rings = this.rings.filter(r => r.age < 3)
    for (const r of this.rings.slice(-(RIPPLES - n))) { this.ripples.set([r.x, r.z, r.age, r.power * (1 - r.age / 3)], n * 4); n++ }
    // the hand over the plants
    this.fresh = Math.max(0, this.fresh - dt); const on = this.at && this.fresh > 0 ? 1 : 0
    this.hand.step(dt, on); if (this.at) { this.touch[0] = this.at[0]; this.touch[1] = this.at[1] } this.touch[2] = .3; this.touch[3] = this.hand.x
    // lanterns
    let swings = 0
    for (let i = 0; i < LAMPS; i++) {
      const k = i * 4, w = this.swing; if (s[oL + i]! > 0 && this.lit[i] === 0 && run) { w[k + 2]! += .9; w[k + 3]! += .5 } this.lit[i] = s[oL + i]!
      for (let left = dt; left > 0; left -= 1 / 120) { const h = Math.min(left, 1 / 120); for (let a = 0; a < 2; a++) { w[k + 2 + a]! += (-w[k + a]! * 21 - w[k + 2 + a]! * 1.1) * h; w[k + a] = Math.max(-1, Math.min(1, w[k + a]! + w[k + 2 + a]! * h)) } }
      swings += Math.abs(w[k]!) + Math.abs(w[k + 1]!) + (Math.abs(w[k + 2]!) + Math.abs(w[k + 3]!)) * .2
    }
    // who looks at what: a crate that lands near, then the pointer when it is close
    if (run && dt) for (let i = 0; i < DRIFTERS; i++) { const o = oD + i * stride.D; if (Math.abs(s[o + SQV]!) > 2.6) this.see(s, s[o]!, s[o + 1]!, s[o + 2]!, 4.6, .7) }
    let heads = 0
    if (dt) for (let i = 0; i < PEOPLE; i++) {
      const o = oW + i * stride.W, g = i * 4, near = on && this.at ? Math.hypot(s[o]! - this.at[0], s[o + 2]! - this.at[1]) : 99, l = this.looks[i]!
      const to = near < 3.4 && near > .5 ? [this.at![0], .5, this.at![1]] : l.until > this.now ? [l.x, l.y, l.z] : null, w = this.gaze[g + 3]!, f = 1 - Math.exp(-dt * 7)
      if (to) for (let a = 0; a < 3; a++) this.gaze[g + a] = w < .02 ? to[a]! : this.gaze[g + a]! + (to[a]! - this.gaze[g + a]!) * f
      const want = to ? 1 : 0; this.gaze[g + 3] = Math.abs(want - w) < .004 ? want : w + (want - w) * (1 - Math.exp(-dt * (to ? 6 : 3))); if (this.gaze[g + 3] !== want) heads++
    }
    this.busy = dt > 0 && (this.rings.length > 0 || this.poke[3]! < 3 || !this.pull.still() || !this.leanX.still() || !this.leanZ.still() || !this.ring.still() || !this.hand.still(on) || swings > .012 || heads > 0)
  }
}
void KITES
