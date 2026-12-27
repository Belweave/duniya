/// The people, as they are drawn. A figure is read off the state: where the feet stand, how fast it goes, how its cloth
/// trails. Legs and arms are two bones each, bent so that the foot and the hand are where they have to be.
import type { Batch } from "./gl"
import type { Shape } from "./mesh"
import { ACT, CX, CZ, Do, floor, FOOT, FX, FZ, GO, HX, HZ, LX, LZ, oK, oS, oW, people, RX, RZ, stride, TICK, TURN, U, WAY } from "./sim"

const lin = (h: string) => [1, 3, 5].map(i => (parseInt(h.slice(i, i + 2), 16) / 255) ** 2.2)
const INK = lin("#141433"), GOLD = lin("#ffb627"), CREAM = lin("#fff1da"), BLOOD = lin("#c20f28"), LAPIS = lin("#2a46a8"), TURQ = lin("#17a398"), CORAL = lin("#f0603f"), ROSE = lin("#f3909c"), GREEN = lin("#1f7d53"), NIGHT = lin("#1b2360"), WOOD = lin("#7a4128"), PLUM = lin("#7a1f4f"), GREY = lin("#e9e2dc"), BRASS = lin("#e09a2b"), LEAF = lin("#79b35a")
const SKIN = ["#a8623d", "#8a4b2d", "#7a4128", "#b8744a", "#9a5736", "#c08257"].map(lin)

type Wear = {
  k: number; skin: number[]; coat: number[]; trim: number[]; legs: number[]; shoe: number[]
  /// How far down what they wear hangs, from the hip: 0 is a vest, .42 the knee, .8 the ankle.
  long: number; wide: number; top: "turban" | "cap" | "brim" | "hood" | "hair" | "bun" | "braid"; wrap: number[]; hair?: number[]; beard?: number[]
  vest?: number[]; sash?: number[]; shawl?: number[]; thick?: number
}
export const wear: Wear[] = [
  { k: 1.12, skin: SKIN[0]!, coat: BLOOD, trim: GOLD, legs: CREAM, shoe: WOOD, long: .5, wide: .29, top: "turban", wrap: GOLD, hair: INK, sash: GOLD, shawl: LAPIS },
  { k: 1.16, skin: SKIN[2]!, coat: LAPIS, trim: CREAM, legs: CREAM, shoe: WOOD, long: .62, wide: .27, top: "turban", wrap: CREAM, beard: GREY, vest: NIGHT, sash: CORAL },
  { k: 1.1, skin: SKIN[1]!, coat: CREAM, trim: CORAL, legs: CREAM, shoe: WOOD, long: .3, wide: .25, top: "brim", wrap: GOLD, vest: GREEN, thick: 1.5, beard: INK },
  { k: .8, skin: SKIN[3]!, coat: TURQ, trim: GOLD, legs: ROSE, shoe: BLOOD, long: .4, wide: .33, top: "braid", wrap: INK, hair: INK },
  { k: .76, skin: SKIN[4]!, coat: CORAL, trim: CREAM, legs: LAPIS, shoe: WOOD, long: .24, wide: .23, top: "cap", wrap: CREAM, hair: INK },
  { k: 1.1, skin: SKIN[1]!, coat: CREAM, trim: BLOOD, legs: NIGHT, shoe: WOOD, long: .46, wide: .25, top: "turban", wrap: BLOOD, vest: BLOOD, hair: INK },
  { k: 1.04, skin: SKIN[2]!, coat: PLUM, trim: GOLD, legs: PLUM, shoe: WOOD, long: .78, wide: .27, top: "bun", wrap: INK, hair: INK, shawl: ROSE },
  { k: .92, skin: SKIN[0]!, coat: GOLD, trim: BLOOD, legs: CREAM, shoe: WOOD, long: .4, wide: .25, top: "cap", wrap: BLOOD, hair: INK },
  { k: 1.05, skin: SKIN[3]!, coat: ROSE, trim: BLOOD, legs: ROSE, shoe: GOLD, long: .78, wide: .31, top: "hood", wrap: BLOOD, hair: INK, shawl: BLOOD },
  { k: 1.06, skin: SKIN[1]!, coat: TURQ, trim: GOLD, legs: TURQ, shoe: GOLD, long: .78, wide: .31, top: "hood", wrap: GOLD, hair: INK, shawl: GOLD },
  { k: 1.06, skin: SKIN[5]!, coat: GOLD, trim: BLOOD, legs: GOLD, shoe: BLOOD, long: .78, wide: .33, top: "hood", wrap: CORAL, hair: INK, shawl: CORAL },
  { k: 1.06, skin: SKIN[2]!, coat: BLOOD, trim: GOLD, legs: BLOOD, shoe: WOOD, long: .78, wide: .27, top: "bun", wrap: INK, hair: INK, shawl: TURQ },
  { k: 1.08, skin: SKIN[0]!, coat: CREAM, trim: LAPIS, legs: CREAM, shoe: WOOD, long: .5, wide: .27, top: "turban", wrap: ROSE, beard: GREY, vest: LAPIS },
  { k: .74, skin: SKIN[4]!, coat: ROSE, trim: LAPIS, legs: LAPIS, shoe: BLOOD, long: .4, wide: .31, top: "braid", wrap: INK, hair: INK },
  { k: 1.06, skin: SKIN[2]!, coat: CREAM, trim: TURQ, legs: LAPIS, shoe: WOOD, long: .22, wide: .24, top: "turban", wrap: CORAL, hair: INK, beard: INK },
  { k: 1.12, skin: SKIN[5]!, coat: GREEN, trim: GOLD, legs: CREAM, shoe: BLOOD, long: .56, wide: .3, top: "turban", wrap: ROSE, hair: INK, sash: ROSE },
  { k: 1.05, skin: SKIN[3]!, coat: LAPIS, trim: GOLD, legs: LAPIS, shoe: GOLD, long: .78, wide: .3, top: "hood", wrap: GOLD, hair: INK, shawl: GOLD },
]
export const names = ["traveller", "keeper", "gardener", "child-1", "child-2", "tea-seller", "sweeper", "kite-flyer", "friend-1", "friend-2", "bird-feeder", "water-carrier", "old-man", "child-on-the-swing", "boatman", "walker-1", "walker-2"]
export const SEAT = .5

