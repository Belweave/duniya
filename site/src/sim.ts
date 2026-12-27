/// The little world of the page. A model of the ideas, not the engine.
/// All of its state is one Float64Array. A tick uses only + - * / and square roots, no clock and no
/// Math.random, so the same tape gives the same bits in every browser. The rule in `drift` is the
/// sample game's own (game/src/game.blood): FLOAT_AT and PUSH mean here what they mean there.
/// What only pleases the eye (a drop that wobbles under the pointer, a lantern that swings) is not here and
/// never writes here. What the world itself does (feet, cloth that trails, a crate that squashes) is.

import { blocks, BRIDGE, lamps, posts, outX, outZ, wet } from "./ground"
export { BRIDGE, lamps }

export const DT = 1 / 60
export const DRIFTERS = 9, BIRDS = 22, KITES = 2, LAMPS = 12, DIYAS = 24, BOATS = 2
const D = 20, W = 26, B = 8, K = 6, Y = 6, V = 4
export const TICK = 0, RNG = 1, FLOAT_AT = 2, PUSH = 3, KNOCKS = 4, MET = 5
export const H = 8
export const stride = { D, W, B, K, Y, V }
/// Where things stand in a crate's row, and in a person's.
export const SQ = 17, SQV = 18
export const HX = 3, HZ = 4, WAY = 5, WAIT = 6, GO = 7, DIST = 8, FOOT = 9, U = 10, LX = 11, LZ = 12, RX = 13, RZ = 14, FX = 15, FZ = 16, CX = 17, CZ = 18, CVX = 19, CVZ = 20, ACT = 21, TURN = 22, LATE = 23, LEAN = 24, EASE = 25

export type Edit =
  | { tick: number; kind: "swap"; floatAt: number; push: number }
  | { tick: number; kind: "push"; thing: number; x: number; y: number; z: number }
  | { tick: number; kind: "move"; thing: number; x: number; y: number; z: number }

/// x, z, radius of what stands in the garden, for the loose things to bump into.
export const trees: [number, number, number][] = [[7.4, -7.2, 1]]

export const DUSK = 6450
/// Where the arched bridges cross the canals, how far they reach and how high they rise.
export const BRIDGE_HALF = 1.95, BRIDGE_UP = .62
/// How high the ground is. The one place that knows: feet, birds and crates all ask here.
export function floor(x: number, z: number) {
  const ax = x < 0 ? -x : x, az = z < 0 ? -z : z
  if (ax > BRIDGE - .85 && ax < BRIDGE + .85 && az < BRIDGE_HALF) { const f = z / BRIDGE_HALF; return .06 + BRIDGE_UP * (1 - f * f) }
  if (az > BRIDGE - .85 && az < BRIDGE + .85 && ax < BRIDGE_HALF) { const f = x / BRIDGE_HALF; return .06 + BRIDGE_UP * (1 - f * f) }
  if (ax < 4.5 && az < 4.5) return .04
  if (ax > 3.2 && az > 3.2 && ax < 12.1 && az < 12.1) return x > 0 && z > 0 ? .18 : .16
  return 0
}

