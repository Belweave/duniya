/// Small shapes, made once, from formulas. Each is corners (position, normal) and the triangles between them.
type V = [number, number, number]
export type Mesh = { v: number[]; i: number[] }
const norm = (a: V): V => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l] }
const sub = (a: V, b: V): V => [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
const cross = (a: V, b: V): V => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]

function flat(out: number[], a: V, b: V, c: V, d?: V) {
  const n = norm(cross(sub(b, a), sub(c, a)))
  for (const p of d ? [a, b, c, a, c, d] : [a, b, c]) out.push(...p, ...n)
}

function box() {
  const o: number[] = [], h = .5
  const p = (x: number, y: number, z: number): V => [x * h, y * h, z * h]
  flat(o, p(-1, -1, 1), p(1, -1, 1), p(1, 1, 1), p(-1, 1, 1)); flat(o, p(1, -1, -1), p(-1, -1, -1), p(-1, 1, -1), p(1, 1, -1))
  flat(o, p(1, -1, 1), p(1, -1, -1), p(1, 1, -1), p(1, 1, 1)); flat(o, p(-1, -1, -1), p(-1, -1, 1), p(-1, 1, 1), p(-1, 1, -1))
  flat(o, p(-1, 1, 1), p(1, 1, 1), p(1, 1, -1), p(-1, 1, -1)); flat(o, p(-1, -1, -1), p(1, -1, -1), p(1, -1, 1), p(-1, -1, 1))
  return o
}

/// Turns a profile of [radius, height] round the upright axis. `hard` keeps the corners of the profile.
function lathe(profile: [number, number][], sides: number, hard = false) {
  const o: number[] = []
  const slope = profile.map((_, i) => {
    const a = profile[Math.max(0, i - 1)]!, b = profile[Math.min(profile.length - 1, i + 1)]!
    return norm([b[1] - a[1], -(b[0] - a[0]), 0])
  })
  for (let i = 0; i + 1 < profile.length; i++) {
    const [r0, y0] = profile[i]!, [r1, y1] = profile[i + 1]!
    const seg = norm([y1 - y0, -(r1 - r0), 0]), n0 = hard ? seg : slope[i]!, n1 = hard ? seg : slope[i + 1]!
    for (let k = 0; k < sides; k++) {
      const a = k / sides * Math.PI * 2, b = (k + 1) / sides * Math.PI * 2, m = (a + b) / 2
      const put = (r: number, y: number, t: number, n: V) => { const u = hard && sides < 12 ? m : t; o.push(Math.cos(t) * r, y, Math.sin(t) * r, Math.cos(u) * n[0], n[1], Math.sin(u) * n[0]) }
      put(r0, y0, a, n0); put(r1, y1, b, n1); put(r0, y0, b, n0)
      put(r0, y0, a, n0); put(r1, y1, a, n1); put(r1, y1, b, n1)
    }
  }
  return o
}

/// The pointed arch, as points from the left foot over the tip to the right foot, in a unit square.
function archLine(half: number, spring: number, tip: number, n = 9): [number, number][] {
  const left: [number, number][] = [[-half, 0]]
  for (let i = 0; i <= n; i++) {
    const t = i / n, bulge = Math.sin(t * Math.PI / 2)
    left.push([-half * (1 - t ** 2.1), spring + (tip - spring) * (bulge * .86 + t ** 5 * .14)])
  }
  return [...left, ...left.slice(0, -1).reverse().map(([x, y]) => [-x, y] as [number, number])]
}

/// A wall one wide, one high and one deep, with an arch cut through it.
function archWall() {
  const o: number[] = [], line = archLine(.36, .5, .86), z = .5
  const outer = line.map(([x, y]): [number, number] => {
    if (y <= .5) return [x < 0 ? -.5 : .5, y]
    const f = x / .36
    return Math.abs(f) > .55 ? [Math.sign(x) * .5, .5 + (1 - Math.abs(f)) / .45 * .5] : [f / .55 * .5, 1]
  })
  for (let i = 0; i + 1 < line.length; i++) {
    const [ax, ay] = line[i]!, [bx, by] = line[i + 1]!, [cx, cy] = outer[i]!, [dx, dy] = outer[i + 1]!
    flat(o, [ax, ay, z], [bx, by, z], [dx, dy, z], [cx, cy, z]); flat(o, [bx, by, -z], [ax, ay, -z], [cx, cy, -z], [dx, dy, -z])
    flat(o, [bx, by, z], [ax, ay, z], [ax, ay, -z], [bx, by, -z])
  }
  for (const s of [-1, 1]) { const a: V = [s * .5, 0, s * .5], b: V = [s * .5, 0, -s * .5]; flat(o, a, b, [s * .5, 1, -s * .5], [s * .5, 1, s * .5]) }
  flat(o, [-.5, 1, .5], [.5, 1, .5], [.5, 1, -.5], [-.5, 1, -.5])
  return o
}