/// A place and three directions: left, up, ahead, and where it is. All the work below is done in a few of these.
type Frame = Float64Array
const frame = (): Frame => new Float64Array(12)
let B: Batch, thing = 0, ID = 0
export function to(b: Batch) { B = b }
export function write(shape: Shape, r0: number, r1: number, r2: number, r3: number, r4: number, r5: number, r6: number, r7: number, r8: number, x: number, y: number, z: number, c: number[], id: number, mat: number, p1: number, p2: number, th: number) {
  const [d, o] = B.next(shape)
  d[o] = r0; d[o + 1] = r1; d[o + 2] = r2; d[o + 3] = x; d[o + 4] = r3; d[o + 5] = r4; d[o + 6] = r5; d[o + 7] = y; d[o + 8] = r6; d[o + 9] = r7; d[o + 10] = r8; d[o + 11] = z
  d[o + 12] = c[0]!; d[o + 13] = c[1]!; d[o + 14] = c[2]!; d[o + 15] = mat; d[o + 16] = id / 255; d[o + 17] = th / 255; d[o + 18] = p1; d[o + 19] = p2
}
/// Puts a shape at a place in a frame.
function put(shape: Shape, m: Frame, a: number, b: number, c: number, sx: number, sy: number, sz: number, col: number[], part: number, mat = 0, p1 = 0, p2 = 0) {
  write(shape, m[0]! * sx, m[3]! * sy, m[6]! * sz, m[1]! * sx, m[4]! * sy, m[7]! * sz, m[2]! * sx, m[5]! * sy, m[8]! * sz,
    m[9]! + m[0]! * a + m[3]! * b + m[6]! * c, m[10]! + m[1]! * a + m[4]! * b + m[7]! * c, m[11]! + m[2]! * a + m[5]! * b + m[8]! * c, col, ID + part, mat, p1, p2, thing)
}
/// A shape that runs from one point to another, its front towards a hint.
export function between(shape: Shape, ax: number, ay: number, az: number, bx: number, by: number, bz: number, rx: number, rz: number, fx: number, fy: number, fz: number, col: number[], part: number, mat = 0, p1 = 0, p2 = 0) {
  const x = bx - ax, y = by - ay, z = bz - az, l2 = x * x + y * y + z * z || 1e-9, d = (fx * x + fy * y + fz * z) / l2
  let u = fx - x * d, v = fy - y * d, w = fz - z * d; const l = 1 / (Math.sqrt(u * u + v * v + w * w) || 1e-9), k = 1 / Math.sqrt(l2)
  u *= l; v *= l; w *= l
  write(shape, (y * w - z * v) * k * rx, x, u * rz, (z * u - x * w) * k * rx, y, v * rz, (x * v - y * u) * k * rx, z, w * rz, ax, ay, az, col, ID + part, mat, p1, p2, thing)
}
/// A frame turned: round its own up, then nodding forward, then over to a side.
function turned(o: Frame, m: Frame, yaw: number, nod: number, roll: number) {
  const cy = Math.cos(yaw), sy = Math.sin(yaw), cn = Math.cos(nod), sn = Math.sin(nod), cr = Math.cos(roll), sr = Math.sin(roll)
  for (let i = 0; i < 3; i++) {
    const r = m[i]! * cy - m[6 + i]! * sy, f = m[i]! * sy + m[6 + i]! * cy, u = m[3 + i]!
    const u1 = u * cn + f * sn, f1 = f * cn - u * sn
    o[i] = r * cr + u1 * sr; o[3 + i] = u1 * cr - r * sr; o[6 + i] = f1
  }
}
let X = 0, Y = 0, Z = 0
function at(m: Frame, a: number, b: number, c: number) { X = m[9]! + m[0]! * a + m[3]! * b + m[6]! * c; Y = m[10]! + m[1]! * a + m[4]! * b + m[7]! * c; Z = m[11]! + m[2]! * a + m[5]! * b + m[8]! * c }
function set(o: Frame, m: Frame, a: number, b: number, c: number) { at(m, a, b, c); o[9] = X; o[10] = Y; o[11] = Z }
let JX = 0, JY = 0, JZ = 0, EX = 0, EY = 0, EZ = 0
/// Two bones from a to c. Leaves the joint in J and the end in E: the end is c, or as near as the bones reach.
function reach(ax: number, ay: number, az: number, cx: number, cy: number, cz: number, l1: number, l2: number, px: number, py: number, pz: number) {
  let x = cx - ax, y = cy - ay, z = cz - az, d = Math.sqrt(x * x + y * y + z * z) || 1e-6; x /= d; y /= d; z /= d
  const most = (l1 + l2) * .998; if (d > most) d = most
  EX = ax + x * d; EY = ay + y * d; EZ = az + z * d
  const k = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - k * k)), q = px * x + py * y + pz * z
  let u = px - x * q, v = py - y * q, w = pz - z * q; const l = 1 / (Math.sqrt(u * u + v * v + w * w) || 1e-6); u *= l; v *= l; w *= l
  JX = ax + x * k + u * h; JY = ay + y * k + v * h; JZ = az + z * k + w * h
}
const mix = (a: number, b: number, f: number) => a + (b - a) * f
const smooth = (a: number, b: number, x: number) => { const f = Math.min(1, Math.max(0, (x - a) / (b - a))); return f * f * (3 - 2 * f) }