export const enum Do { Stand, Sit, Talk, Sweep, Feed, Water, Kneel, Watch, Kite, Row, Swing, Hop, Wave }
/// A point somebody walks to. `wait` is in ticks, `until` is a tick of the tape, `face` is what they turn to there.
type Way = { x: number; z: number; wait?: number; until?: number; act?: Do; face?: [number, number] }
type Role = { pace: number; ways: Way[]; y?: number; from?: number; follow?: [number, number]; ride?: "swing" | "boat" }
const SRC: [number, number] = [0, 0], RUG: [number, number] = [7.4, 7.4]
export const TRAVELLER = 0, KEEPER = 1, FLYER = 7, FEEDER = 10
/// The people. Nobody here is told what to do by the page: each has a round of their own.
export const people: Role[] = [
  // the traveller: in by the west gate at dawn, round the garden by day; with the keeper about the source; then lamps on the water
  { pace: 1.14, ways: [{ x: -15.5, z: 1.5 }, { x: -9, z: 1.6 }, { x: -3.2, z: 2.8, wait: 120, face: SRC }, { x: -1.6, z: 3.3 }, { x: 0, z: 3.3 }, { x: 1.8, z: 3.5 }, { x: 2.8, z: 5.3, until: 1500, act: Do.Watch, face: RUG },
    { x: 2.9, z: 3 }, { x: 3.3, z: 0 }, { x: 3.1, z: -2.9 }, { x: 4.9, z: -3.55, until: 2700, act: Do.Talk, face: [6, -4.9] }, { x: 3, z: -3 }, { x: 0, z: -3.35 }, { x: -2.9, z: -2.9, until: 3300, act: Do.Watch, face: [-7.9, -7.9] },
    { x: -3.3, z: 0 }, { x: -3.1, z: 3 }, { x: -4.2, z: 3.5, until: 4300, act: Do.Talk, face: [-5.3, 4.3] }, { x: -3, z: 3 },
    // twice about the source, the keeper beside
    { x: 0, z: 3.2 }, { x: 2.95, z: 2.95 }, { x: 3.2, z: 0 }, { x: 2.95, z: -2.95 }, { x: 0, z: -3.2 }, { x: -2.95, z: -2.95 }, { x: -3.2, z: 0 }, { x: -2.95, z: 2.95 },
    { x: 0, z: 3.2 }, { x: 2.95, z: 2.95 }, { x: 3.2, z: 0 }, { x: 2.95, z: -2.95 }, { x: 0, z: -3.2 }, { x: -2.95, z: -2.95 }, { x: -3.2, z: 0 }, { x: -2.95, z: 2.95 },
    { x: 0, z: 3.2 }, { x: 2.7, z: 3.3, until: 7450, act: Do.Watch, face: RUG }, { x: 1.7, z: 2.8, until: 9900, act: Do.Kneel, face: [.9, 0] }, { x: 2.3, z: 3, until: 1e9, act: Do.Watch, face: SRC }] },
  // the keeper of the lamps: walks with the traveller, and when the light goes, sees to every lamp in turn
  { pace: 1.75, from: DUSK, follow: [-1.0, -.12], ways: [{ x: 2.9, z: 1.75, until: DUSK, act: Do.Stand, face: SRC }, { x: 3.5, z: 3.5 }, { x: 2.1, z: 6 }, { x: 2, z: 9.2 }, { x: 1.7, z: BRIDGE }, { x: -1.8, z: BRIDGE }, { x: -2, z: 9 }, { x: -3.7, z: 6.4 }, { x: -3.8, z: 3.4 }, { x: -9.2, z: 1.9 }, { x: -BRIDGE, z: 1.7 }, { x: -BRIDGE, z: -1.7 }, { x: -9.2, z: -1.9 }, { x: -6, z: -1.9 },
    { x: -3.4, z: -3.2 }, { x: -2, z: -5.4 }, { x: -2, z: -9.2 }, { x: -1.7, z: -BRIDGE }, { x: 1.7, z: -BRIDGE }, { x: 2, z: -9.2 }, { x: 2.2, z: -5 }, { x: 3.4, z: -3.3 }, { x: 9.2, z: -1.8 }, { x: BRIDGE, z: -1.7 }, { x: BRIDGE, z: 1.7 }, { x: 9.2, z: 1.8 }, { x: 3, z: 1.75, until: 1e9, act: Do.Stand, face: SRC }] },
  // the gardener
  { pace: .8, ways: [{ x: -4.45, z: 9.4, wait: 300, act: Do.Water, face: [-5.6, 9.4] }, { x: -4.45, z: 8, wait: 320, act: Do.Water, face: [-5.6, 8] }, { x: -4.45, z: 6.6, wait: 260, act: Do.Water, face: [-5.6, 6.6] }, { x: -4.5, z: 10.95 }, { x: -6.6, z: 10.9, wait: 300, act: Do.Water, face: [-6.6, 9.9] }, { x: -9.3, z: 10.9, wait: 280, act: Do.Water, face: [-9.3, 9.9] }, { x: -4.5, z: 10.95 }] },
  // two children, one after the other, about the carpet
  { pace: 2.45, ways: [{ x: 1.95, z: 9.4, wait: 50, face: [2.6, 4] }, { x: 2.9, z: 11.4 }, { x: 7, z: 12.35, wait: 100, act: Do.Hop, face: RUG }, { x: 11.7, z: 11.7 }, { x: 12.3, z: 6 }, { x: 11.5, z: 2.4 }, { x: 9.3, z: 1.9 }, { x: 7, z: 2.6, wait: 130, act: Do.Wave, face: RUG }, { x: 3.7, z: 2.7 }, { x: 2, z: 4.6 }] },
  { pace: 2.3, ways: [{ x: 2, z: 6 }, { x: 2, z: 9.6 }, { x: 2.9, z: 11.4 }, { x: 5.4, z: 12.35, wait: 60, act: Do.Hop, face: RUG }, { x: 11.6, z: 11.8 }, { x: 12.2, z: 7.4, wait: 40 }, { x: 11.6, z: 2.6 }, { x: 9.3, z: 1.9 }, { x: 8, z: 2.6, wait: 90, face: RUG }, { x: 3.7, z: 2.7 }, { x: 2, z: 4.4 }] },
  // tea, from the palace to whoever sits
  { pace: 1.2, ways: [{ x: -3.2, z: -4.5, wait: 160 }, { x: -3.3, z: -3 }, { x: -3.6, z: 0 }, { x: -3.2, z: 3 }, { x: 0, z: 3.9 }, { x: 3.6, z: 3.5, wait: 120, face: RUG }, { x: 3.8, z: 0 }, { x: 3.7, z: -2.7 }, { x: 5.9, z: -3.15, wait: 220, act: Do.Stand, face: [6, -4.9] }, { x: 3.7, z: -3.1 }, { x: 0, z: -3.8 }, { x: -3, z: -3.3 }] },
  // sweeping the plaza
  { pace: .62, ways: [{ x: 5.3, z: 1.9, wait: 260, act: Do.Sweep, face: [4.4, 2.5] }, { x: 7, z: 1.7, wait: 280, act: Do.Sweep, face: [6, 2] }, { x: 8.4, z: 1.75, wait: 240, act: Do.Sweep, face: [7.6, 2.3] }, { x: 6.2, z: 2.7, wait: 200, act: Do.Sweep, face: [5.2, 2.3] }] },
  // on the palace roof, holding a kite
  { pace: 1, y: 4.2, ways: [{ x: -5.15, z: -7.6, until: 1e9, act: Do.Kite, face: [-5.6, -12] }] },
  // two friends on the bench under the great tree
  { pace: 1, ways: [{ x: 5.75, z: -4.35, until: 1e9, act: Do.Sit, face: [6.6, -3.2] }] },
  { pace: 1, ways: [{ x: 6.55, z: -4.75, until: 1e9, act: Do.Sit, face: [6, -3.5] }] },
  // seed for the birds
  { pace: .9, ways: [{ x: -5.3, z: 4.4, until: 1e9, act: Do.Feed, face: [-7.6, 4.3] }] },
  // water, carried on the head
  { pace: 1.05, ways: [{ x: 1.5, z: 8 }, { x: 1.7, z: BRIDGE }, { x: -1.7, z: BRIDGE, wait: 60, face: [0, 13] }, { x: -1.45, z: 8 }, { x: -1.4, z: 5 }, { x: -1.5, z: 3.3 }, { x: -3.3, z: 2.9 }, { x: -3.8, z: -.2, wait: 90, face: SRC }, { x: -3.4, z: -2.9 }, { x: -1.7, z: -5 }, { x: -1.7, z: -8, wait: 80, face: [0, -8] }, { x: -1.7, z: -5 }, { x: -3.2, z: -3 }, { x: -3.8, z: 0 }, { x: -3, z: 3 }, { x: 0, z: 3.9 }, { x: 1.6, z: 4.8 }] },
  // an old man at the source
  { pace: 1, ways: [{ x: -2.5, z: 4.48, until: 1e9, act: Do.Sit, face: SRC }] },
  { pace: 1, ride: "swing", ways: [{ x: 9.1, z: -4, act: Do.Swing }] },
  { pace: 1, ride: "boat", ways: [{ x: 7, z: 0, act: Do.Row }] },
  // a couple under a parasol
  { pace: .86, ways: [{ x: 8.9, z: 1.45 }, { x: 10.05, z: 1.9 }, { x: 10.08, z: 0, wait: 200, face: [14, 0] }, { x: 10.05, z: -1.8 }, { x: 8.6, z: -1.45 }, { x: 5, z: -1.45 }, { x: 3.3, z: -3 }, { x: 1.65, z: -5 }, { x: 1.65, z: -8.6 }, { x: 2.4, z: -8.2 }, { x: 2.4, z: -5 }, { x: 3.4, z: -3 }, { x: 3.7, z: 0, wait: 160, face: SRC }, { x: 4, z: 1.5 }] },
  { pace: 1.3, follow: [-.8, -.05], ways: [{ x: 8.9, z: 2.09, until: 1e9 }] },
]
export const PEOPLE = people.length
/// Who follows whom, and for how long.
const leader = [-1, 0, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, 15]
const MEET = 4350