function niche() {
  const o: number[] = [], line = archLine(.5, .55, 1)
  for (let i = 0; i + 1 < line.length; i++) {
    const [ax, ay] = line[i]!, [bx, by] = line[i + 1]!
    flat(o, [0, .3, .5], [bx, by, .5], [ax, ay, .5]); flat(o, [ax, ay, .5], [bx, by, .5], [bx, by, -.5], [ax, ay, -.5])
  }
  return o
}

/// A sheet bent by a formula of (u, v), each from 0 to 1. The normals come of the formula too, so that it is smooth.
function surf(nu: number, nv: number, f: (u: number, v: number) => V, out: Mesh = { v: [], i: [] }): Mesh {
  const at = out.v.length / 6, e = 1e-3
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
    const u = i / nu, v = j / nv, w = Math.min(1 - 2 * e, Math.max(2 * e, v))
    out.v.push(...f(u, v), ...norm(cross(sub(f(u + e, w), f(u - e, w)), sub(f(u, w + e), f(u, w - e)))))
  }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = at + j * (nu + 1) + i, b = a + nu + 1; out.i.push(a, a + 1, b + 1, a, b + 1, b) }
  return out
}
/// Something round: a radius and a height for each v, and what bends it.
const TAU = Math.PI * 2, sin = Math.sin, cos = Math.cos, bump = (x: number, w: number) => Math.exp(-x * x / (w * w))
function round(nu: number, nv: number, prof: (v: number, a: number) => [number, number], bend: (p: V, a: number, v: number) => V = p => p) {
  const m = surf(nu, nv, (u, v) => { const a = u * TAU, [r, y] = prof(v, a); return bend([-sin(a) * r, y, cos(a) * r], a, v) })
  let out = 0; for (let k = 0; k < m.v.length; k += 6) out += m.v[k]! * m.v[k + 3]! + m.v[k + 2]! * m.v[k + 5]!
  if (out < 0) for (let k = 0; k < m.v.length; k += 6) { m.v[k + 3]! *= -1; m.v[k + 4]! *= -1; m.v[k + 5]! *= -1 }
  return m
}
/// Reads a curve through points at even steps, smoothly.
function curve(...p: number[]) {
  return (t: number) => {
    const x = Math.min(.99999, Math.max(0, t)) * (p.length - 1), i = Math.floor(x), f = x - i, a = p[Math.max(0, i - 1)]!, b = p[i]!, c = p[i + 1]!, d = p[Math.min(p.length - 1, i + 2)]!
    return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))
  }
}
/// Triangles into corners and an order, each corner kept once.
function plain(t: number[]): Mesh {
  const v: number[] = [], i: number[] = [], known = new Map<string, number>()
  for (let k = 0; k < t.length; k += 6) { const c = t.slice(k, k + 6), key = c.map(x => x.toFixed(4)).join(); let at = known.get(key); if (at === undefined) { at = v.length / 6; known.set(key, at); v.push(...c) } i.push(at) }
  return { v, i }
}
/// Several blocks as one shape: x, y, z and how long, high and deep, for each.
function many(...l: number[][]) {
  const o: number[] = [], one = box()
  for (const [x, y, z, a, b, c] of l) for (let k = 0; k < one.length; k += 6) o.push(one[k]! * a! + x!, one[k + 1]! * b! + y!, one[k + 2]! * c! + z!, one[k + 3]!, one[k + 4]!, one[k + 5]!)
  return plain(o)
}
const flare = (v: number, a: number) => (.5 + .5 * Math.pow(v, .72)) * (1 + .06 * v * sin(a * 9) + .035 * v * sin(a * 4 + 1))
const wave = (n: number, f: (t: number) => [number, number]) => Array.from({ length: n + 1 }, (_, i) => f(i / n))
const sphere = (n: number) => wave(n, t => [Math.sin(t * Math.PI) * .5, -Math.cos(t * Math.PI) * .5])

