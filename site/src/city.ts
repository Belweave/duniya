/// The town behind the garden: it climbs in terraces to the corner furthest from the reader, so that every roof is seen
/// over the one before it. Composed by hand where it is looked at, and filled in by rule between. Made once.
import type { Batch } from "./gl"
import { along, palm, AWNING, C, CLOTH, FALL, LEAF, MATTE, put, RIVER, thing, WINDOW } from "./kit"
import type { Shape } from "./mesh"

/// Lamps of the town, as halos only: where, how wide, and at what hour of the dusk each comes on.
export const glows: [number, number, number, number, number][] = [[-13.6, 9.6, -20.4, 5, .3], [-20.4, 9.6, -13.6, 5, .35], [-17, 4.6, -14, 8, .2], [-14, 4.6, -17, 8, .22], [0, 3, -14.6, 7, .4], [-14.6, 3, 0, 7, .45], [-9.2, 7, -20.4, 7, .55], [-6.4, 4, -16.8, 5, .6], [7, 2.6, -13.4, 6, .5], [-13.4, 2.6, 5.4, 6, .62], [-19, 4.4, -5.6, 6, .7], [3.4, 4.6, -17.4, 5, .68], [-8.6, 2.1, -4.1, 7, .1], [-4.1, 2.1, -8.6, 7, .12]]