export const oD = H, oW = oD + DRIFTERS * D, oB = oW + PEOPLE * W, oK = oB + BIRDS * B, oL = oK + KITES * K,
  oY = oL + LAMPS, oV = oY + DIYAS * Y, oS = oV + BOATS * V, SIZE = oS + 4


function draw(s: Float64Array) {
  let r = s[RNG]! | 0
  r ^= r << 13; r ^= r >>> 17; r ^= r << 5
  s[RNG] = r
  return r >>> 0
}
const unit = (r: number) => (r % 65536) / 32768 - 1

export function fresh(): Float64Array {
  const s = new Float64Array(SIZE)
  s[RNG] = 0x2545f491; s[FLOAT_AT] = 1.5; s[PUSH] = 2
  for (let i = 0; i < DRIFTERS; i++) {
    const o = oD + i * D
    s[o] = 7 + unit(draw(s)) * 3; s[o + 1] = .8 + i * 1.15; s[o + 2] = 7 + unit(draw(s)) * 3
    s[o + 9] = 1
    s[o + 10] = unit(draw(s)) * .8; s[o + 11] = unit(draw(s)) * .8; s[o + 12] = unit(draw(s)) * .8
    s[o + 13] = 7.4 + unit(draw(s)) * 2.7; s[o + 14] = 7.4 + unit(draw(s)) * 2.7
    s[o + 15] = 1 + (unit(draw(s)) + 1) * .25
    s[o + 16] = i === 8 ? .62 : .42 + (i % 3) * .06
  }
  for (let i = 0; i < PEOPLE; i++) {
    const o = oW + i * W, w = people[i]!.ways[0]!
    s[o] = w.x; s[o + 1] = people[i]!.y ?? floor(w.x, w.z); s[o + 2] = w.z; s[o + WAY] = 1; s[o + WAIT] = w.wait ?? 0
    let hx = 1, hz = 0
    const to = w.face ?? people[i]!.ways[1]
    if (to) { const x = Array.isArray(to) ? to[0] : to.x, z = Array.isArray(to) ? to[1] : to.z, l = Math.sqrt((x - w.x) * (x - w.x) + (z - w.z) * (z - w.z)); hx = (x - w.x) / l; hz = (z - w.z) / l }
    s[o + HX] = hx; s[o + HZ] = hz; s[o + ACT] = w.act ? 1 : 0
    s[o + LX] = w.x + hz * .1; s[o + LZ] = w.z - hx * .1; s[o + RX] = w.x - hz * .1; s[o + RZ] = w.z + hx * .1
  }
  for (let i = 0; i < BIRDS; i++) {
    const o = oB + i * B
    s[o] = -7 + unit(draw(s)) * 3; s[o + 1] = 8 + unit(draw(s)); s[o + 2] = -4 + unit(draw(s)) * 3
    s[o + 3] = 3; s[o + 5] = unit(draw(s))
  }
  for (let i = 0; i < KITES; i++) { const o = oK + i * K; s[o] = -4 + i * 5; s[o + 1] = 11 + i * 2; s[o + 2] = -11 + i * 2 }
  for (let i = 0; i < BOATS; i++) { s[oV + i * V] = 7 + i * .6; s[oV + i * V + 2] = i ? -1 : 1 }
  s[oS] = .5
  return s
}

export function apply(s: Float64Array, e: Edit) {
  if (e.kind === "swap") { s[FLOAT_AT] = e.floatAt; s[PUSH] = e.push; for (let i = 0; i < DRIFTERS; i++) s[oD + i * D + SQV]! += 2.2 + (i % 3) * .5; return }
  const o = oD + e.thing * D
  if (e.kind === "move") { s[o] = e.x; s[o + 1] = e.y; s[o + 2] = e.z; s[o + 3] = s[o + 4] = s[o + 5] = 0; return }
  s[o + 3] += e.x; s[o + 4] += e.y; s[o + 5] += e.z
  s[o + 10] += e.z * .5; s[o + 12] -= e.x * .5
  s[o + SQV] -= 3
}

function drift(s: Float64Array) {
  for (let i = 0; i < DRIFTERS; i++) {
    const o = oD + i * D
    const pull = s[PUSH]! * s[o + 15]! * DT, slow = 1.5 * DT
    const lift = s[o + 1]! < s[FLOAT_AT]! ? pull * 6 : 0
    s[o + 3] += (s[o + 13]! - s[o]!) * pull - s[o + 3]! * slow
    s[o + 4] += lift - s[o + 4]! * slow
    s[o + 5] += (s[o + 14]! - s[o + 2]!) * pull - s[o + 5]! * slow
  }
  if ((s[TICK]! | 0) % 40 === 0) {
    const r = draw(s), o = oD + (r % DRIFTERS) * D
    s[o + 3] += unit(r >>> 3) * 1.4; s[o + 4] += 1.6; s[o + 5] += unit(r >>> 9) * 1.4
    s[o + 10] += unit(r >>> 5) * 1.5; s[o + 11] += unit(r >>> 7) * 1.5; s[o + 12] += unit(r >>> 11) * 1.5
    s[KNOCKS]!++
  }
}

