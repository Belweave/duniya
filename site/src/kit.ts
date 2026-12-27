/// Names, colours, and the one way a shape is set down.
import { Batch } from "./gl"
import type { Shape } from "./mesh"

export const things: string[] = ["nothing"]
export const thing = (name: string) => { const i = things.indexOf(name); return i >= 0 ? i : things.push(name) - 1 }
export const lin = (h: string) => [1, 3, 5].map(i => (parseInt(h.slice(i, i + 2), 16) / 255) ** 2.2) as [number, number, number]
export const C = {
  marble: lin("#fbe9cd"), shade: lin("#e9c79e"), lapis: lin("#24409f"), deep: lin("#16205f"), turq: lin("#17a398"), green: lin("#1f7d53"), leaf: lin("#2f9a5c"), dark: lin("#12573f"), lawn: lin("#5fae5c"),
  gold: lin("#ffb627"), rose: lin("#f3909c"), coral: lin("#f0603f"), blood: lin("#c20f28"), wood: lin("#7a4128"), skin: lin("#9a5a3a"), white: lin("#fff6e6"), pink: lin("#f7bda6"), black: lin("#141433"), brick: lin("#d9674a"), sand: lin("#f2c58c"), peach: lin("#f6a98a"), plum: lin("#7a1f4f"), sky: lin("#7fc6c4"), mint: lin("#8ed0a8"), brass: lin("#e09a2b"), dove: lin("#d9d3e6"), palm: lin("#3f9a4e"),
}
export const MATTE = 0, RIVER = 1, LEAF = 2, GLOW = 3, TILE = 4, FALL = 5, LAWN = 6, GLOSS = 7, STRIPE = 8, CLOTH = 9, WINDOW = 11, AWNING = 12, SWAY = 13
export type More = { yaw?: number; q?: number[]; thing?: number; p1?: number; p2?: number; basis?: number[]; squash?: number }
let part = 0
/// Every part has a number of its own, so that the ink knows where one ends. Begins again for each picture.
export const again = () => { part = 0 }
export function put(b: Batch, shape: Shape, x: number, y: number, z: number, sx: number, sy: number, sz: number, c: number[], mat = MATTE, more: More = {}) {
  let r = [1, 0, 0, 0, 1, 0, 0, 0, 1]
  if (more.basis) r = more.basis
  else if (more.yaw !== undefined) { const s = Math.sin(more.yaw), k = Math.cos(more.yaw); r = [k, 0, s, 0, 1, 0, -s, 0, k] }
  else if (more.q) {
    const [i, j, k, w] = more.q as [number, number, number, number]
    r = [1 - 2 * (j * j + k * k), 2 * (i * j - k * w), 2 * (i * k + j * w), 2 * (i * j + k * w), 1 - 2 * (i * i + k * k), 2 * (j * k - i * w), 2 * (i * k - j * w), 2 * (j * k + i * w), 1 - 2 * (i * i + j * j)]
  }
  part = (part * 73 + 41) % 251
  if (more.squash) { const q = more.squash, w = 1 / Math.sqrt(1 + q); r = [r[0]! * w, r[1]! * w, r[2]! * w, r[3]! * (1 + q), r[4]! * (1 + q), r[5]! * (1 + q), r[6]! * w, r[7]! * w, r[8]! * w] }
  const [d, o] = b.next(shape)
  d[o] = r[0]! * sx; d[o + 1] = r[1]! * sy; d[o + 2] = r[2]! * sz; d[o + 3] = x; d[o + 4] = r[3]! * sx; d[o + 5] = r[4]! * sy; d[o + 6] = r[5]! * sz; d[o + 7] = y; d[o + 8] = r[6]! * sx; d[o + 9] = r[7]! * sy; d[o + 10] = r[8]! * sz; d[o + 11] = z
  d[o + 12] = c[0]!; d[o + 13] = c[1]!; d[o + 14] = c[2]!; d[o + 15] = mat; d[o + 16] = (part + 2) / 255; d[o + 17] = (more.thing ?? 0) / 255; d[o + 18] = more.p1 ?? 0; d[o + 19] = more.p2 ?? 0
}

/// A shape from one point to another: a branch, a rope, a string.
export function along(b: Batch, shape: Shape, a: number[], c: number[], rx: number, rz: number, col: number[], mat = MATTE, more: More = {}) {
  const x = c[0]! - a[0]!, y = c[1]! - a[1]!, z = c[2]! - a[2]!, l = Math.hypot(x, y, z) || 1e-6, u = [x / l, y / l, z / l]
  let f = Math.abs(u[1]!) > .9 ? [0, 0, 1] : [0, 1, 0]; const d = f[0]! * u[0]! + f[1]! * u[1]! + f[2]! * u[2]!; f = f.map((v, i) => v - u[i]! * d); const m = Math.hypot(...f); f = f.map(v => v / m)
  const r = [u[1]! * f[2]! - u[2]! * f[1]!, u[2]! * f[0]! - u[0]! * f[2]!, u[0]! * f[1]! - u[1]! * f[0]!]
  put(b, shape, a[0]!, a[1]!, a[2]!, rx, l, rz, col, mat, { ...more, basis: [r[0]!, u[0]!, f[0]!, r[1]!, u[1]!, f[1]!, r[2]!, u[2]!, f[2]!] })
}

/// A date palm: a trunk that leans, eleven fronds, and its fruit.
export function palm(b: Batch, x: number, z: number, h: number, lean: number, y: number, th: number, k = 1) {
  const t = { thing: th }; let a = [x, y, z]
  for (let i = 0; i < 6; i++) { const f = (i + 1) / 6, c = [x + lean * f * f, y + h * f, z + lean * .5 * f * f]; along(b, "thigh", a, c, .2 * k - i * .018 * k, .2 * k - i * .018 * k, i & 1 ? C.wood : C.brass, MATTE, t); a = c }
  for (let i = 0; i < 11; i++) { const yaw = i * 2.4, up = i < 4 ? .75 : i < 8 ? .12 : -.35, L = (1.75 + (i % 3) * .2) * k, cy = Math.cos(yaw), sy = Math.sin(yaw), cu = Math.cos(up), su = Math.sin(up); put(b, "frond", a[0]!, a[1]! - .03, a[2]!, L, L, L, i % 2 ? C.palm : C.green, LEAF, { ...t, basis: [cy, -sy * su, sy * cu, 0, cu, su, -sy, -cy * su, cy * cu] }) }
  for (let i = 0; i < 6; i++) put(b, "bead", a[0]! + Math.cos(i) * .17 * k, a[1]! - .16 * k, a[2]! + Math.sin(i) * .17 * k, .19 * k, .24 * k, .19 * k, i & 1 ? C.gold : C.coral, LEAF, t)
}