export const meshes = {
  box: plain(box()),
  cyl: plain(lathe([[0, -.5], [.5, -.5], [.5, .5], [0, .5]], 20, true)),
  octo: plain(lathe([[0, -.5], [.5, -.5], [.5, .5], [0, .5]], 8, true)),
  cone: plain(lathe([[0, -.5], [.5, -.5], [0, .5]], 14, true)),
  robe: plain(lathe([[0, -.5], [.5, -.5], [.44, -.2], [.3, .25], [.24, .45], [0, .5]], 14)),
  ball: plain(lathe(sphere(10), 16)),
  bead: plain(lathe(sphere(5), 8)),
  dome: plain(lathe([[.44, 0], [.5, .1], [.52, .22], [.49, .36], [.41, .5], [.29, .64], [.16, .77], [.07, .88], [.03, .96], [0, 1]], 22)),
  flame: plain(lathe([[0, 0], [.3, .03], [.46, .16], [.5, .3], [.45, .48], [.33, .66], [.18, .84], [0, 1]], 12)),
  drop: round(44, 40, t => { const a = t * Math.PI; return [sin(a) * .68 * Math.pow(Math.max(0, 1 - t), .62), .5 - cos(a) * .5 + (t > .5 ? (t - .5) ** 2 * 1.1 : 0)] }),
  arch: plain(archWall()),
  niche: plain(niche()),
  wing: surf(6, 3, (u, v) => { const x = u * .66, c = (.3 - .2 * u * u) * (1 - u ** 7 * .8); return [x, .05 * sin(u * 3) - .02 * cos(v * 6), .16 - .2 * u * u - v * c] }),
  bird: round(9, 11, v => [curve(0, .07, .17, .2, .16, .19, .27, .3, .25, .14, .1, .13, 0)(v), curve(.56, .5, .43, .36, .29, .22, .1, -.05, -.2, -.33, -.42, -.54, -.56)(v)], ([x, y, z], a, v) => [x * (v > .78 ? 1.3 : .8), z * (v > .78 ? .35 : .9) + (v < .4 ? .09 * (1 - v / .4) : 0), y]),
  // ---- what grows, and what the wind takes hold of
  clump: round(16, 11, (v, a) => { const t = v * Math.PI, k = 1 + .07 * sin(a * 3 + t * 2) * sin(t) + .06 * sin(a * 5 - t * 4) * sin(t); return [sin(t) * .5 * k, -cos(t) * .5] }),
  spire: round(12, 12, (v, a) => [curve(0, .36, .48, .5, .46, .39, .3, .19, .09, 0)(v) * (1 + .09 * sin(a * 5 + v * 9) * (1 - v)), v]),
  frond: (() => { const o: number[] = [], at = (t: number): V => [0, .3 * t - .72 * t * t * t, t * .98], n = 9; for (let i = 0; i < n; i++) { const a = at(i / n), b = at((i + 1) / n), w = .3 * Math.sin((i + 1.2) / n * 2.7) + .03; for (const s of [-1, 1]) { const tip: V = [s * w, (a[1] + b[1]) / 2 - .1 - w * .3, b[2] + .1]; s > 0 ? flat(o, a, b, tip) : flat(o, b, a, tip) } } return plain(o) })(),
  tulip: round(10, 5, (v, a) => [curve(.06, .4, .5, .44, .36, .4)(v), v * (.86 + .14 * cos(a * 3) * v)]),
  awning: surf(14, 7, (u, v) => { const k = Math.min(1, v / .78), d = Math.max(0, v - .78) / .22; return [u - .5, -.5 * k - .06 * sin(k * 3.1) - d * (.12 + .08 * Math.abs(sin(u * Math.PI * 6))), k + d * .02] }),
  flag: surf(2, 5, (u, v) => [(u - .5) * (1 - v * .98), -v, 0]),
  // ---- crates
  frame: many(...[-1, 1].flatMap(a => [-1, 1].flatMap(b => [[a * .46, b * .46, 0, .16, .16, 1.08], [0, a * .46, b * .46, 1.08, .16, .16], [a * .46, 0, b * .46, .16, 1.08, .16]]))),
  boards: many(...[-1, 0, 1].map(k => [0, k * .29, 0, .95, .26, .95]), [0, 0, 0, .9, .95, .9]),
  studs: many(...[-1, 1].flatMap(a => [-1, 1].flatMap(b => [-1, 1].map(c => [a * .48, b * .48, c * .48, .2, .2, .2])))),
  // ---- stone
  stairs: many(...Array.from({ length: 7 }, (_, i) => [0, (i + 1) / 14, .5 - (i + .5) / 7, .86, (i + 1) / 7, 1 / 7]), ...[-1, 1].flatMap(e => Array.from({ length: 4 }, (_, i) => [e * .465, (i + 1) / 8 + .04, .5 - (i + .5) / 4, .09, (i + 1) / 4 + .1, .25]))),
  rail: many([0, .94, 0, 1, .16, 1.3], [0, .06, 0, 1, .12, 1.3], ...Array.from({ length: 9 }, (_, i) => [(i + .5) / 9 - .5, .5, 0, .035, .8, .7])),
  kite: plain((() => { const o: number[] = []; const a: V = [0, .6, 0], b: V = [-.5, .05, 0], c: V = [0, -.6, 0], d: V = [.5, .05, 0]; const k = (v: V): V => [v[0], v[1], v[2] - .03]; flat(o, a, b, c, d); flat(o, k(d), k(c), k(b), k(a)); return o })()),
  // ---- people. A limb runs from 0 to 1 along y; what is worn is made round the body it covers.
  limb: round(10, 7, v => { const y = curve(0, .05, .2, .5, .8, .97, 1.03)(v); return [curve(.0, .78, .98, 1, .95, .84, 0)(v), y - .02] }),
  thigh: round(10, 7, v => [curve(0, .92, 1.06, .98, .78, .66, 0)(v), curve(-.04, .02, .2, .5, .82, 1, 1.05)(v)]),
  body: round(16, 12, v => [curve(0, .84, .86, .8, .84, .97, 1.08, 1.12, .92, .42, .3)(v), curve(-.1, -.06, .06, .22, .4, .58, .74, .86, .955, 1, 1.1)(v)]),
  skirt: round(28, 7, (v, a) => { return [flare(v, a), -v] }),
  hem: round(28, 1, (v0, a) => { const v = .88 + v0 * .12; return [flare(v, a), -v * 1.004] }),
  ring: round(16, 6, v => { const t = v * TAU; return [1 + cos(t) * .16, sin(t) * .5] }),
  scarf: round(18, 7, v => { const t = v * TAU; return [.72 + cos(t) * .22 - sin(t) * .16, sin(t) * .5] }, ([x, y, z], a) => [x, y - .35 * Math.max(0, cos(a)), z]),
  strap: surf(26, 3, (u, v) => { const a = u * TAU, r = 1.0; return [cos(a) * r * .98, sin(a) * .62 + (v - .5) * .16 * 1, sin(a + .9) * r * (.9 + 0 * v)] }),
  lantern: round(8, 9, v => [curve(0, .16, .4, .5, .44, .3, .14, .1, 0)(v), curve(-.5, -.48, -.36, -.08, .2, .34, .4, .48, .5)(v)]),
  fist: round(8, 6, v => { const t = v * Math.PI; return [sin(t) * .9, .5 - cos(t) * .55] }, ([x, y, z]) => [x * .8, y, z * 1.05 + .55 * bump(y - .3, .22) * bump(x - .5, .7)]),
  head: round(18, 14, v => { const t = v * Math.PI; return [sin(t) * .5, -cos(t) * .5] }, ([x, y, z], a) => {
    const low = Math.max(0, -y * 2), f = Math.max(0, z * 2)
    x *= 1 - .34 * low * low; z *= 1 - .16 * low * low
    z += .035 * low * f // the chin
    z += .115 * bump(x, .062) * bump(y + .03, .085) * (z > 0 ? 1 : 0) + .05 * bump(x, .05) * bump(y - .05, .1) * (z > 0 ? 1 : 0) // the nose
    z -= .02 * (bump(x - .17, .09) + bump(x + .17, .09)) * bump(y - .06, .07) * (z > 0 ? 1 : 0) // where the eyes lie
    void a; return [x, y, z]
  }),
  hair: round(16, 8, v => { const t = .5 + v * .5; return [sin((1 - t) * Math.PI) * .55 , cos((1 - t) * Math.PI) * .56 - .0] }, ([x, y, z], a, v) => { const front = Math.max(0, cos(a)), k = 1 - v; return [x, y + k * (front * .24 - (1 - front) * .2 * (1 + .1 * cos(a))), z - front * k * .06 - .02] }),
  beard: round(12, 7, v => { const t = v * Math.PI; return [sin(t) * .5, -cos(t) * .5] }, ([x, y, z]) => [x, y * (z > 0 ? 1 : .5), z > 0 ? z : z * .25]),
  turban: round(26, 18, v => [curve(.36, .52, .63, .69, .68, .6, .46, .27, .12, 0)(v), curve(.0, -.03, .08, .24, .42, .58, .7, .78, .83, .85)(v)], ([x, y, z], a, v) => {
    const s = sin(v * Math.PI), f = v * 30 + (a > Math.PI ? TAU - a : a) * 1.5, wrap = 1 + .06 * s * (Math.abs(sin(f / 2)) * 2 - 1.2)
    return [x * wrap, y * (1 + .16 * cos(a) * (1 - v)) + .07 * cos(a) * s, z * wrap * 1.05]
  }),
  cap: round(14, 5, v => [curve(.5, .53, .52, .47, .3, 0)(v), curve(0, .02, .2, .32, .4, .42)(v)]),
  brim: round(22, 6, v => [curve(1, .72, .46, .4, .3, 0)(v), curve(0, .09, .15, .34, .47, .5)(v)]),
  shoe: round(12, 9, v => { const t = v * Math.PI; return [sin(t) * .5, -cos(t) * .5] }, ([x, y, z]) => { const f = Math.max(0, z * 2); return [x * (1 - .45 * f * f), Math.max(-.5, y * (1 - .35 * f) - .1) + .55 * f ** 6, z * 1 + .16 * f ** 4] }),
  hood: round(18, 8, v => { const t = .36 + v * .64; return [sin((1 - t) * Math.PI) * .57 * (1 + .5 * (1 - v) ** 3), cos((1 - t) * Math.PI) * .58] }, ([x, y, z], a, v) => { const front = Math.max(0, cos(a)) ** 1.5, k = 1 - v; return [x, y + front * k * .62 - k * (1 - front) * .22, z - front * k * .2 - .03] }),
  bridge: (() => { const o: number[] = [], n = 12, h = (z: number) => .62 * (1 - 4 * z * z); for (let i = 0; i < n; i++) { const a = i / n - .5, b = a + 1 / n, A = h(a), B = h(b), lo = (z: number) => Math.max(-.06, h(z * 1.32) - .24); for (const s of [-.5, .5]) flat(o, [s, lo(a), a], [s, lo(b), b], [s, B, b], [s, A, a]); flat(o, [-.5, A, a], [.5, A, a], [.5, B, b], [-.5, B, b]); flat(o, [-.5, lo(a), a], [.5, lo(a), a], [.5, lo(b), b], [-.5, lo(b), b]) } return plain(o) })(),
  parapet: (() => { const o: number[] = [], n = 12, h = (z: number) => .62 * (1 - 4 * z * z); for (let i = 0; i < n; i++) { const a = i / n - .5, b = a + 1 / n, A = h(a), B = h(b), T = .34; for (const s of [-.5, .5]) flat(o, [s, A - .1, a], [s, B - .1, b], [s, B + T, b], [s, A + T, a]); flat(o, [-.5, A + T, a], [.5, A + T, a], [.5, B + T, b], [-.5, B + T, b]) } for (const e of [-.5, .5]) flat(o, [-.5, -.1, e], [.5, -.1, e], [.5, .34, e], [-.5, .34, e]); return plain(o) })(),
  cloth: surf(4, 10, (u, v) => [u - .5, -v, 0]),
  pot: round(16, 10, v => [curve(0, .3, .46, .5, .44, .28, .17, .19, .26, .24)(v), curve(0, .01, .12, .3, .5, .64, .73, .8, .86, .84)(v)]),
  brolly: round(20, 6, (v, a) => [curve(1, .82, .6, .36, .12, 0)(v), curve(0, .13, .25, .34, .4, .42)(v) - (1 - v) ** 6 * .07 * (1 + cos(a * 10))]),
  hull: surf(10, 14, (u, v) => { const a = (u - .5) * Math.PI, z = v * 2 - 1, w = Math.sqrt(Math.max(0, 1 - Math.abs(z) ** 2.6)) * .5; return [sin(a) * w, -cos(a) * .42 * (.35 + .65 * w * 2) + .5 * z ** 4, z] }),
}
export type Shape = keyof typeof meshes