const close = new Int32Array(PEOPLE)
function physics(s: Float64Array) {
  let near = 0
  for (let j = 0; j < PEOPLE; j++) { const p = oW + j * W; if (s[p]! > 1.5 && s[p + 2]! > 1.5) close[near++] = p }
  for (let i = 0; i < DRIFTERS; i++) {
    const o = oD + i * D, r = s[o + 16]!
    s[o + 4] -= 9.81 * DT
    // the thing against its neighbours
    for (let j = i + 1; j < DRIFTERS; j++) {
      const p = oD + j * D, reach = r + s[p + 16]!
      const dx = s[p]! - s[o]!, dy = s[p + 1]! - s[o + 1]!, dz = s[p + 2]! - s[o + 2]!, d2 = dx * dx + dy * dy + dz * dz
      if (d2 >= reach * reach || d2 < 1e-9) continue
      const d = Math.sqrt(d2), nx = dx / d, ny = dy / d, nz = dz / d, deep = (reach - d) * .5
      s[o] -= nx * deep; s[o + 1] -= ny * deep; s[o + 2] -= nz * deep
      s[p] += nx * deep; s[p + 1] += ny * deep; s[p + 2] += nz * deep
      const v = (s[p + 3]! - s[o + 3]!) * nx + (s[p + 4]! - s[o + 4]!) * ny + (s[p + 5]! - s[o + 5]!) * nz
      if (v < 0) {
        const k = v * .72
        s[o + 3] += nx * k; s[o + 4] += ny * k; s[o + 5] += nz * k
        s[p + 3] -= nx * k; s[p + 4] -= ny * k; s[p + 5] -= nz * k
        s[o + SQV] += v * .5; s[p + SQV] += v * .5
        s[MET]!++
      }
    }
    for (const [tx, tz, tr] of trees) {
      const dx = s[o]! - tx, dz = s[o + 2]! - tz, reach = r + tr, d2 = dx * dx + dz * dz
      if (d2 < reach * reach && d2 > 1e-9 && s[o + 1]! < 4) { const d = Math.sqrt(d2); s[o] = tx + dx / d * reach; s[o + 2] = tz + dz / d * reach }
    }
    // nobody is walked through
    if (s[o + 1]! < 2.4) for (let j = 0; j < near; j++) {
      const p = close[j]!, dx = s[o]! - s[p]!, dz = s[o + 2]! - s[p + 2]!, reach = r + .3, d2 = dx * dx + dz * dz
      if (d2 >= reach * reach || d2 < 1e-9) continue
      const d = Math.sqrt(d2), nx = dx / d, nz = dz / d, v = s[o + 3]! * nx + s[o + 5]! * nz
      s[o] = s[p]! + nx * reach; s[o + 2] = s[p + 2]! + nz * reach
      if (v < 0) { s[o + 3] -= nx * v * 1.6; s[o + 5] -= nz * v * 1.6; s[o + SQV] += v * .6 }
    }
    s[o] += s[o + 3]! * DT; s[o + 1] += s[o + 4]! * DT; s[o + 2] += s[o + 5]! * DT
    const g = r * .84 + .18
    if (s[o + 1]! < g) {
      s[o + 1] = g
      if (s[o + 4]! < 0) { if (s[o + 4]! < -.5) s[o + SQV] += s[o + 4]! * .9; s[o + 4] = -s[o + 4]! * .35 }
      s[o + 3] *= .94; s[o + 5] *= .94; s[o + 10] *= .9; s[o + 11] *= .9; s[o + 12] *= .9
    }
    // how squashed it is: a spring, a little under, that every knock sets going
    s[o + SQV] += (-s[o + SQ]! * 260 - s[o + SQV]! * 11) * DT
    if (s[o + SQV]! > 5) s[o + SQV] = 5; if (s[o + SQV]! < -5) s[o + SQV] = -5
    s[o + SQ] += s[o + SQV]! * DT
    s[o + 10] *= .995; s[o + 11] *= .995; s[o + 12] *= .995
    // turn: q += w q dt / 2, then back to length one
    const x = s[o + 6]!, y = s[o + 7]!, z = s[o + 8]!, w = s[o + 9]!, a = s[o + 10]! * DT * .5, b = s[o + 11]! * DT * .5, c = s[o + 12]! * DT * .5
    const nx = x + a * w + b * z - c * y, ny = y + b * w + c * x - a * z, nz = z + c * w + a * y - b * x, nw = w - a * x - b * y - c * z
    const l = 1 / Math.sqrt(nx * nx + ny * ny + nz * nz + nw * nw)
    s[o + 6] = nx * l; s[o + 7] = ny * l; s[o + 8] = nz * l; s[o + 9] = nw * l
  }
}

/// Turns a person's heading towards a direction, by no more than a share a tick. `about` settles which way for a full turn.
function turn(s: Float64Array, o: number, dx: number, dz: number, share: number) {
  const hx = s[o + HX]!, hz = s[o + HZ]!, side = hx * dz - hz * dx, ahead = hx * dx + hz * dz
  // a turn right about would stand still at first: give it a side
  let k = share; if (ahead < -.2) k = share * (side < 0 ? side > -.6 ? 1.6 : 1 : side < .6 ? 1.6 : 1)
  const want = ahead > .3 ? side : side < 0 ? -1 : 1
  let nx = hx - hz * want * k, nz = hz + hx * want * k
  const l = Math.sqrt(nx * nx + nz * nz); nx /= l; nz /= l
  s[o + HX] = nx; s[o + HZ] = nz
  s[o + TURN] += (want * k - s[o + TURN]!) * .12
}

