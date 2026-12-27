/// What stands still in the garden. Made once, when the page opens.
import { Batch } from "./gl"
import { city } from "./city"
import { along, palm, C, CLOTH, FALL, GLOW, LAWN, LEAF, MATTE, put, RIVER, SWAY, thing, TILE, WINDOW, AWNING, type More } from "./kit"
import type { Shape } from "./mesh"
import { benches, BRIDGE, cypresses, hedges, lamps, palms } from "./ground"

/// Which way a lamp's arm points: over the nearer path.
export function arm(i: number): [number, number] { const [x, z] = lamps[i]!, e = Math.abs(Math.abs(x) - Math.abs(z)) < .1; return e ? [-Math.sign(x) * .7071, -Math.sign(z) * .7071] : Math.abs(x) > Math.abs(z) ? [0, -Math.sign(z)] : [-Math.sign(x), 0] }

function garden() {
  const b = new Batch(), ground = thing("garden/ground"), river = thing("garden/river")
  // the paved ground, in eight pieces, so that the river lies lower
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    put(b, "box", sx * 7.7, -.25, sz * 7, 10.6, .5, 12, C.marble, MATTE, { thing: ground }); put(b, "box", sx * 1.7, -.25, sz * 7.7, 1.4, .5, 10.6, C.marble, MATTE, { thing: ground })
    // the plaza's corner, and the lawn with a hem
    put(b, "box", sx * 3.45, .01, sz * 3.45, 2.1, .06, 2.1, C.marble, TILE, { thing: ground, p1: .95 })
    if (!(sx > 0 && sz > 0)) { put(b, "box", sx * 7.65, .05, sz * 7.65, 8.9, .14, 8.9, C.gold, MATTE, { thing: ground }); put(b, "box", sx * 7.65, .09, sz * 7.65, 8.5, .14, 8.5, C.lawn, LAWN, { thing: ground }) }
  }
  // the carpet the loose things hang over
  put(b, "box", 7.65, .05, 7.65, 8.9, .14, 8.9, C.blood, MATTE, { thing: ground }); put(b, "box", 7.65, .08, 7.65, 8.3, .14, 8.3, C.gold, MATTE, { thing: ground }); put(b, "box", 7.65, .11, 7.65, 7.8, .14, 7.8, C.turq, TILE, { thing: ground, p1: .513 })
  // the river
  put(b, "box", 0, -.45, 0, 26.1, .3, 2.1, C.blood, RIVER, { thing: river }); put(b, "box", 0, -.451, 0, 2.1, .3, 26.1, C.blood, RIVER, { thing: river }); put(b, "box", 0, -.449, 0, 4.9, .3, 4.9, C.blood, RIVER, { thing: river })
  for (const s of [-1, 1]) { put(b, "box", s * 13.1, -6.3, 0, .2, 12.3, 2, C.blood, FALL, { thing: river, p1: .02 }); put(b, "box", 0, -6.3, s * 13.1, 2, 12.3, .2, C.blood, FALL, { thing: river, p1: .02 }) }
  // the source
  put(b, "octo", 0, .02, 0, 3.7, 1.1, 3.7, C.marble, MATTE, { yaw: Math.PI / 8 }); put(b, "octo", 0, .5, 0, 4.1, .16, 4.1, C.gold, MATTE, { yaw: Math.PI / 8 }); put(b, "octo", 0, .53, 0, 3.5, .14, 3.5, C.blood, RIVER, { yaw: Math.PI / 8, thing: river })
  // the plinth: steps that go down and in
  for (const [y, w, h, c] of [[-.72, 26.6, .5, C.marble], [-1.9, 26, 1.9, C.lapis], [-3, 26.6, .34, C.gold], [-3.65, 21.4, 1, C.marble], [-4.5, 20.4, .8, C.lapis], [-5.05, 21, .26, C.gold], [-5.6, 15, .9, C.marble], [-6.35, 13.6, .7, C.lapis], [-7, 8, .7, C.marble], [-7.6, 4.4, .6, C.gold]] as const) {
    // cut where the falls come down, on the two sides that are seen
    if (w > 25) for (const sx of [-1, 1]) for (const sz of [-1, 1]) put(b, "box", sx * (w / 4 + .55), y, sz * (w / 4 + .55), w / 2 - 1.1, h, w / 2 - 1.1, c, MATTE, { thing: ground })
    else put(b, "box", 0, y, 0, w, h, w, c, MATTE, { thing: ground })
  }
  put(b, "box", 0, -2, 0, 24.6, 2.4, 24.6, C.deep, MATTE, { thing: ground })
  for (let i = 0; i < 7; i++) for (const s of [-1, 1]) {
    const a = s * (2.35 + i * 1.62)
    put(b, "niche", a, -2.7, 13.02, 1.16, 1.5, .1, i % 2 ? C.turq : C.marble); put(b, "niche", a, -2.62, 13.06, .72, 1.16, .1, i % 2 ? C.gold : C.coral)
    put(b, "niche", 13.02, -2.7, a, 1.16, 1.5, .1, i % 2 ? C.turq : C.marble, MATTE, { yaw: Math.PI / 2 }); put(b, "niche", 13.06, -2.62, a, .72, 1.16, .1, i % 2 ? C.gold : C.coral, MATTE, { yaw: Math.PI / 2 })
  }
  // the plaza goes on over the canals, on four flat stones; further out an arched bridge crosses each
  for (const e of [-1, 1]) for (const yaw of [0, Math.PI / 2]) {
    const x = yaw ? 0 : e * 3.45, z = yaw ? e * 3.45 : 0
    put(b, "box", x, -.02, z, 2.1, .12, 2.4, C.marble, TILE, { thing: ground, p1: .95, yaw })
    const bx = yaw ? 0 : e * BRIDGE, bz = yaw ? e * BRIDGE : 0
    put(b, "bridge", bx, .06, bz, 1.7, 1, 3.9, C.marble, MATTE, { thing: thing("garden/bridge"), yaw })
    for (const r of [-1, 1]) put(b, "parapet", bx + (yaw ? 0 : r * .82), .06, bz + (yaw ? r * .82 : 0), .13, 1, 3.9, C.lapis, MATTE, { thing: thing("garden/bridge"), yaw })
  }
  // benches
  const bench = (x: number, z: number, yaw: number, w = 1.9) => { const c = Math.cos(yaw), n = Math.sin(yaw), t = { yaw, thing: thing("garden/bench") }; put(b, "box", x, .47, z, w, .09, .56, C.wood, MATTE, t); for (const e of [-1, 1]) put(b, "box", x + c * e * w * .4, .24, z - n * e * w * .4, .14, .42, .5, C.marble, MATTE, t); put(b, "box", x - n * .27, .82, z - c * .27, w, .34, .07, C.wood, MATTE, t) }
  for (const [x, z, yaw, w] of benches) bench(x, z, yaw, w)
  // the walls at the back, and their gates
  for (const alongX of [true, false]) {
    const p = (shape: Shape, a: number, y: number, o: number, sa: number, sy: number, so: number, c: number[], mat = MATTE, th = 0) => alongX ? put(b, shape, a, y, o, sa, sy, so, c, mat, { thing: th }) : put(b, shape, o, y, a, sa, sy, so, c, mat, { thing: th, yaw: Math.PI / 2 })
    const wall = thing("garden/wall"), gate = thing(alongX ? "garden/gate-north" : "garden/gate-west")
    for (const s of [-1, 1]) {
      p("box", s * 8.2, .95, -12.6, 9.4, 1.9, .5, C.pink, MATTE, wall); p("box", s * 8.2, 1.95, -12.6, 9.5, .2, .7, C.marble, MATTE, wall)
      for (let i = 0; i < 9; i++) p("niche", s * (4 + i * 1.06), 2.05, -12.6, .72, .62, .34, C.marble, MATTE, wall)
      for (let i = 0; i < 6; i++) { p("niche", s * (4.4 + i * 1.5), .25, -12.34, 1.05, 1.4, .1, C.coral, MATTE, wall) }
      p("cyl", s * 3.2, 2.8, -12.6, .9, 5.6, .9, C.marble, MATTE, gate); p("cyl", s * 3.2, 5.5, -12.6, 1.2, .2, 1.2, C.gold, MATTE, gate); p("cyl", s * 3.2, 3.4, -12.6, 1.02, .22, 1.02, C.lapis, MATTE, gate); p("dome", s * 3.2, 5.6, -12.6, 1.05, 1.5, 1.05, C.turq, MATTE, gate); p("cyl", s * 3.2, 7.2, -12.6, .07, .5, .07, C.gold, MATTE, gate)
    }
    p("arch", 0, 0, -12.6, 5.9, 5.1, .9, C.lapis, MATTE, gate); p("arch", 0, 0, -12.5, 5.3, 4.55, .9, C.gold, MATTE, gate); p("arch", 0, 0, -12.4, 5, 4.3, .9, C.marble, MATTE, gate)
    for (let i = -2; i <= 2; i++) p("niche", i * 1.05, 5.1, -12.6, .7, .7, .5, C.marble, MATTE, gate)
  }
  // the palace
  const pal = { thing: thing("garden/palace") }, px = -7.9, pz = -7.9
  put(b, "box", px, .3, pz, 7.6, .5, 7.6, C.marble, MATTE, pal); put(b, "box", px, 2, pz, 6.2, 3, 6.2, C.deep, MATTE, pal)
  for (let i = -1; i <= 1; i++) { put(b, "arch", px + i * 2.2, .55, pz + 3.3, 2.2, 3, .4, C.pink, MATTE, pal); put(b, "arch", px + 3.3, .55, pz + i * 2.2, 2.2, 3, .4, C.pink, MATTE, { ...pal, yaw: Math.PI / 2 }) }
  put(b, "stairs", px + 4.35, .05, pz, 3.2, .5, 1, C.marble, MATTE, { ...pal, yaw: Math.PI / 2 }); put(b, "stairs", px, .05, pz + 4.35, 3.2, .5, 1, C.marble, MATTE, pal)
  for (let i = -1; i <= 1; i++) for (const side of [0, 1]) { // behind each arch a lit room, and a curtain drawn half aside
    const yaw = side ? Math.PI / 2 : 0, x = side ? px + 3.13 : px + i * 2.2, z = side ? pz + i * 2.2 : pz + 3.13
    put(b, "niche", x, .55, z, 1.56, 2.55, .06, C.deep, WINDOW, { ...pal, yaw, p1: .12 + (i + 2) * .05 + side * .08 })
    for (const e of [-1, 1]) put(b, "cloth", side ? px + 3.24 : x + e * .56, 2.45, side ? z + e * .56 : pz + 3.24, .52, 1.75, .3, i ? C.coral : C.gold, CLOTH, { ...pal, yaw, p1: i + e, p2: .16 })
    put(b, "lantern", side ? px + 3.55 : x, 2.55, side ? z : pz + 3.55, .24, .42, .24, C.gold, WINDOW, { ...pal, yaw, p1: .1 + i * .03 })
  }
  put(b, "rail", px, 4.19, pz + 3.36, 6.7, .42, .1, C.white, MATTE, pal); put(b, "rail", px + 3.36, 4.19, pz, 6.7, .42, .1, C.white, MATTE, { ...pal, yaw: Math.PI / 2 })
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; put(b, "niche", px + Math.sin(a) * 1.68, 4.2, pz + Math.cos(a) * 1.68, .7, .92, .1, C.deep, WINDOW, { ...pal, yaw: a, p1: .2 + i * .04 }) }
  put(b, "box", px, 3.65, pz, 7.7, .22, 7.7, C.gold, MATTE, pal); put(b, "box", px, 3.95, pz, 6.9, .4, 6.9, C.marble, MATTE, pal); put(b, "box", px, 4.16, pz, 6.3, .06, 6.3, C.coral, MATTE, pal)
  put(b, "octo", px, 4.7, pz, 3.6, 1.3, 3.6, C.marble, MATTE, { ...pal, yaw: Math.PI / 8 }); put(b, "octo", px, 5.4, pz, 4.1, .2, 4.1, C.gold, MATTE, { ...pal, yaw: Math.PI / 8 })
  put(b, "dome", px, 5.5, pz, 3.5, 4.1, 3.5, C.turq, MATTE, pal); put(b, "cyl", px, 9.8, pz, .1, 1, .1, C.gold, MATTE, pal); put(b, "ball", px, 9.75, pz, .34, .34, .34, C.gold, MATTE, pal)
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    const x = px + sx * 2.75, z = pz + sz * 2.75
    for (const ax of [-1, 1]) for (const az of [-1, 1]) put(b, "cyl", x + ax * .42, 4.7, z + az * .42, .13, 1.1, .13, C.marble, MATTE, pal)
    put(b, "box", x, 5.3, z, 1.4, .13, 1.4, C.lapis, MATTE, pal); put(b, "dome", x, 5.36, z, 1.05, 1.25, 1.05, C.white, MATTE, pal); put(b, "cyl", x, 6.7, z, .05, .4, .05, C.gold, MATTE, pal)
  }
  // the great tree
  const tree = { thing: thing("garden/tree") }, T = [7.4, 0, -7.2] as const, tp = (x: number, y: number, z: number) => [T[0] + x, T[1] + y, T[2] + z]
  put(b, "cone", T[0], .55, T[2], 1.9, 1.5, 1.9, C.wood, MATTE, tree); along(b, "thigh", tp(0, 0, 0), tp(.1, 2.5, .05), .52, .5, C.wood, MATTE, tree)
  for (const [x, y, z, r] of [[2, 4.4, .8, .3], [-2, 4.3, .6, .3], [.2, 4.6, 2.2, .26], [-.3, 4.7, -2, .28], [.2, 5.4, 0, .34], [2.7, 3.9, -1.2, .2]] as const) along(b, "thigh", tp(.08, 2.1, .04), tp(x, y, z), r, r, C.wood, MATTE, tree)
  along(b, "limb", tp(.3, 2.7, .3), tp(2.3, 3.36, 3.7), .15, .15, C.wood, MATTE, tree) // the bough that holds the swing
  put(b, "box", 9.1, 3.34, -4, 1.3, .12, .14, C.wood, MATTE, tree)
  for (const [x, y, z, r, k] of [[0, 5.6, 0, 4.4, 0], [2.2, 4.9, .9, 3.3, 1], [-2.2, 4.8, .7, 3.2, 1], [.3, 4.6, 2.3, 3, 0], [-.3, 5, -2.1, 3.3, 2], [1.4, 6.7, -.6, 2.8, 1], [-1.2, 6.8, .3, 2.6, 3], [3, 4.3, -1.2, 2.3, 2], [-3, 4.2, -.9, 2.2, 0], [2, 4.2, 2.4, 1.9, 2], [.3, 7.5, .1, 1.9, 3], [-2.3, 5.9, 1.3, 1.7, 3], [2.7, 5.9, .9, 1.6, 3], [.9, 5.7, 2.6, 1.6, 3]] as const) put(b, "clump", T[0] + x, y, T[2] + z, r, r * .78, r, [C.green, C.leaf, C.dark, C.palm][k]!, LEAF, { ...tree, yaw: x * 2 + z })
  for (let i = 0; i < 34; i++) { const a = i * 2.4, h = 3.7 + (i * 37 % 38) / 11, r = 2.62 - Math.abs(h - 5.1) * .3; put(b, "bead", T[0] + Math.cos(a) * r * 1.22, h, T[2] + Math.sin(a) * r * 1.22, .3, .38, .3, i % 3 ? C.gold : C.coral, LEAF, tree) }
  // cypresses, in the places a Persian garden gives them, and date palms
  let n = 0
  for (const [x, z, h] of cypresses) {
    const t = { thing: thing(`garden/cypress-${++n}`) }
    put(b, "cyl", x, .4, z, .2, .8, .2, C.wood, MATTE, t); put(b, "spire", x, .5, z, 1.3, h, 1.3, n % 2 ? C.dark : C.green, LEAF, { ...t, yaw: x + z }); put(b, "octo", x, .2, z, 1.1, .14, 1.1, C.marble, MATTE, t)
  }
  for (const [x, z, h, lean] of palms) palm(b, x, z, h, lean, .16, thing("garden/palm"))
  // flowers: marigolds, roses and tulips, in beds with a stone hem
  const bed = { thing: thing("garden/flower-bed") }
  put(b, "box", -7.55, .17, 7.95, 5.3, .1, 5, C.marble, MATTE, bed); put(b, "box", -7.55, .19, 7.95, 5, .12, 4.7, C.dark, MATTE, bed)
  for (let r = 0; r < 5; r++) for (let i = 0; i < 9; i++) {
    const x = -5.35 - i * .55, z = 6.05 + r * .95, k = (i * 7 + r * 5) % 4 * .06, t = { ...bed, p1: .22, yaw: i * 1.3 + r }
    put(b, "clump", x, .36, z, .5, .42, .5, (i + r) & 1 ? C.green : C.palm, LEAF, t)
    for (let q = 0; q < 2; q++) { const a = i * 2.1 + r * 1.7 + q * 3, fx = x + Math.cos(a) * .13, fz = z + Math.sin(a) * .13, c = [C.gold, C.blood, C.rose, C.coral, C.white][r]!; r % 2 ? put(b, "tulip", fx, .5 + k + q * .07, fz, .24, .3, .24, c, SWAY, t) : put(b, "clump", fx, .58 + k + q * .08, fz, .28, .22, .28, c, SWAY, { ...t, p1: .5 }) }
  }
  for (const [ax, az, bx, bz] of hedges) for (let i = 0; i < 11; i++) { const f = i / 10, x = ax + (bx - ax) * f, z = az + (bz - az) * f; put(b, "clump", x, .26, z, .5, .36, .5, i & 1 ? C.green : C.leaf, LEAF, { ...bed, yaw: i }); if (i % 2) put(b, "tulip", x, .36, z, .2, .26, .2, [C.blood, C.gold, C.rose][i % 3]!, SWAY, { ...bed, p1: .3 }) }
  // three stalls along the west wall: cloth, fruit, brass
  for (let i = 0; i < 3; i++) {
    const z = 4.9 + i * 2.5, x = -11.35, t = { thing: thing(`garden/stall-${i + 1}`) }, yaw = Math.PI / 2, c = [C.blood, C.turq, C.coral][i]!
    for (const e of [-1, 1]) for (const f of [0, 1]) put(b, "cyl", x - .55 + f * 1.5, 1.15 - f * .22, z + e * 1, .07, 2.2 - f * .44, .07, C.wood, MATTE, t)
    put(b, "awning", x - .65, 2.35, z, 2.3, 1.15, 1.95, c, AWNING, { ...t, yaw, p1: 6 }); put(b, "box", x + .25, .62, z, .8, .9, 1.9, C.wood, MATTE, t); put(b, "box", x + .25, 1.1, z, .95, .08, 2.05, C.sand, MATTE, t)
    for (let k = 0; k < 10; k++) { const kx = x + .05 + (k % 2) * .36, kz = z - .78 + Math.floor(k / 2) * .38
      if (i === 1) for (let q = 0; q < 3; q++) put(b, "bead", kx + (q - 1) * .09, 1.21 + (q === 1 ? .1 : 0), kz + (q === 1 ? .04 : 0), .2, .2, .2, k % 3 ? C.gold : k % 2 ? C.coral : C.leaf, MATTE, t)
      else if (i === 2) put(b, "pot", kx, 1.13, kz, .24, .3 + (k % 3) * .08, .24, k % 3 ? C.brass : C.gold, MATTE, t); else put(b, "box", kx, 1.2 + (k % 3) * .03, kz, .32, .14 + (k % 3) * .07, .3, [C.rose, C.gold, C.lapis, C.turq][k % 4]!, MATTE, t) }
    if (!i) for (let k = 0; k < 4; k++) put(b, "cloth", x + .85, 1.86, z - .75 + k * .5, .4, .85, .3, [C.gold, C.plum, C.turq, C.rose][k]!, CLOTH, { ...t, yaw, p1: k * 1.7, p2: .22 })
  }
  // the lamps' posts: a crook that holds the lantern out over the path
  lamps.forEach(([x, z], i) => { const t = { thing: thing(`garden/lamp-${i + 1}`) }, [dx, dz] = arm(i); put(b, "octo", x, .12, z, .46, .24, .46, C.black, MATTE, t); put(b, "cyl", x, 1.45, z, .1, 2.7, .1, C.black, MATTE, t); put(b, "bead", x, 2.82, z, .2, .2, .2, C.gold, MATTE, t); along(b, "limb", [x, 2.45, z], [x + dx * .34, 2.86, z + dz * .34], .035, .035, C.black, MATTE, t); along(b, "limb", [x + dx * .3, 2.86, z + dz * .3], [x + dx * .62, 2.8, z + dz * .62], .032, .032, C.black, MATTE, t) })
  city(b)
  return b
}
export const still = garden()