export function city(b: Batch) {
  const T = { thing: thing("town/houses") }, G = { thing: thing("town/terrace") }
  let seed = 7
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647 }
  const pick = <X>(...l: X[]) => l[Math.floor(rnd() * l.length)]!
  const box = (x: number, y: number, z: number, sx: number, sy: number, sz: number, c: number[], more = T) => put(b, "box", x, y + sy / 2, z, sx, sy, sz, c, MATTE, more)
  // ---- the ground it stands on. Each step has a face of arches
  const step = (x0: number, x1: number, z0: number, z1: number, y: number, deep: number, c: number[]) => {
    const w = x1 - x0, d = z1 - z0, x = (x0 + x1) / 2, z = (z0 + z1) / 2
    box(x, y - deep, z, w, deep - .22, d, c, G); box(x, y - .22, z, w + .24, .22, d + .24, C.marble, G)
    for (let i = 0; i < Math.floor(w / 1.5); i++) put(b, "niche", x0 + .9 + i * 1.5, y - Math.min(deep, 1.9), z1 + .01, .9, 1.25, .1, C.deep, WINDOW, { ...G, p1: .25 + rnd() * .7 })
    for (let i = 0; i < Math.floor(d / 1.5); i++) put(b, "niche", x1 + .01, y - Math.min(deep, 1.9), z0 + .9 + i * 1.5, .9, 1.25, .1, C.deep, WINDOW, { ...G, yaw: Math.PI / 2, p1: .25 + rnd() * .7 })
  }
  step(-17.4, 10.4, -17, -13, .2, 3.2, C.peach); step(-17, -13, -17.4, 7.6, .2, 3.2, C.peach)
  step(-21, 6.4, -20.8, -17, 1.9, 5, C.sand); step(-20.8, -17, -21, 4.2, 1.5, 5, C.sand)
  step(-24.4, 2.6, -24.4, -20.8, 3.4, 6.6, C.pink); step(-24.4, -20.8, -24.4, .4, 2.6, 6, C.pink)
  for (const [x, z, sx, sz] of [[-3.5, -15, 28, 4.2], [-15, -4.9, 4.2, 25.2]] as const) { box(x, -3.3, z, sx, .3, sz, C.gold, G); box(x, -4.3, z, sx - 2, 1, sz - 2, C.lapis, G); box(x, -4.7, z, sx - 3, .3, sz - 3, C.gold, G) }

  /// A house. `f` is where its street is: 0 it looks to +z, 1 to +x. Both faces that can be seen have windows.
  const house = (x: number, y: number, z: number, w: number, d: number, h: number, c: number[], roof: "flat" | "dome" | "chhatri" | "tent" | "garden", trim = C.marble) => {
    box(x, y, z, w, h, d, c); box(x, y + h, z, w + .26, .16, d + .26, trim); box(x, y + h * .5, z, w + .1, .1, d + .1, trim)
    const floors = h > 3 ? 2 : 1
    for (const side of [0, 1]) {
      const run = side ? d : w, n = Math.max(1, Math.floor(run / .95)), yaw = side ? Math.PI / 2 : 0
      for (let f = 0; f < floors; f++) for (let i = 0; i < n; i++) {
        const a = (i - (n - 1) / 2) * (run / n), wy = y + (f ? h * .62 : h * .14), X = side ? x + w / 2 + .01 : x + a, Z = side ? z + a : z + d / 2 + .01
        put(b, "niche", X, wy, Z, .5, Math.min(.95, h * .28), .09, C.deep, WINDOW, { ...T, yaw, p1: .18 + rnd() * .75 })
        if (f && rnd() < .3) { // a balcony, with its own small roof
          const q = .24, bx = side ? X + q : X, bz = side ? Z : Z + q; put(b, "box", bx, wy - .06, bz, .84, .14, .56, trim, MATTE, { ...T, yaw }); put(b, "rail", side ? X + .5 : X, wy, side ? Z : Z + .5, .8, .32, .06, C.white, MATTE, { ...T, yaw }); put(b, "dome", bx, wy + .98, bz, .8, .5, .6, pick(C.turq, C.coral, C.gold), MATTE, T)
          for (const e of [-1, 1]) put(b, "cyl", side ? X + .46 : X + e * .36, wy + .5, side ? Z + e * .36 : Z + .46, .05, 1, .05, C.white, MATTE, T)
        } else if (!f && rnd() < .4) put(b, "awning", X, wy + Math.min(.95, h * .28) + .22, Z, .86, .62, .62, pick(C.blood, C.turq, C.coral, C.lapis), AWNING, { ...T, yaw, p1: 5 })
      }
    }
    const t = y + h + .16
    if (roof === "dome") { put(b, "octo", x, t + .25, z, w * .8, .5, d * .8, trim, MATTE, { ...T, yaw: Math.PI / 8 }); put(b, "dome", x, t + .45, z, w * .76, w * .82, d * .76, pick(C.turq, C.gold, C.white), MATTE, T); put(b, "cyl", x, t + .5 + w * .86, z, .06, .5, .06, C.gold, MATTE, T) }
    else if (roof === "chhatri") { for (const a of [-1, 1]) for (const e of [-1, 1]) put(b, "cyl", x + a * w * .26, t + .5, z + e * d * .26, .1, 1, .1, C.white, MATTE, T); box(x, t + 1, z, w * .72, .12, d * .72, C.gold); put(b, "dome", x, t + 1.1, z, w * .6, w * .6, d * .6, pick(C.coral, C.turq, C.white), MATTE, T); put(b, "rail", x, t, z + d / 2, w, .32, .07, C.white, MATTE, T) }
    else if (roof === "tent") { put(b, "cone", x, t + .8, z, w * .9, 1.1, d * .9, pick(C.blood, C.gold, C.turq), MATTE, T); for (const a of [-1, 1]) for (const e of [-1, 1]) put(b, "cyl", x + a * w * .3, t + .2, z + e * d * .3, .06, .5, .06, C.wood, MATTE, T) }
    else if (roof === "garden") { for (let i = 0; i < 4; i++) { const px = x + (rnd() - .5) * w * .7, pz = z + (rnd() - .5) * d * .7; put(b, "pot", px, t, pz, .3, .32, .3, C.brick, MATTE, T); put(b, "clump", px, t + .46, pz, .5, .5, .5, i & 1 ? C.leaf : C.green, LEAF, { ...T, p1: .1 }) } put(b, "rail", x + w / 2, t, z, d, .34, .07, C.white, MATTE, { ...T, yaw: Math.PI / 2 }); put(b, "rail", x, t, z + d / 2, w, .34, .07, C.white, MATTE, T) }
    else { // washing on a line, or pots
      if (rnd() < .75) { const L = w * .8; for (const e of [-1, 1]) put(b, "cyl", x + e * L / 2, t + .5, z, .05, 1, .05, C.wood, MATTE, T); along(b, "limb", [x - L / 2, t + .97, z], [x + L / 2, t + .97, z], .012, .012, C.white, MATTE, T); for (let i = 0; i < Math.floor(L / .46); i++) put(b, "cloth", x - L / 2 + .3 + i * .46, t + .96, z, .38, .5 + (i % 3) * .14, .3, pick(C.rose, C.gold, C.white, C.turq, C.blood, C.lapis), CLOTH, { ...T, p1: i * 1.3 + x, p2: .3 }) }
      else { box(x - w * .2, t, z - d * .15, w * .4, .7, d * .4, c); for (let i = 0; i < 3; i++) put(b, "pot", x + .2 + i * .3, t, z + d * .2, .3, .36, .3, C.brick, MATTE, T) }
    }
  }
  const walls = [C.pink, C.sand, C.peach, C.white, C.brick, C.sky, C.rose, C.gold]
  let k = 0; const wall = () => walls[(k++ * 5 + 2) % walls.length]!
  // ---- the lower street, close behind the walls
  for (const [x, w, d, h, r] of [[-10.6, 2.6, 2.8, 3.6, "chhatri"], [-7.7, 2.5, 3, 2.9, "flat"], [-4.9, 2.3, 2.6, 4.1, "dome"], [4.7, 2.4, 2.8, 3.8, "garden"], [7.3, 2.3, 2.6, 2.9, "flat"], [9.4, 1.6, 2.6, 3.7, "chhatri"]] as const) house(x, .2, -15, w, d, h, wall(), r)
  for (const [z, w, d, h, r] of [[-10.5, 2.8, 2.6, 3.4, "garden"], [-7.6, 2.8, 2.6, 2.7, "dome"], [-4.7, 2.6, 2.3, 3.2, "flat"], [4.3, 2.6, 2.2, 2.7, "chhatri"], [6.6, 2.5, 1.7, 2.1, "flat"]] as const) house(-15, .2, z, w, d, h, wall(), r)
  // ---- the second
  for (const [x, w, d, h, r] of [[-8.4, 2.4, 2.8, 3.2, "flat"], [-5.5, 2.6, 2.8, 2.5, "tent"], [3.4, 2.2, 2.6, 2.8, "dome"], [5.5, 1.6, 2.4, 2.1, "flat"]] as const) house(x, 1.9, -18.9, w, d, h, wall(), r)
  for (const [z, w, d, h, r] of [[-8.8, 2.8, 2.6, 2.7, "tent"], [-5.8, 2.7, 2.5, 2.1, "flat"], [-3, 2.6, 2.2, 2.6, "garden"], [2.9, 2.4, 2, 1.9, "dome"]] as const) house(-18.9, 1.5, z, w, d, h, wall(), r)
  // ---- the third
  for (const [x, w, d, h, r] of [[-15.6, 2.6, 2.6, 2.6, "dome"], [-12.3, 2.6, 2.6, 2.1, "garden"], [-2.6, 2.4, 2.4, 2.3, "chhatri"], [.6, 2.4, 2.6, 1.8, "flat"]] as const) house(x, 3.4, -22.5, w, d, h, wall(), r)
  for (const [z, w, d, h, r] of [[-15.4, 2.6, 2.6, 2.4, "chhatri"], [-12.2, 2.6, 2.6, 1.8, "flat"], [-6.6, 2.6, 2.4, 1.9, "dome"], [-3.4, 2.5, 2.3, 1.5, "tent"], [-1, 2.3, 1.8, 1.8, "flat"]] as const) house(-22.5, 2.6, z, w, d, h, wall(), r)

  // ---- the streets that go up from the two gates, with bunting over them
  put(b, "stairs", 0, .2, -15.6, 3, 1.7, 3.2, C.marble, MATTE, G); put(b, "stairs", 0, 1.9, -19.6, 2.6, 1.5, 2.8, C.marble, MATTE, G)
  put(b, "stairs", -15.6, .2, 0, 3, 1.3, 3.2, C.marble, MATTE, { ...G, yaw: Math.PI / 2 }); put(b, "stairs", -19.6, 1.5, 0, 2.6, 1.1, 2.8, C.marble, MATTE, { ...G, yaw: Math.PI / 2 })
  const line = (a: number[], c: number[], n: number, sag: number, hang: (p: number[], i: number) => void) => {
    let was = a; for (let i = 1; i <= n; i++) { const f = i / n, p = [a[0]! + (c[0]! - a[0]!) * f, a[1]! + (c[1]! - a[1]!) * f - 4 * f * (1 - f) * sag, a[2]! + (c[2]! - a[2]!) * f]; along(b, "limb", was, p, .014, .014, C.black, MATTE, T); if (i < n) hang(p, i); was = p }
  }
  const flags = (a: number[], c: number[], n: number) => { const yaw = Math.atan2(-(c[2]! - a[2]!), c[0]! - a[0]!); line(a, c, n, .5, (p, i) => put(b, "flag", p[0]!, p[1]!, p[2]!, .3, .42, .3, [C.blood, C.gold, C.turq, C.white, C.coral][i % 5]!, CLOTH, { ...T, yaw, p1: i, p2: .35 })) }
  flags([-3.8, 4.3, -14.2], [3.6, 4, -14.2], 13); flags([-14.2, 3.4, -3.6], [-14.2, 3.2, 3.4], 12); flags([-4.3, 4.9, -17.4], [2.6, 5.2, -17.4], 12); flags([-9.4, 3.9, -13.6], [-13.6, 3.7, -9.4], 11)

  // ---- the great hall at the corner, and its two lantern towers
  const H = { thing: thing("town/great-hall") }, hx = -17, hz = -17, hy = 1.9
  box(hx, hy, hz, 6.6, 1, 6.6, C.marble, H); box(hx, hy + 1, hz, 5.6, 3, 5.6, C.brick, H); box(hx, hy + 4, hz, 6.1, .3, 6.1, C.gold, H); box(hx, hy + 4.3, hz, 5.3, .5, 5.3, C.marble, H)
  for (const side of [0, 1]) { const yaw = side ? Math.PI / 2 : 0, p = (a: number, y: number, o: number, shape: Shape, sx: number, sy: number, sz: number, c: number[], m = MATTE, p1 = 0) => put(b, shape, side ? hx + o : hx + a, y, side ? hz + a : hz + o, sx, sy, sz, c, m, { ...H, yaw, p1 })
    p(0, hy + 1, 2.85, "arch", 2.6, 3.4, .5, C.marble); p(0, hy + 1, 2.84, "niche", 1.8, 2.7, .1, C.deep, WINDOW, .1); for (const e of [-1, 1]) for (const f of [0, 1]) { p(e * 1.95, hy + 1.15 + f * 1.4, 2.82, "niche", .86, 1.2, .1, C.white); p(e * 1.95, hy + 1.2 + f * 1.4, 2.86, "niche", .56, .95, .1, C.deep, WINDOW, .15 + f * .1 + e * .04) } }
  put(b, "octo", hx, hy + 5.2, hz, 4.4, 1, 4.4, C.marble, MATTE, { ...H, yaw: Math.PI / 8 }); put(b, "octo", hx, hy + 5.75, hz, 4.7, .16, 4.7, C.gold, MATTE, { ...H, yaw: Math.PI / 8 })
  put(b, "dome", hx, hy + 5.8, hz, 4.1, 3.7, 4.1, C.white, MATTE, H); put(b, "cyl", hx, hy + 9.7, hz, .1, .9, .1, C.gold, MATTE, H); put(b, "bead", hx, hy + 9.6, hz, .36, .36, .36, C.gold, MATTE, H)
  for (const [x, z] of [[-20.4, -13.6], [-13.6, -20.4]] as const) {
    put(b, "octo", x, hy + .4, z, 1.7, 1, 1.7, C.marble, MATTE, H); put(b, "cyl", x, hy + 3.9, z, 1, 6.4, 1, C.pink, MATTE, H)
    for (const [y, r] of [[2.6, 1.25], [4.9, 1.2], [7.1, 1.5]] as const) { put(b, "cyl", x, hy + y, z, r, .16, r, C.gold, MATTE, H); put(b, "cyl", x, hy + y - .22, z, r * .86, .24, r * .86, C.lapis, MATTE, H) }
    for (let i = 0; i < 6; i++) put(b, "cyl", x + Math.sin(i * 1.047) * .42, hy + 7.7, z + Math.cos(i * 1.047) * .42, .08, 1.1, .08, C.white, MATTE, H)
    put(b, "ball", x, hy + 7.65, z, .56, .8, .56, C.gold, WINDOW, { ...H, p1: .3 }); put(b, "cyl", x, hy + 8.3, z, 1.3, .14, 1.3, C.gold, MATTE, H); put(b, "dome", x, hy + 8.35, z, 1.1, 1.15, 1.1, C.turq, MATTE, H); put(b, "cyl", x, hy + 9.7, z, .05, .5, .05, C.gold, MATTE, H)
  }
  // ---- a pavilion of five floors, each smaller than the one below, open to the wind
  const P = { thing: thing("town/wind-pavilion") }, qx = -9.2, qz = -22.4
  let y = 3.4
  for (let f = 0; f < 5; f++) { const w = 4.3 - f * .82, n = 5 - f; box(qx, y, qz, w + .3, .16, w * .8 + .3, f & 1 ? C.gold : C.marble, P); for (let i = 0; i < n; i++) for (const s of [0, 1]) { const a = n > 1 ? (i / (n - 1) - .5) : 0; put(b, "cyl", s ? qx + w * .46 : qx + a * w * .92, y + .72, s ? qz + a * w * .72 : qz + w * .37, .13, 1.12, .13, C.coral, MATTE, P) } box(qx, y + .16, qz, w * .6, 1.1, w * .45, C.brick, P); put(b, "rail", qx, y + .16, qz + w * .4, w, .26, .05, C.white, MATTE, P); put(b, "rail", qx + w * .5, y + .16, qz, w * .8, .26, .05, C.white, MATTE, { ...P, yaw: Math.PI / 2 }); y += 1.28 }
  box(qx, y, qz, 1.2, .14, 1, C.gold, P); put(b, "dome", qx, y + .1, qz, .95, 1, .95, C.turq, MATTE, P)

  // ---- red water comes down through the town: from under the hall, over two sills, and away below the garden
  const R = { thing: thing("garden/river") }
  for (const [x, z, yy, h, w] of [[-12.95, -12.95, 1.2, 2.6, 2.2]] as const) { put(b, "box", x, yy + 1, z, w, h, .22, C.blood, FALL, { ...R, yaw: Math.PI / 4, p1: -.7 }); put(b, "box", x - .8, yy + 2.2, z - .8, w, .2, 2, C.blood, RIVER, { ...R, yaw: Math.PI / 4 }); for (const e of [-1, 1]) put(b, "box", x + e * .86, yy + 1.1, z - e * .86, .3, h + .5, .5, C.marble, MATTE, { ...G, yaw: Math.PI / 4 }) }
  // ---- green between the roofs
  for (const [x, z, h, yy] of [[-11.9, -17.8, 4.6, 1.9], [1.9, -21.6, 3.4, 3.4], [6.4, -16.8, 4.4, .2], [-17.6, -11.6, 4.2, 1.5], [-16.7, 2, 4, .2], [-21.7, -9.4, 3.6, 2.6]] as const) palm(b, x, z, h, .5 - (h % 1), yy, thing("town/palm"), .95)
  for (const [x, z, h, yy] of [[-6.6, -16.9, 3.6, .2], [2.6, -16.8, 3, .2], [-16.8, -6.3, 3, .2], [-13.6, -6.2, 2.6, .2], [-3.7, -20.8, 3.2, 1.9]] as const) put(b, "spire", x, yy, z, 1, h, 1, C.green, LEAF, { thing: thing("town/trees"), yaw: x })
  for (const [x, z, r, yy] of [[8.6, -13.6, 1.4, .8], [-9.3, -13.5, 1.2, .8], [-13.5, 2.4, 1.3, .8], [-13.6, -9, 1.2, .8], [-1.9, -17.4, 1.2, 2.5]] as const) { put(b, "clump", x, yy, z, r, r * .9, r, C.leaf, LEAF, { thing: thing("town/trees"), yaw: x }); put(b, "clump", x + r * .4, yy - .2, z + .1, r * .7, r * .6, r * .7, C.palm, LEAF, { thing: thing("town/trees"), yaw: z }) }
}