/// The feet. One is always down. A step begins where the foot stood and ends where the body will be, and from then on
/// that foot does not move until it is lifted again.
function feet(s: Float64Array, o: number, kid: boolean) {
  const v = s[o + GO]!, hx = s[o + HX]!, hz = s[o + HZ]!, x = s[o]!, z = s[o + 2]!, apart = kid ? .075 : .115, long = kid ? .24 + v * .17 : .34 + v * .31
  const step = s[o + FOOT]!, f = o + (step ? RX : LX), side = step ? -apart : apart
  if (s[o + U]! <= 0) {
    // both feet down: is it time to lift one?
    let far = 0, which = 0
    for (let j = 0; j < 2; j++) {
      const q = o + (j ? RX : LX), e = j ? -apart : apart, dx = x + hz * e - s[q]!, dz = z - hx * e - s[q + 1]!, d = dx * dx + dz * dz
      if (d > far) { far = d; which = j }
    }
    if (far < (v > .08 ? .0004 : .0064)) return
    s[o + FOOT] = which; s[o + U] = .001; const q = o + (which ? RX : LX); s[o + FX] = s[q]!; s[o + FZ] = s[q + 1]!
    return
  }
  // a foot left far behind hurries the other one down
  const g = o + (step ? LX : RX), bx = x - s[g]!, bz = z - s[g + 1]!, back = Math.sqrt(bx * bx + bz * bz) - (kid ? .4 : .46)
  const rate = v > .08 ? v / long : 0, by = ((rate > 2.2 ? rate : 2.2) + (back > 0 ? back * 14 : 0)) * DT
  const left = v > .08 ? (1 - s[o + U]!) * long + long * (kid ? .36 : .5) : 0
  let tx = x + hz * side + hx * left, tz = z - hx * side + hz * left
  if (wet(tx, tz, .08)) { tx += outX; tz += outZ } // no foot is set down over the water
  s[o + U] += by
  let w = s[o + U]! / .84; if (w > 1) w = 1
  const e = w * w * (3 - 2 * w)
  if (w < 1) { s[f] = s[o + FX]! + (tx - s[o + FX]!) * e; s[f + 1] = s[o + FZ]! + (tz - s[o + FZ]!) * e }
  if (s[o + U]! >= 1) {
    s[o + U] = 0
    if (v > .08) { s[o + FOOT] = 1 - step; s[o + U] = .001; const q = o + (step ? LX : RX); s[o + FX] = s[q]!; s[o + FZ] = s[q + 1]! }
  }
}

/// How much room each of them takes: half the width of what they wear, at its widest. Who sits has knees, who sweeps has a broom.
export const girth = [.36, .35, .3, .29, .22, .3, .42, .25, .42, .42, .38, .32, .42, .25, .28, .37, .35]

/// Those who stay where they are, whoever comes: the ones who sit, and the one with the seed.
const fixed = people.map(p => p.ride !== undefined || p.y !== undefined || (p.ways.length === 1 && !p.follow))
let SX = 0, SZ = 0, SLOW = 1
/// Does the straight way from one point to another go through the pool?
function through(x: number, z: number, tx: number, tz: number) {
  const m = 2.62; let a = 0, b = 1
  for (let k = 0; k < 2; k++) {
    const p = k ? z : x, v = (k ? tz : tx) - p
    if (v < 1e-9 && v > -1e-9) { if (p > m || p < -m) return false; continue }
    let u = (-m - p) / v, w = (m - p) / v; if (u > w) { const h = u; u = w; w = h }
    if (u > a) a = u; if (w < b) b = w
  }
  return a < b
}
/// Which way to go so as to get there past what is in the way: round posts, to one side of whoever comes, behind whoever is slower.
function steer(s: Float64Array, i: number, wx: number, wz: number, d: number, but: number) {
  const o = oW + i * W, x = s[o]!, z = s[o + 2]!, far = 1.1 + s[o + GO]! * .8, own = girth[i]!; let left = 0; SLOW = 1
  // round the pool by the shorter way: to the corner that lies on it
  const tx = x + wx * d, tz = z + wz * d
  if (through(x, z, tx, tz)) {
    let least = 1e9, cx = tx, cz = tz
    for (let k = 0; k < 4; k++) {
      const a = k & 1 ? 3.1 : -3.1, b = k & 2 ? 3.1 : -3.1; if (through(x, z, a, b)) continue
      const l = Math.sqrt((a - x) * (a - x) + (b - z) * (b - z)) + Math.sqrt((a - tx) * (a - tx) + (b - tz) * (b - tz)); if (l < least) { least = l; cx = a; cz = b }
    }
    const l = Math.sqrt((cx - x) * (cx - x) + (cz - z) * (cz - z)) + 1e-9; wx = (cx - x) / l; wz = (cz - z) / l; d = l
  }
  for (let k = 0; k < posts.length; k++) {
    const q = posts[k]!, rx = q[0] - x, rz = q[1] - z, ahead = rx * wx + rz * wz, reach = q[2] + own + .14
    if (ahead < 0 || ahead > far + q[2] || ahead > d + q[2]) continue
    const side = rx * wz - rz * wx, off = side < 0 ? -side : side
    if (off < reach) left += (side > 0 ? -1 : 1) * (1.15 - off / reach) * (1.2 - ahead / (far + q[2])) * 1.5
  }
  for (let j = 0; j < PEOPLE; j++) {
    if (j === i || j === but || people[j]!.ride || people[j]!.y !== undefined) continue
    const p = oW + j * W, rx = s[p]! - x, rz = s[p + 2]! - z, ahead = rx * wx + rz * wz, range = far + .9
    if (ahead < -.05 || ahead > range) continue
    const side = rx * wz - rz * wx, with_ = s[p + HX]! * wx + s[p + HZ]! * wz, goes = s[p + GO]! > .15, off = side < 0 ? -side : side, need = own + girth[j]!, wide = need + .3
    if (off < wide) { // whoever comes the other way is passed on the same side by both
      const lean = goes && with_ < -.3 ? side - .3 : side
      left += (lean > 0 ? -1 : 1) * (1.1 - off / wide) * (1.1 - ahead / range) * 1.5
    }
    if (off < need && ahead < need + .6 && (!goes || with_ > .2 || i > j)) { let k = (ahead - need) / .6; if (k < .22) k = .22; if (k < SLOW) SLOW = k }
  }
  if (left > 1.6) left = 1.6; if (left < -1.6) left = -1.6
  // the side is taken over some ticks, and so is the slowing: nobody is jerked aside
  s[o + LEAN] += (left - s[o + LEAN]!) * .16; left = s[o + LEAN]!; s[o + EASE] += (1 - SLOW - s[o + EASE]!) * .14; SLOW = 1 - s[o + EASE]!
  SX = wx + wz * left; SZ = wz - wx * left
  // a bank ahead: along it, not over it
  for (let k = 1; k <= 2; k++) { const h = k * .4; if (h < d + .2 && wet(x + SX * h, z + SZ * h, .26)) { const l = Math.sqrt(outX * outX + outZ * outZ) + 1e-9, f = k === 1 ? 1.1 : .5; SX += outX / l * f; SZ += outZ / l * f } }
  const l = Math.sqrt(SX * SX + SZ * SZ); SX /= l; SZ /= l
}
/// The nearest point to x, z that is clear of every solid thing by m. It is left in SX and SZ.
function clear(x: number, z: number, m: number) {
  for (let k = 0; k < posts.length; k++) { const q = posts[k]!, dx = x - q[0], dz = z - q[1], reach = q[2] + m, d2 = dx * dx + dz * dz; if (d2 < reach * reach && d2 > 1e-9) { const f = reach / Math.sqrt(d2); x = q[0] + dx * f; z = q[1] + dz * f } }
  for (let k = 0; k < blocks.length; k++) {
    const [a, b, c, e] = blocks[k]!; if (x < a - m || x > b + m || z < c - m || z > e + m) continue
    const l = x - a + m, r = b + m - x, u = z - c + m, w = e + m - z; if (l <= r && l <= u && l <= w) x = a - m; else if (r <= u && r <= w) x = b + m; else if (u <= w) z = c - m; else z = e + m
  }
  SX = x; SZ = z
}
/// After everybody has moved: nobody stands in another, in a wall or over the water. Small pushes, and the feet follow with a step.
function apart(s: Float64Array) {
  for (let i = 0; i < PEOPLE; i++) if (!people[i]!.ride && people[i]!.y === undefined) for (let j = i + 1; j < PEOPLE; j++) {
    if (people[j]!.ride || people[j]!.y !== undefined || (fixed[i] && fixed[j])) continue
    const o = oW + i * W, p = oW + j * W, dx = s[p]! - s[o]!, dz = s[p + 2]! - s[o + 2]!, d2 = dx * dx + dz * dz
    const need = girth[i]! + girth[j]!; if (d2 > (need + .14) * (need + .14) || d2 < 1e-9) continue
    const d = Math.sqrt(d2), full = need - d, push = (need + .14 - d) * .05 + (full > 0 ? full : 0)
    // who stands gives way less than who walks
    const a = fixed[i] ? 0 : fixed[j] ? 1 : s[o + GO]! < .15 && s[p + GO]! > .15 ? .2 : s[p + GO]! < .15 && s[o + GO]! > .15 ? .8 : .5
    s[o] -= dx / d * push * a; s[o + 2] -= dz / d * push * a; s[p] += dx / d * push * (1 - a); s[p + 2] += dz / d * push * (1 - a)
  }
  for (let i = 0; i < PEOPLE; i++) if (!fixed[i]) {
    const o = oW + i * W
    clear(s[o]!, s[o + 2]!, girth[i]!); s[o] = SX; s[o + 2] = SZ
    if (wet(s[o]!, s[o + 2]!, .24)) { s[o] += outX; s[o + 2] += outZ }
  }
}