/// How far a knee pushes the cloth that hangs over it, in the skirt's own measure.
const push = (knee: number, r: number, long: number) => { const q = knee / r * 1.3 + (knee > 0 ? .12 : 0); void long; return q > 2.4 ? 2.4 : q < -1 ? -1 : q }

const root = frame(), hip = frame(), chest = frame(), head = frame(), foot = frame(), tool = frame(), hand = [0, 0, 0, 0, 0, 0], knees = [0, 0, 0, 0, 0, 0]
/// A point the page wants somebody to look at, and how much: x, y, z, weight for each person. It is for the eye alone.
export type Gaze = Float32Array
/// Where the traveller's lamp hangs and the kites' strings are held, for whoever draws those.
export const held = { lamp: [0, 0, 0], kite: [0, 0, 0] }

export function figure(b: Batch, s: Float64Array, i: number, th: number, gaze: Gaze | null, night: number) {
  B = b; thing = th; ID = 2 + i * 14
  const o = oW + i * stride.W, who = people[i]!, w = wear[i]!, k = w.k, kid = k < .9, t = s[TICK]! / 60, ph = i * 1.93
  const way = who.ways[(s[o + WAY]! + who.ways.length - 1) % who.ways.length]!, act = who.ride ? who.ways[0]!.act! : way.act ?? Do.Stand
  let a = s[o + ACT]!; a = who.ride ? 1 : a * a * (3 - 2 * a)
  const is = (d: Do) => act === d ? a : 0
  const sit = is(Do.Sit), row = is(Do.Row), swing = is(Do.Swing), kneel = is(Do.Kneel), hop = is(Do.Hop), kite = is(Do.Kite), sweep = is(Do.Sweep), water = is(Do.Water), low = Math.max(sit, row, swing)
  const v = s[o + GO]!, hx = s[o + HX]!, hz = s[o + HZ]!, run = kid ? smooth(1.2, 2.4, v) : 0
  root[0] = hz; root[1] = 0; root[2] = -hx; root[3] = 0; root[4] = 1; root[5] = 0; root[6] = hx; root[7] = 0; root[8] = hz
  let x = s[o]!, y = s[o + 1]!, z = s[o + 2]!
  const L1 = .43 * k, L2 = .42 * k, ANK = .075 * k, legs = L1 + L2

  // ---- where the feet are
  const sw = s[o + U]! > 0 ? s[o + FOOT]! : -1, u = Math.min(1, s[o + U]! / .84)
  let lx = s[o + LX]!, lz = s[o + LZ]!, rx = s[o + RX]!, rz = s[o + RZ]!
  let ly = who.y ?? floor(lx, lz), ry = who.y ?? floor(rx, rz)
  let up = 0
  if (hop > .01) { const h = (t * 1.9 + ph) % 1, j = h < .62 ? h / .62 : 0; up = 4 * j * (1 - j) * .34 * k * hop; ly += up; ry += up }
  const from = sw < 0 ? 0 : floor(s[o + FX]!, s[o + FZ]!)
  const lift = 4 * u * (1 - u) * (.075 + .16 * run + .02 * v) * k
  if (sw === 0) ly = mix(from, ly, u) + lift; else if (sw === 1) ry = mix(from, ry, u) + lift
  const lf = (lx - x) * hx + (lz - z) * hz, rf = (rx - x) * hx + (rz - z) * hz // ahead of the body, or behind it

  // ---- the hips: as high as the leg that stands lets them be, so the walk rises and falls by itself
  const mid = Math.min(.09, .5 * ((kid ? .1 + v * .08 : .17 + v * .155) ** 2)) * Math.min(1, v) // half of the rise is taken up in the knees
  const tall = (fx: number, fz: number, fy: number) => fy + ANK + Math.sqrt(Math.max(.1, (legs * .985) ** 2 - .5 * ((fx - x) ** 2 + (fz - z) ** 2) - mid))
  const hl = tall(lx, lz, sw === 0 ? floor(lx, lz) + up : ly), hr = tall(rx, rz, sw === 1 ? floor(rx, rz) + up : ry), turnover = sw < 0 ? .5 : smooth(.7, 1, u)
  let hy = sw < 0 ? Math.min(hl, hr) : sw === 0 ? mix(hr, Math.min(hl, hr), turnover) : mix(hl, Math.min(hl, hr), turnover)
  hy -= (.012 + .012 * v) * k + run * (.05 - .07 * Math.sin(u * Math.PI)) * k
  if (hop > .01) { const h = (t * 1.9 + ph) % 1; hy -= hop * .16 * k * (h > .62 ? Math.sin((h - .62) / .38 * Math.PI) : 0) }
  const breath = Math.sin(t * 1.5 + ph)
  let back = 0, seat = SEAT
  if (swing) { const g = s[oS]!; x = 9.1; y = 3.3 - Math.cos(g) * 2.6 - .5; z = -4 + Math.sin(g) * 2.6; root[0] = 1; root[1] = 0; root[2] = 0; root[6] = 0; root[8] = 1; root[4] = Math.cos(g * .8); root[5] = -Math.sin(g * .8); root[7] = Math.sin(g * .8); root[8] = Math.cos(g * .8); seat = .56 }
  if (row) seat = .24
  if (low) { hy = mix(hy, y + seat + .09 * k, low); back = sit * .3 }
  if (kneel) { hy = mix(hy, y + .46 * k, kneel); back = kneel * .06 }
  hy -= (water * .05 + sweep * .1) * k
  const shift = sw < 0 ? Math.sin(t * .33 + ph) * .022 * (1 - low) : (sw === 0 ? -1 : 1) * Math.sin(u * Math.PI) * .026
  const twist = Math.max(-.5, Math.min(.5, (rf - lf) * .42 / k)) * (1 - low)
  // the string of the kite pulls: they lean away from it, and give when it tugs
  const tug = kite ? s[oK + 4]! * .16 + s[oK + 3]! * .1 : 0
  hip[9] = x + hz * shift * k - hx * back * k; hip[10] = hy; hip[11] = z - hx * shift * k - hz * back * k
  turned(hip, root, twist * .35, low ? -.06 * low : .02, sw < 0 ? shift * 1.6 : (sw === 0 ? 1 : -1) * Math.sin(u * Math.PI) * -.05)
  const nod = .035 + v * (kid ? .085 : .045) + breath * .008 + sweep * (.5 + Math.sin(t * 2.6 + ph) * .05) + water * .34 + kneel * .42 - kite * (.2 + tug) + row * (.12 + Math.sin(t * 1.5) * .2) + sit * .05 + swing * -.1 + is(Do.Feed) * .06
  turned(chest, hip, -twist * .9 + sweep * Math.sin(t * 2.6 + ph) * .28 + (i === 12 ? .1 * Math.sin(t * .2) : 0), nod * .8, -s[o + TURN]! * v * 1.1)
  set(chest, hip, 0, .13 * k, 0)

  // ---- the look: about, at each other, at whatever the page points out
  let look = Math.sin(t * .31 + ph) * .55 * smooth(.2, .7, Math.abs(Math.sin(t * .17 + ph * 2))) + Math.sin(t * .83 + ph * 3) * .06, tilt = .02 + Math.sin(t * .23 + ph) * .07
  look *= 1 - run * .8
  if (sit && i !== 12) look = (i === 8 ? .75 : -.75) * (.75 + .25 * Math.sin(t * .4 + ph)) ; if (act === Do.Watch) tilt -= .16 * a
  if (i === 1 && v > .3 && s[TICK]! < 6450) look = .7 * smooth(-.2, .5, Math.sin(t * .5)) // the keeper talks to the traveller
  if (i === 0 && v > .3 && s[TICK]! > 4500 && s[TICK]! < 6450) look = -.62 * smooth(-.1, .6, Math.sin(t * .5 + 1.4))
  if (sweep) { look *= 1 - sweep; tilt += .2 * sweep } if (water) tilt += .3 * water; if (kneel) { look *= 1 - kneel; tilt += .1 * kneel }
  if (kite) { look = mix(look, .1, kite); tilt = mix(tilt, -.62, kite) } if (i === 11) { look *= .35; tilt = 0 }
  set(head, chest, 0, .462 * k, .02 * k)
  if (gaze && gaze[i * 4 + 3]! > .001) {
    const g = gaze[i * 4 + 3]!, dx = gaze[i * 4]! - head[9]!, dy = gaze[i * 4 + 1]! - head[10]! - .1 * k, dz = gaze[i * 4 + 2]! - head[11]!
    const ahead = dx * chest[6]! + dz * chest[8]!, aside = dx * chest[0]! + dz * chest[2]!, yaw = Math.atan2(aside, ahead)
    look = mix(look, Math.max(-1.15, Math.min(1.15, yaw)), g); tilt = mix(tilt, Math.max(-.7, Math.min(.6, -Math.atan2(dy, Math.hypot(ahead, aside)))) , g)
  }
  turned(head, chest, look, tilt - nod * .7, -look * .06)

  // ---- legs
  const cloth = w.long > .7, thick = w.thick ?? 1, fwd = low * .2
  for (let e = 1; e >= -1; e -= 2) {
    let fx = e > 0 ? lx : rx, fy = e > 0 ? ly : ry, fz = e > 0 ? lz : rz, rel = (e > 0 ? lf : rf) / k
    const mine = sw === (e > 0 ? 0 : 1)
    let toe = mine ? (u < .5 ? .75 * Math.sin(u * 2 * Math.PI / 2 + .6) * (1 - u * 2) : -.32 * Math.sin((u - .5) * 2 * Math.PI)) * Math.min(1, v) : 0
    let heel = !mine && v > .05 ? smooth(.12, .42, -rel) : 0
    if (swing) { at(root, 0, 0, 0); const g = s[oS + 1]! * -.35; fx = x + e * .09 * k; fy = y + seat - .36 * k; fz = z + (.42 + g * .25) * k; toe = .3; heel = 0 }
    if (row) { fx = x + hx * .62 * k + hz * e * .13 * k; fz = z + hz * .62 * k - hx * e * .13 * k; fy = y + .06; toe = -.5 }
    if (kneel && e < 0) { fx -= hx * .5 * k * kneel; fz -= hz * .5 * k * kneel; heel = kneel }
    turned(foot, root, e * .12, toe + heel * .85, 0)
    // when the heel comes up, the foot turns about its toes
    foot[9] = fx + foot[6]! * 0; foot[10] = fy; foot[11] = fz
    const ax = fx + hx * heel * .06 * k, ay = fy + ANK + heel * .1 * k + Math.max(0, toe) * .06 * k, az = fz + hz * heel * .06 * k
    at(hip, e * .085 * k, -.03 * k, 0)
    const qx = X, qy = Y, qz = Z
    reach(qx, qy, qz, ax, ay, az, L1, L2, root[6]! + root[0]! * e * .16, root[7]! + low * .5, root[8]! + root[2]! * e * .16)
    const kx = JX, ky = JY, kz = JZ; { const q = e > 0 ? 0 : 3; knees[q] = kx; knees[q + 1] = ky; knees[q + 2] = kz }
    // under a coat only what shows below its hem is drawn, so that no knee ever comes through the cloth
    const cut = w.long && !low && !kneel ? hip[10]! - w.long * k + .045 * k : 1e9, bare = cloth ? w.skin : w.legs, part = e > 0 ? 0 : 1
    if (ky < cut && (!cloth || low)) { const f = qy > cut ? (qy - cut) / (qy - ky) : 0; between("thigh", qx + (kx - qx) * f, qy + (ky - qy) * f, qz + (kz - qz) * f, kx, ky, kz, .088 * k * thick, .092 * k * thick, root[6]!, root[7]!, root[8]!, w.legs, part) }
    if (!cloth || !low) { const f = ky > cut && ky > EY ? Math.min(.9, (ky - cut) / (ky - EY)) : 0; between("thigh", kx + (EX - kx) * f, ky + (EY - ky) * f, kz + (EZ - kz) * f, EX, EY, EZ, .064 * k * thick, .068 * k * thick, root[6]!, root[7]!, root[8]!, bare, part) }
    foot[9] = EX - foot[3]! * ANK * .35; foot[10] = EY - foot[4]! * ANK * .35; foot[11] = EZ - foot[5]! * ANK * .35
    put("shoe", foot, 0, -.0 * k, .055 * k, .1 * k, .1 * k, .25 * k, w.shoe, 2)
    if (e > 0) { hand[0] = (kx - hip[9]!) * hip[6]! + (kz - hip[11]!) * hip[8]! } else hand[1] = (kx - hip[9]!) * hip[6]! + (kz - hip[11]!) * hip[8]!
  }
  const kl = hand[0]!, kr = hand[1]!

  // ---- what is worn below the waist. It hangs from the hip, trails behind the walk, and each knee pushes it
  if (w.long) {
    const long = w.long * k, r = w.wide * k, cx = s[o + CX]! * (w.long + .35), cz = s[o + CZ]! * (w.long + .35)
    if (low || kneel) { // over the lap, and down from the knees
      const m = Math.max(low, kneel), [lx1, ly1, lz1, rx1, ry1, rz1] = knees as [number, number, number, number, number, number], mx = (lx1 + rx1) / 2, my = (ly1 + ry1) / 2, mz = (lz1 + rz1) / 2
      put("ball", hip, 0, .03 * k, 0, .37 * k, .27 * k, .3 * k, w.coat, 3)
      for (let e = 1; e >= -1; e -= 2) { at(hip, e * .075 * k, .01 * k, 0); between("thigh", X, Y, Z, e > 0 ? lx1 : rx1, e > 0 ? ly1 : ry1, e > 0 ? lz1 : rz1, .112 * k, .108 * k, root[6]!, root[7]! + .2, root[8]!, w.coat, 3) }
      at(hip, 0, -.0 * k, .02 * k); between("limb", X, Y, Z, mx, my - .01 * k, mz, .1 * k, .085 * k, root[6]!, root[7]! + .2, root[8]!, w.coat, 3)
      if (w.long > .35 && !kneel) { const down = Math.min(w.long - .3, .42) * k; between("skirt", mx, my + .12 * k, mz, mx - root[6]! * .05 * k, my + .12 * k + (down + .12 * k), mz - root[8]! * .05 * k, .21 * k * m, .13 * k, root[6]!, 0, root[8]!, w.coat, 3); between("hem", mx, my + .12 * k, mz, mx - root[6]! * .05 * k, my + .12 * k + (down + .12 * k), mz - root[8]! * .05 * k, .217 * k * m, .137 * k, root[6]!, 0, root[8]!, w.trim, 4) }
    } else {
      at(hip, 0, .13 * k, 0); const qx = X, qy = Y, qz = Z, ex = hip[9]! - hip[3]! * long + cx, ey = hip[10]! - long, ez = hip[11]! - hip[5]! * long + cz
      const p1 = push(kl, r, w.long), p2 = push(kr, r, w.long)
      between("skirt", qx, qy, qz, qx * 2 - ex, qy * 2 - ey, qz * 2 - ez, r, r * .82, root[6]!, 0, root[8]!, w.coat, 3, 10, p1, p2)
      between("hem", qx, qy, qz, qx * 2 - ex, qy * 2 - ey, qz * 2 - ez, r * 1.03, r * .85, root[6]!, 0, root[8]!, w.trim, 4, 10, p1, p2)
    }
  }

  // ---- the body
  const wide = (kid ? .158 : .172) * k, deep = (.108 + (i === 12 || i === 2 ? .02 : 0)) * k
  put("body", chest, 0, -.05 * k, 0, wide, (.46 + breath * .004) * k, deep, w.coat, 3)
  put("limb", chest, 0, .34 * k, .012 * k, .056 * k, .2 * k, .058 * k, w.skin, 5)
  if (w.vest) put("body", chest, 0, -.045 * k, -.006 * k, wide * 1.07, .43 * k, deep * 1.07, w.vest, 6)
  if (w.sash) { put("ring", chest, 0, .0, 0, wide * .92, .085 * k, deep * 1.12, w.sash, 7); at(chest, wide * .62, .0, deep * .95); const ax = X, ay = Y, az = Z; between("cloth", ax, ay, az, ax * 2 - (ax + s[o + CX]! * .7), ay * 2 - (ay - .4 * k), az * 2 - (az + s[o + CZ]! * .7), .085 * k, .1 * k, root[6]!, root[7]!, root[8]!, w.sash, 7, 9, ph, .25 + v * .5) }
  if (w.shawl) { // over the one shoulder, across, and hanging behind
    const g = s[o + CX]! * .9, h = s[o + CZ]! * .9
    at(chest, .1 * k, .4 * k, -deep * .55); const ax = X, ay = Y, az = Z
    at(chest, .06 * k, -.12 * k, -deep * 1.5); between("cloth", ax, ay, az, ax * 2 - X - g, ay * 2 - Y, az * 2 - Z - h, .19 * k, .3 * k, -root[6]!, -root[7]!, -root[8]!, w.shawl, 8, 9, ph, .22 + v * .35)
    put("scarf", chest, 0, .37 * k, 0, wide * .9, .14 * k, deep * 1.5, w.shawl, 8)
  }

  // ---- the head
  const q = (kid ? 1.16 : 1) * k, H = .27 * q
  put("head", head, 0, .145 * q, .01 * k, H * .84, H, H * .92, w.skin, 5)
  for (let e = -1; e <= 1; e += 2) { put("bead", head, e * .048 * q, .155 * q, .108 * q, .024 * q, .034 * q, .018 * q, INK, 9); put("bead", head, e * .112 * q, .14 * q, .0, .03 * q, .06 * q, .045 * q, w.skin, 5) }
  if (w.beard) { put("beard", head, 0, .088 * q, .03 * q, H * .82, H * .62, H * .88, w.beard, 10); put("bead", head, 0, .117 * q, .13 * q, .1 * q, .026 * q, .04 * q, w.beard, 10) }
  if (w.hair) put("hair", head, 0, .15 * q, 0, H * .9, H * 1.0, H * .96, w.hair, 10)
  if (w.top === "turban") { put("turban", head, 0, .19 * q, -.004 * q, H * .9, H * .84, H * .92, w.wrap, 11); at(head, -.05 * q, .24 * q, -.12 * q); const ax = X, ay = Y, az = Z; between("cloth", ax, ay, az, ax - s[o + CX]! * .8, ay + .34 * k, az - s[o + CZ]! * .8, .09 * k, .16 * k, -head[6]!, -head[7]!, -head[8]!, w.wrap, 11, 9, ph + 2, .3 + v * .5) }
  else if (w.top === "cap") put("cap", head, 0, .215 * q, -.004 * q, H * .96, H * .72, H * 1.0, w.wrap, 11)
  else if (w.top === "brim") put("brim", head, 0, .2 * q, -.01 * q, .27 * k, .22 * k, .27 * k, w.wrap, 11)
  else if (w.top === "bun") put("ball", head, 0, .15 * q, -.15 * q, .13 * q, .13 * q, .12 * q, w.hair!, 10)
  else if (w.top === "hood") put("hood", head, 0, .15 * q, -.004 * q, H * .96, H * 1.06, H * 1.02, w.wrap, 11)
  if (w.top === "braid") { at(head, 0, .1 * q, -.125 * q); let ax = X, ay = Y, az = Z; for (let j = 0; j < 4; j++) { const f = (j + 1) / 4; const bx = ax + s[o + CX]! * .5 * f - hx * .012, by = ay - .085 * q * (1 - run * .35), bz = az + s[o + CZ]! * .5 * f - hz * .012; between("limb", ax, ay, az, bx, by, bz, (.036 - j * .004) * q, (.036 - j * .004) * q, root[6]!, 0, root[8]!, j === 3 ? w.trim : w.hair!, j === 3 ? 4 : 10); ax = bx; ay = by; az = bz } }

  // ---- arms. Each hand has a place, in the chest's own measure from the shoulder; the elbow finds its own
  const beat = Math.sin(t * 2.1 + ph) * smooth(-.3, .4, Math.sin(t * .45 + ph * 2)), run2 = .34 + run * .5
  hand[0] = .055; hand[1] = -.51 + .2 * run + Math.abs(rf - lf) * .04; hand[2] = .05 + rf / k * run2 + run * .16
  hand[3] = -.055; hand[4] = hand[1]!; hand[5] = .05 + lf / k * run2 + run * .16
  const go = (f: number, lxx: number, lyy: number, lzz: number, rxx: number, ryy: number, rzz: number) => { if (f <= 0) return; hand[0] = mix(hand[0]!, lxx, f); hand[1] = mix(hand[1]!, lyy, f); hand[2] = mix(hand[2]!, lzz, f); hand[3] = mix(hand[3]!, rxx, f); hand[4] = mix(hand[4]!, ryy, f); hand[5] = mix(hand[5]!, rzz, f) }
  go(is(Do.Talk), -.02, -.36 + beat * .03, .2, -.02 - beat * .06, -.27 + beat * .1, .3)
  go(is(Do.Watch), -.12, -.46, -.17, .12, -.45, -.18)
  if (sit) i === 12 ? go(sit, -.1, -.33, .3, .1, -.32, .32) : go(sit, -.03, -.36 + Math.max(0, beat) * .12, .3, .02, -.38 + Math.max(0, -beat) * .16, .28 + Math.max(0, -beat) * .08)
  go(is(Do.Feed), -.09, -.26, .23, .05 - .12 * smooth(.2, .9, Math.sin(t * 2.3)), -.24 + .06 * Math.sin(t * 2.3), .24 + .24 * smooth(.2, 1, Math.sin(t * 2.3)))
  go(water, -.08, -.38, .3, .08, -.32, .3)
  go(kneel, .0, -.4, .16, .06, -.42 + Math.sin(t * .9) * .03, .4)
  go(kite, -.08, -.02 + tug * .3, .34, .1, -.16 - tug * .4, .26)
  go(row, -.05, -.3 + Math.cos(t * 1.5) * .05, .33 + Math.sin(t * 1.5) * .12, .2, -.14 + Math.cos(t * 1.5) * .05, .3 + Math.sin(t * 1.5) * .12)
  go(swing, .1, -.03, .13, -.1, -.03, .13)
  go(hop, .12, .3 + Math.sin(t * 9) * .05, .1, -.12, .3 + Math.cos(t * 9) * .05, .1)
  go(is(Do.Wave), .055, -.5, .05, -.14 + Math.sin(t * 8) * .07, .36, .08)
  if (sweep) { const g = Math.sin(t * 2.6 + ph); go(sweep, -.12 - g * .08, -.34, .3, .06 - g * .1, -.46, .26) }
  // what is carried is held the whole way
  if (i === 1) { hand[3] = -.07; hand[4] = -.24; hand[5] = .25 + lf * .06 }
  if (i === 5) { hand[3] = -.05; hand[4] = .03; hand[5] = .2 }
  if (i === 11) { hand[3] = .02; hand[4] = .42; hand[5] = .02 }
  if (i === 15) { hand[3] = -.02; hand[4] = -.2; hand[5] = .24 }
  if (i === 0) { const c = night * (1 - kneel) ; hand[0] = mix(hand[0]!, .02, c); hand[1] = mix(hand[1]!, -.34, c); hand[2] = mix(hand[2]!, .27, c) }
  const wx: number[] = []
  for (let e = 0; e < 2; e++) {
    const g = e ? -1 : 1
    at(chest, g * wide * .97, .325 * k, 0); const ax = X, ay = Y, az = Z
    at(chest, g * wide * .97 + hand[e * 3]! * k, (.325 + hand[e * 3 + 1]!) * k, hand[e * 3 + 2]! * k)
    const py = hand[e * 3 + 1]! > .1 ? -.2 : -.35
    reach(ax, ay, az, X, Y, Z, .275 * k, .255 * k, chest[0]! * g * .55 - chest[6]! * .8 + chest[3]! * py, chest[1]! * g * .55 - chest[7]! * .8 + chest[4]! * py, chest[2]! * g * .55 - chest[8]! * .8 + chest[5]! * py)
    const jx = JX, jy = JY, jz = JZ, ex = EX, ey = EY, ez = EZ
    between("limb", ax, ay, az, jx, jy, jz, .058 * k, .062 * k, chest[6]!, chest[7]!, chest[8]!, w.coat, 12)
    between("limb", jx, jy, jz, mix(jx, ex, .8), mix(jy, ey, .8), mix(jz, ez, .8), .052 * k, .054 * k, chest[6]!, chest[7]!, chest[8]!, w.coat, 12)
    // the hand goes on in the line of the arm
    const f = 1 / (Math.hypot(ex - jx, ey - jy, ez - jz) || 1), dx = (ex - jx) * f, dy = (ey - jy) * f, dz = (ez - jz) * f
    between("limb", mix(jx, ex, .7), mix(jy, ey, .7), mix(jz, ez, .7), ex, ey, ez, .034 * k, .036 * k, chest[6]!, chest[7]!, chest[8]!, w.skin, 5)
    between("fist", ex - dx * .02 * k, ey - dy * .02 * k, ez - dz * .02 * k, ex + dx * .1 * k, ey + dy * .1 * k, ez + dz * .1 * k, .05 * k * g, .042 * k, chest[6]!, chest[7]!, chest[8]!, w.skin, 5)
    wx.push(ex + dx * .05 * k, ey + dy * .05 * k, ez + dz * .05 * k)
  }
  const [ax, ay, az, bx, by, bz] = wx as [number, number, number, number, number, number]
  carry(s, i, k, t, ax, ay, az, bx, by, bz, sweep, water, is(Do.Feed), ph, night)
}

