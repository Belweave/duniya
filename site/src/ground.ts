/// What stands in the way and what is wet. One list for those who walk there and for those who draw it.
export const BRIDGE = 10.4
/// The lamps stand beside the paths, in the order the keeper comes to them.
export const lamps: [number, number][] = [[4.35, 4.35], [2.8, 9.7], [-2.8, 9.7], [-4.35, 4.35], [-9.3, 2.8], [-9.3, -2.8], [-4.35, -4.35], [-2.8, -9.7], [2.8, -9.7], [4.35, -4.35], [9.3, -2.8], [9.3, 2.8]]
/// x, z, height.
export const cypresses: [number, number, number][] = [[11.4, -7.6, 3.9], [-3.6, 11.75, 3.6], [-11.3, 11.75, 4.6], [-7.7, 11.75, 3.4], [7.6, -11.4, 4.4], [3.9, -11.3, 4.8], [11.4, -11.4, 5.4], [11.5, -3.9, 4.2], [-3.9, -11.3, 5], [-11.3, -3.7, 4.8]]
/// x, z, height, lean.
export const palms: [number, number, number, number][] = [[-10.9, 2.75, 5.2, .5], [-11.3, -8, 4.6, .4]]
/// x, z, turn, length.
export const benches: [number, number, number, number][] = [[6.02, -4.78, .41, 1.9], [-2.65, 4.75, 2.68, 1.3]]
/// Low hedges: from, to.
export const hedges: [number, number, number, number][] = [[6.6, -3.55, 11, -3.55], [3.75, -5.5, 3.75, -10.4], [-5.4, 3.5, -10.2, 3.5]]

/// Round things: x, z, how wide from the middle.
export const posts: [number, number, number][] = [[7.4, -7.2, .95], [-3.2, -12.6, .5], [3.2, -12.6, .5], [-12.6, -3.2, .5], [-12.6, 3.2, .5],
  ...lamps.map(([x, z]): [number, number, number] => [x, z, .24]), ...cypresses.map(([x, z]): [number, number, number] => [x, z, .58]), ...palms.map(([x, z]): [number, number, number] => [x, z, .24]),
  // a bench is three round things in a row (its turn as numbers, so that no machine has to work out a sine)
  [6.02, -4.78, .3], [6.57, -5.02, .3], [5.47, -4.54, .3], [-2.65, 4.75, .3], [-3.01, 4.57, .28], [-2.29, 4.93, .28]]
/// Square things: from x, to x, from z, to z. The palace, its two stairs, the flower bed, the stalls, the swing.
export const blocks: [number, number, number, number][] = [[-11.7, -4.1, -11.7, -4.1], [-4.1, -3.05, -9.5, -6.3], [-9.5, -6.3, -4.1, -3.05], [-10.2, -4.9, 5.45, 10.45], [-12.2, -10.6, 3.9, 10.9], [8.3, 9.9, -5.9, -2.4],
  ...hedges.map(([a, b, c, d]): [number, number, number, number] => [Math.min(a, c) - .2, Math.max(a, c) + .2, Math.min(b, d) - .2, Math.max(b, d) + .2])]

/// The canals: how far a point is out over the water, and which way is the bank. 0 is dry. `m` keeps a body that much from the edge.
const EDGE = 1.06, POOL = 2.42, SLAB = 4.5
export let outX = 0, outZ = 0
export function wet(x: number, z: number, m = 0): boolean {
  const ax = x < 0 ? -x : x, az = z < 0 ? -z : z, gx = x < 0 ? -1 : 1, gz = z < 0 ? -1 : 1; outX = outZ = 0
  if (ax > 13.1 || az > 13.1) return false
  if (ax < POOL + m && az < POOL + m) { if (ax > az) outX = gx * (POOL + m - ax); else outZ = gz * (POOL + m - az); return true }
  const alongX = az < EDGE + m, alongZ = ax < EDGE + m; if (!alongX && !alongZ) return false
  const a = alongX ? ax : az, side = EDGE + m - (alongX ? az : ax), rail = .85 - m, from = a < BRIDGE ? BRIDGE - a : a - BRIDGE
  if (a <= SLAB - m || from <= rail) return false
  // the nearer of the bank and the crossing
  let on = from - rail, dir = a < BRIDGE ? 1 : -1; if (a - (SLAB - m) < on) { on = a - (SLAB - m); dir = -1 }
  if (side <= on) { if (alongX) outZ = gz * side; else outX = gx * side } else if (alongX) outX = gx * dir * on; else outZ = gz * dir * on
  return true
}