const was = new Float64Array(PEOPLE * 2)
function walk(s: Float64Array) {
  const t = s[TICK]! | 0
  for (let i = 0; i < PEOPLE; i++) { was[i * 2] = s[oW + i * W]!; was[i * 2 + 1] = s[oW + i * W + 2]! }
  for (let i = 0; i < PEOPLE; i++) {
    const o = oW + i * W, who = people[i]!, way = who.ways, kid = i === 3 || i === 4
    if (who.ride) {
      if (who.ride === "boat") { s[o] = s[oV]!; s[o + 1] = -.14; s[o + 2] = 0; s[o + HX] = s[oV + 1]! < 0 ? -1 : 1; s[o + HZ] = 0 }
      continue
    }
    const px = s[o]!, pz = s[o + 2]!, l = leader[i]!
    if (l >= 0 && (i !== KEEPER || (t >= MEET && t < DUSK))) {
      // walks beside somebody: a place a little to the side of them, taken in long easy steps
      const q = oW + l * W, [side, back] = who.follow!; let gx = s[q]! + s[q + HZ]! * side + s[q + HX]! * back, gz = s[q + 2]! - s[q + HX]! * side + s[q + HZ]! * back
      clear(gx, gz, girth[i]! + .04); gx = SX; gz = SZ; if (wet(gx, gz, .3)) { gx += outX; gz += outZ } // where nobody can stand is no place to make for
      const dx = gx - px, dz = gz - pz, d = Math.sqrt(dx * dx + dz * dz)
      let want = s[q + GO]! * .9 + (d - .12) * 1.8; if (want > who.pace) want = who.pace; if (want < 0 || d < .1) want = 0
      if (want > .12 && d > .02) { steer(s, i, dx / d, dz / d, d, l); want *= SLOW } else { SX = d > .001 ? dx / d : 0; SZ = d > .001 ? dz / d : 0 }
      if (want > .12 && d > .02) turn(s, o, SX, SZ, .08); else turn(s, o, s[q + HX]!, s[q + HZ]!, .05)
      s[o + GO] += (want - s[o + GO]!) * .09
      const v = s[o + GO]! * DT; if (d > .001) { const m = d < v ? d : v; s[o] += SX * m * .12 + s[o + HX]! * m * .88; s[o + 2] += SZ * m * .12 + s[o + HZ]! * m * .88 }
      s[o + DIST] += v; s[o + ACT] *= .92
    } else {
      const n = (s[o + WAY]! | 0) % way.length, to = way[n]!, at = way[(n + way.length - 1) % way.length]!
      const held = s[o + WAIT]! > 0 || (at.until !== undefined && t < at.until)
      if (s[o + WAIT]! > 0) s[o + WAIT]!--
      if (held) {
        s[o + ACT] += ((at.act ? 1 : 0) - s[o + ACT]!) * .05
        if (at.face) { const dx = at.face[0] - px, dz = at.face[1] - pz, d = Math.sqrt(dx * dx + dz * dz) + 1e-9; turn(s, o, dx / d, dz / d, .055) } else s[o + TURN] *= .9
        s[o + GO] *= .84; s[o] += s[o + HX]! * s[o + GO]! * DT * .3; s[o + 2] += s[o + HZ]! * s[o + GO]! * DT * .3
      } else if (s[o + ACT]! > .06) { s[o + ACT] *= .93; s[o + GO] *= .84 } // done with it first, then off
      else {
        const dx = to.x - px, dz = to.z - pz, d = Math.sqrt(dx * dx + dz * dz) + 1e-9, stops = to.wait !== undefined || to.until !== undefined
        steer(s, i, dx / d, dz / d, d, i === 15 ? 16 : i === 0 && t >= MEET && t < DUSK ? 1 : -1)
        turn(s, o, SX, SZ, kid ? .12 : .07)
        const facing = s[o + HX]! * SX + s[o + HZ]! * SZ
        let want = who.pace * (facing < .25 ? .25 : facing); if (stops && d < who.pace * .5) want *= .25 + 1.5 * d / who.pace
        want *= SLOW
        s[o + GO] += (want - s[o + GO]!) * (kid ? .09 : .06)
        const v = s[o + GO]! * DT
        // he goes where he faces, more than where he is bound: so a corner is a curve
        s[o] += (s[o + HX]! * .9 + SX * .1) * v; s[o + 2] += (s[o + HZ]! * .9 + SZ * .1) * v; s[o + DIST] += v
        // when somebody stands on the very spot, near it will do, and the longer it takes the less near
        if (d < 1.6 || SLOW < .5) s[o + LATE]!++
        const late = s[o + LATE]! - 110
        if (d < (stops ? .07 : kid ? .75 : .4) + (late > 0 ? late > 100 ? .6 : late * .006 : 0)) { s[o + WAY]!++; s[o + WAIT] = to.wait ?? 0; s[o + LATE] = 0 }
      }
    }
  }
  apart(s)
  for (let i = 0; i < PEOPLE; i++) {
    const o = oW + i * W, who = people[i]!, kid = i === 3 || i === 4, px = was[i * 2]!, pz = was[i * 2 + 1]!
    if (who.ride) continue
    if (who.y === undefined) s[o + 1] += (floor(s[o]!, s[o + 2]!) - s[o + 1]!) * .2
    // the legs go as fast as the ground passes: whoever is held up does not tread on the spot
    const mx = s[o]! - px, mz = s[o + 2]! - pz, real = Math.sqrt(mx * mx + mz * mz) / DT * 1.15 + .1
    if (s[o + GO]! > real) s[o + GO] += (real - s[o + GO]!) * .25
    feet(s, o, kid)
    // cloth hangs back when they set off and swings on when they stop
    const vx = (s[o]! - px) / DT, vz = (s[o + 2]! - pz) / DT
    s[o + CVX] += ((-vx * .085 - s[o + CX]!) * 70 - s[o + CVX]! * 7) * DT; s[o + CVZ] += ((-vz * .085 - s[o + CZ]!) * 70 - s[o + CVZ]! * 7) * DT
    s[o + CX] += s[o + CVX]! * DT; s[o + CZ] += s[o + CVZ]! * DT
  }
}