/// What they have in their hands.
function carry(s: Float64Array, i: number, k: number, t: number, ax: number, ay: number, az: number, bx: number, by: number, bz: number, sweep: number, water: number, feed: number, ph: number, night: number) {
  const f = root, rod = (x: number, y: number, z: number, X: number, Y: number, Z: number, r: number, c: number[], part: number) => between("limb", x, y, z, X, Y, Z, r, r, f[6]!, .01, f[8]!, c, part)
  if (i === 0) { // the satchel, on a strap across; and at night a lamp
    at(chest, -.0, .37 * k, .02 * k); put("strap", chest, 0, .16 * k, 0, .185 * k, .3 * k, .128 * k, WOOD, 9)
    put("box", hip, -.2 * k, .0, -.03 * k + s[oW + CX]! * 0, .075 * k, .19 * k, .24 * k, BRASS, 9); put("box", hip, -.205 * k, .045 * k, -.03 * k, .085 * k, .1 * k, .25 * k, WOOD, 13)
    held.lamp[0] = ax; held.lamp[1] = ay - .24; held.lamp[2] = az
    if (night > .02) { rod(ax, ay, az, ax, ay - .13, az, .008, INK, 13); tool.set(root); tool[9] = ax; tool[10] = ay - .26; tool[11] = az; put("lantern", tool, 0, 0, 0, .17, .26, .17, GOLD, 12, 3, night) }
  }
  if (i === 1) { const lx = bx + f[6]! * .02, lz = bz + f[8]! * .02; rod(lx, by - 1.02 * k, lz, lx + f[6]! * .05, by + 1.15 * k, lz + f[8]! * .05, .021, WOOD, 13); tool.set(root); tool[9] = lx + f[6]! * .05; tool[10] = by + 1.14 * k; tool[11] = lz + f[8]! * .05; put("flame", tool, 0, 0, 0, .1, .2, .1, GOLD, 12, 3, .35 + .65 * night) }
  if (i === 5) { tool.set(root); tool[9] = bx; tool[10] = by + .05; tool[11] = bz; put("cyl", tool, 0, 0, 0, .46, .025, .46, BRASS, 13); put("pot", tool, -.02, .01, .02, .2, .24, .2, CREAM, 12); for (let j = 0; j < 4; j++) put("cap", tool, Math.cos(j * 1.1 + .6) * .17, .01, Math.sin(j * 1.1 + .6) * .17, .07, .13, .07, j & 1 ? TURQ : BLOOD, 9) }
  if (i === 6) { const g = Math.sin(t * 2.6 + ph), px = f[9]! + 0, x = s[oW + i * stride.W]! + f[6]! * .85 - f[0]! * g * .42 * sweep, z = s[oW + i * stride.W + 2]! + f[8]! * .85 - f[2]! * g * .42 * sweep; void px
    const gx = mix(bx + f[6]! * .1, x, sweep), gy = mix(by - .8, .12, sweep), gz = mix(bz + f[8]! * .1, z, sweep); rod(ax, ay, az, mix(ax, gx, .72), mix(ay, gy, .72), mix(az, gz, .72), .016, WOOD, 13); between("skirt", mix(ax, gx, .68), mix(ay, gy, .68), mix(az, gz, .68), mix(ax, gx, .36), mix(ay, gy, .36), mix(az, gz, .36), .11, .06, f[0]!, 0, f[2]!, GOLD, 12) }
  if (i === 2) { const mx = (ax + bx) / 2, my = (ay + by) / 2 - .13, mz = (az + bz) / 2; turned(tool, root, 0, water * .5, 0); tool[9] = mx; tool[10] = my; tool[11] = mz; put("cyl", tool, 0, 0, 0, .22, .26, .22, TURQ, 12); at(tool, 0, -.04, .08); const x = X, y = Y, z = Z; at(tool, 0, .14, .4); rod(x, y, z, X, Y, Z, .022, TURQ, 12)
    if (water > .6) for (let j = 0; j < 7; j++) { const g = (t * 1.9 + j / 7) % 1; write("bead", .035, 0, 0, 0, .07, 0, 0, 0, .035, X + f[6]! * g * .3 + Math.sin(j * 9) * .05, Y - g * g * (Y - .25), Z + f[8]! * g * .3 + Math.cos(j * 7) * .05, CREAM, ID + 9, 0, 0, 0, thing) } }
  if (i === 7) { held.kite[0] = (ax + bx) / 2; held.kite[1] = (ay + by) / 2; held.kite[2] = (az + bz) / 2; tool.set(root); tool[9] = bx; tool[10] = by; tool[11] = bz; put("cyl", tool, 0, 0, 0, .1, .2, .1, BLOOD, 13) }
  if (i === 10) { tool.set(root); tool[9] = ax; tool[10] = ay + .02; tool[11] = az; put("cap", tool, 0, .06, .02, .13, -.18, .13, BRASS, 13)
    const g = (t * 2.3 - .7) / 6.283 % 1; if (feed > .5 && g < .3) for (let j = 0; j < 6; j++) { const q = g / .3, x = bx + f[6]! * q * (.5 + j * .12) + f[0]! * (j - 2.5) * .12 * q, z = bz + f[8]! * q * (.5 + j * .12) + f[2]! * (j - 2.5) * .12 * q; write("bead", .035, 0, 0, 0, .035, 0, 0, 0, .035, x, by + q * .5 - q * q * (by + .3), z, GOLD, ID + 9, 0, 0, 0, thing) } }
  if (i === 11) { tool.set(head); put("pot", tool, 0, .28 * k, -.0, .42, .42, .42, BRASS, 13); put("ring", tool, 0, .285 * k, 0, .11, .05, .11, BLOOD, 12) }
  if (i === 12) { const x = bx + f[6]! * .12, z = bz + f[8]! * .12; rod(x, .06, z, bx, by + .06, bz, .02, WOOD, 13) }
  if (i === 14) { const g = t * 1.5, x = (ax + bx) / 2, y = (ay + by) / 2, z = (az + bz) / 2; tool.set(root); const e = -1; const px = x + f[0]! * e * .62 + f[6]! * Math.sin(g) * .5, pz = z + f[2]! * e * .62 + f[8]! * Math.sin(g) * .5, py = -.25 + Math.max(0, -Math.cos(g)) * .3; rod(x - f[0]! * e * .3, y + .3, z - f[2]! * e * .3, px, py, pz, .02, WOOD, 13); between("limb", mix(x, px, .7), mix(y, py, .7), mix(z, pz, .7), px, py - .1, pz, .03, .1, f[0]!, 0, f[2]!, WOOD, 13) }
  if (i === 15) { rod(bx, by - .2, bz, bx + f[0]! * .16, by + 1.12, bz + f[2]! * .16, .017, WOOD, 13); tool.set(root); tool[9] = bx + f[0]! * .16; tool[10] = by + .82; tool[11] = bz + f[2]! * .16; put("brolly", tool, 0, 0, 0, .86, .86, .86, BLOOD, 12); put("brolly", tool, 0, .035, 0, .5, .8, .5, GOLD, 13); put("bead", tool, 0, .42, 0, .09, .13, .09, GOLD, 9) }
}
void LEAF