function light(s: Float64Array) {
  const x = s[oW + KEEPER * W]!, z = s[oW + KEEPER * W + 2]!
  for (let i = 0; i < LAMPS; i++) {
    const [lx, lz] = lamps[i]!, dx = x - lx, dz = z - lz
    if (s[oL + i]! > 0) { if (s[oL + i]! < 1) s[oL + i] = Math.min(1, s[oL + i]! + .02) }
    else if (s[TICK]! > DUSK && dx * dx + dz * dz < 2.2) s[oL + i] = .02
  }
}

/// The flock goes round a point that itself goes round. Twice in the day it comes down for the seed; a person who walks through it sends it up.
const SEED: [number, number] = [-7.4, 4.35]
function fly(s: Float64Array) {
  const t = s[TICK]! | 0, home = t > 7300, fed = !home && t > 260 && t % 2350 < 1500
  const g = oB
  let mx = 0, my = 0, mz = 0, up = 1e-9
  for (let i = 0; i < BIRDS; i++) if (s[g + i * B + 6]! !== 2) { mx += s[g + i * B]!; my += s[g + i * B + 1]!; mz += s[g + i * B + 2]!; up++ }
  mx /= up; my /= up; mz /= up
  let fright = 0
  for (let j = 0; j < PEOPLE; j++) if (j !== FEEDER) { const p = oW + j * W, dx = s[p]! - SEED[0], dz = s[p + 2]! - SEED[1]; if (dx * dx + dz * dz < 2.4 && s[p + 1]! < 1) fright = 1 }
  for (let i = 0; i < BIRDS; i++) {
    const o = oB + i * B, x = s[o]!, y = s[o + 1]!, z = s[o + 2]!
    if (s[o + 7]! > 0) s[o + 7]!--
    if (s[o + 6] === 2) { // on the grass: it pecks, and now and then hops
      if (!fed || fright || (t + i * 37) % 1900 === 0) { s[o + 6] = 0; s[o + 7] = 260 + i * 7; s[o + 4] = 2.6; const l = Math.sqrt((x + 5.3) * (x + 5.3) + (z - 4.4) * (z - 4.4)) + .1; s[o + 3] = (x + 5.3) / l * 2; s[o + 5] = (z - 4.4) / l * 2 + .6; continue }
      if ((t + i * 13) % 71 === 0) { const r = draw(s), a = unit(r), b = unit(r >>> 9), l = Math.sqrt(a * a + b * b) + .1; s[o + 3] = a / l * .5; s[o + 5] = b / l * .5; s[o + 7] = 14 }
      if (s[o + 7]! > 0) { s[o] += s[o + 3]! * DT * 1.3; s[o + 2] += s[o + 5]! * DT * 1.3 }
      s[o + 1] = floor(s[o]!, s[o + 2]!)
      continue
    }
    let ax, ay, az, fast = 4.2, near = 1.7
    if (fed && !fright && s[o + 7]! <= 0) { // coming down: each has a place of its own
      const a = (i * 7 % BIRDS) / BIRDS - .5, b = (i * 13 % BIRDS) / BIRDS - .5, gx = SEED[0] + a * 4.8, gz = SEED[1] + b * 1.9, dx = gx - x, dz = gz - z, d = Math.sqrt(dx * dx + dz * dz)
      const gy = floor(gx, gz), high = d * .55 + gy
      ax = dx * 1.5 - s[o + 3]! * 1.1; az = dz * 1.5 - s[o + 5]! * 1.1; ay = (high - y) * 3 - s[o + 4]! * 1.8
      fast = d < 2.6 ? 1 + d : 4.2; near = .3
      if (d < .3 && y < gy + .3) { s[o + 6] = 2; s[o + 1] = gy; s[o + 3] = s[o + 3]! * .1; s[o + 5] = s[o + 5]! * .1; s[o + 4] = 0; s[o + 7] = 0; continue }
    } else {
      const r = Math.sqrt(x * x + z * z) + 1e-9, want = home ? 5 : 10.5
      ax = -z / r * 2.4 - x / r * (r - want) * .9 + (mx - x) * .35; az = x / r * 2.4 - z / r * (r - want) * .9 + (mz - z) * .35
      ay = ((home ? 26 : 9.6) - y) * (home ? .08 : .5) + (my - y) * .2
    }
    // half of the others this tick, the other half the next
    for (let j = (t + i) % 2; j < BIRDS; j += 2) if (j !== i) {
      const p = oB + j * B, dx = x - s[p]!, dy = y - s[p + 1]!, dz = z - s[p + 2]!, d2 = dx * dx + dy * dy + dz * dz + .01
      if (d2 < near) { ax += dx / d2 * 3; ay += dy / d2 * 2.2; az += dz / d2 * 3 }
    }
    s[o + 3] += ax * DT; s[o + 4] += ay * DT; s[o + 5] += az * DT
    const v = Math.sqrt(s[o + 3]! * s[o + 3]! + s[o + 4]! * s[o + 4]! + s[o + 5]! * s[o + 5]!) + 1e-9, k = 1 + (fast / v - 1) * .06
    s[o + 3] *= k; s[o + 4] *= k; s[o + 5] *= k
    s[o] += s[o + 3]! * DT; s[o + 1] += s[o + 4]! * DT; s[o + 2] += s[o + 5]! * DT
    if (s[o + 1]! < .3) s[o + 1] = .3
  }
  for (let i = 0; i < KITES; i++) {
    const o = oK + i * K
    if (t % 90 === i * 45) { const r = draw(s); s[o + 3] += unit(r) * 1.5; s[o + 4] += unit(r >>> 7) * .9; s[o + 5] += unit(r >>> 13) * 1.2 }
    const hx = -4 + i * 6.4, hy = 11.6 + i * 1.5, hz = -12 + i * 1.5
    s[o + 3] += ((hx - s[o]!) * .7 - s[o + 3]! * .35) * DT; s[o + 4] += ((hy - s[o + 1]!) * .7 - s[o + 4]! * .35) * DT; s[o + 5] += ((hz - s[o + 2]!) * .7 - s[o + 5]! * .35) * DT
    s[o] += s[o + 3]! * DT; s[o + 1] += s[o + 4]! * DT; s[o + 2] += s[o + 5]! * DT
  }
  // two boats, out to the bridge and back
  for (let i = 0; i < BOATS; i++) {
    const o = oV + i * V, a = s[o]!, far = 8.7, near = 5.7
    if (a > far) s[o + 2] = -1; if (a < near) s[o + 2] = 1
    s[o + 1] += (s[o + 2]! * .34 - s[o + 1]!) * .012
    s[o] += s[o + 1]! * DT
  }
}

/// At night the traveller sets lamps on the water. They go out along the four channels.
function float(s: Float64Array) {
  const t = s[TICK]! | 0
  for (let i = 0; i < DIYAS; i++) {
    const o = oY + i * Y
    if (s[o + 4] === 0) {
      if (t > 7700 + i * 85) {
        const r = draw(s), side = i % 4, off = unit(r) * .5
        s[o] = side === 0 ? 2.2 : side === 1 ? -2.2 : off; s[o + 1] = side === 2 ? 2.2 : side === 3 ? -2.2 : off
        s[o + 2] = side === 0 ? .3 : side === 1 ? -.3 : 0; s[o + 3] = side === 2 ? .3 : side === 3 ? -.3 : 0
        s[o + 4] = .01
      }
      continue
    }
    if (s[o + 4]! < 1) s[o + 4] = Math.min(1, s[o + 4]! + .01)
    if (t % 60 === i * 2) { const r = draw(s); s[o + 2] += unit(r) * .03; s[o + 3] += unit(r >>> 8) * .03 }
    s[o] += s[o + 2]! * DT; s[o + 1] += s[o + 3]! * DT
    const alongX = i % 4 < 2, a = alongX ? o : o + 1, c = alongX ? o + 1 : o
    if (s[c]! > .6) { s[c] = .6; s[c + 2] *= -.5 }
    if (s[c]! < -.6) { s[c] = -.6; s[c + 2] *= -.5 }
    // a boat's side turns them
    if (i % 4 === 0 || i % 4 === 2) { const q = oV + (i % 4 ? V : 0), near = s[a]! - s[q]!; if (near < 1.3 && near > -1.3) { const e = s[c]! < 0 ? -.75 : .75; s[c] += (e - s[c]!) * .02 } }
    if (s[a]! > 12.2 || s[a]! < -12.2) { s[a + 2] = 0; s[a] = s[a]! > 0 ? 12.2 : -12.2 }
  }
}

export function tick(s: Float64Array) {
  drift(s); physics(s); walk(s); light(s); fly(s); float(s)
  // the swing under the tree: a pendulum, near enough, kept going by the child on it
  s[oS + 1] += -s[oS]! * 3.1 * DT; s[oS] += s[oS + 1]! * DT
  s[TICK]!++
}

/// Every bit of the state, into sixty-four.
export function hash(s: Float64Array): string {
  const w = new Uint32Array(s.buffer, s.byteOffset, s.length * 2)
  let a = 0x811c9dc5, b = 0x9e3779b9
  for (let i = 0; i < w.length; i++) {
    a = Math.imul(a ^ w[i]!, 0x01000193); a ^= a >>> 15
    b = Math.imul(b ^ w[i]!, 0x85ebca6b); b ^= b >>> 13; b = (b + a) | 0
  }
  return ((a >>> 0).toString(16).padStart(8, "0") + (b >>> 0).toString(16).padStart(8, "0"))
}
