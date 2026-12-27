/// How the state of the world is drawn, and the day over it. Drawing reads the state and never writes it.
import { along, C, CLOTH, GLOSS, GLOW, again, MATTE, put, STRIPE, thing, things } from "./kit"
import { drip, dropY, type Feel } from "./feel"
import { arm } from "./garden"
import { Batch, LIGHTS, type Disc, type Light, type M4 } from "./gl"
import { figure, held, names } from "./figure"
import { BIRDS, DIYAS, DRIFTERS, DUSK, KITES, LAMPS, PEOPLE, lamps, oB, oD, oK, oL, oS, oV, oY, SQ, stride, TICK } from "./sim"


const crateColours = [C.coral, C.gold, C.turq, C.rose, C.white, C.lapis, C.gold, C.coral]
for (let i = 0; i < DRIFTERS; i++) thing(i === 8 ? "garden/ball" : `garden/crate-${i + 1}`)
const dropThing = thing("garden/drop"), who = names.map(n => thing(`garden/${n}`))
/// A line of lanterns behind the source, from post to post. Each is lit a little after the one before.
const strings = [[-4.35, -4.35, 4.35, -4.35], [-4.35, -4.35, -4.35, 4.35]] as const, HUNG = 8, FIRST = DUSK - 420

export const FALL_TICKS = 34
export type Drip = { tick: number } | null
export function move(b: Batch, s: Float64Array, fresh: Drip, lampsOut: Float32Array, night: number, carried: number, feel: Feel) {
  b.clear(); again()
  const tick = s[TICK]!, time = tick / 60
  lampsOut.fill(0)
  for (let i = 0; i < DRIFTERS; i++) {
    const o = oD + i * stride.D, r = s[o + 16]!, q = [s[o + 6]!, s[o + 7]!, s[o + 8]!, s[o + 9]!], p: [number, number, number] = [s[o]!, s[o + 1]!, s[o + 2]!], t = thing(i === 8 ? "garden/ball" : `garden/crate-${i + 1}`), more = { q, thing: t, squash: s[o + SQ]! }
    if (i === 8) { put(b, "ball", ...p, r * 2, r * 2, r * 2, C.white, STRIPE, { ...more, p1: 3 }); continue }
    const w = r * 1.62, c = crateColours[i]!
    put(b, "boards", ...p, w, w, w, c, MATTE, more); put(b, "frame", ...p, w, w, w, i % 2 ? C.lapis : C.white, MATTE, more); put(b, "studs", ...p, w, w, w, i % 2 ? C.gold : C.brass, MATTE, more)
  }
  for (let i = 0; i < PEOPLE; i++) figure(b, s, i, who[i]!, feel.gaze, carried)
  if (carried > 0) lampsOut.set([held.lamp[0]!, held.lamp[1]!, held.lamp[2]!, carried * .9], 12 * 4)
  for (let i = 0; i < LAMPS; i++) { // each hangs from its post's arm, and swings
    const [x, z] = lamps[i]!, [dx, dz] = arm(i), on = s[oL + i]!, flick = on * (.92 + .08 * Math.sin(time * 9 + i * 2.1)), k = i * 4, ax = feel.swing[k]! + Math.sin(time * 1.7 + x + z * .6) * .05, az = feel.swing[k + 1]! + Math.sin(time * 1.4 + z) * .04
    const hx = x + dx * .6, hz = z + dz * .6, l = 1 / Math.hypot(ax, 1, az), u = [-ax * l, l, -az * l], c = [hx - u[0]! * .42, 2.8 - u[1]! * .42, hz - u[2]! * .42], t = thing(`garden/lamp-${i + 1}`)
    along(b, "limb", [hx, 2.8, hz], c, .014, .014, C.black, MATTE, { thing: t }); lantern(b, c, u, .4, on ? C.gold : C.marble, flick, t)
    lampsOut.set([c[0]!, 2.2, c[2]!, flick * .95], i * 4)
  }
  strings.forEach(([ax, az, bx, bz], j) => {
    let was = [ax, 2.75, az]
    for (let i = 1; i <= HUNG + 1; i++) {
      const f = i / (HUNG + 1), sway = Math.sin(time * 1.5 + i * .5 + j) * .07, p = [ax + (bx - ax) * f + (j ? sway : 0), 2.75 - 4 * f * (1 - f) * .42, az + (bz - az) * f + (j ? 0 : sway)]
      along(b, "limb", was, p, .013, .013, C.black); was = p; if (i > HUNG) break
      const on = Math.min(1, Math.max(0, (tick - FIRST - (j * HUNG + i) * 26) / 40)), tilt = Math.sin(time * 2 + i * 1.3 + j) * .12, l = 1 / Math.hypot(tilt, 1), u = j ? [tilt * l, l, 0] : [0, l, tilt * l]
      lantern(b, [p[0]! - u[0]! * .05, p[1]! - .06, p[2]! - u[2]! * .05], u, .24, [C.gold, C.coral, C.turq, C.rose][i % 4]!, on * (.9 + .1 * Math.sin(time * 7 + i * 3)), thing("garden/lantern-string"))
    }
  })
  const flock = thing("garden/bird")
  for (let i = 0; i < BIRDS; i++) bird(b, s, i, time, flock)
  for (let i = 0; i < KITES; i++) {
    const o = oK + i * stride.K, x = s[o]!, y = s[o + 1]!, z = s[o + 2]!, a = s[o + 3]! * .4, t = thing(`garden/kite-${i + 1}`)
    put(b, "kite", x, y, z, 2, 2, 2, i ? C.gold : C.blood, MATTE, { thing: t, basis: [Math.cos(a) * .75, Math.sin(a), .5, -Math.sin(a), Math.cos(a) * .93, .3, -.6, -.3, .8] })
    // the string, down to a hand on the palace roof or to a roof of the town. It hangs in a curve
    const e = i ? [-2.6, 8, -22.3] : held.kite, from = [x, y - .1, z]; let was = from
    for (let k = 1; k <= 7; k++) { const f = k / 7, p = [x + (e[0]! - x) * f, from[1]! + (e[1]! - from[1]!) * f - 4 * f * (1 - f) * .7, z + (e[2]! - z) * f]; along(b, "limb", was, p, .014, .014, C.white); was = p }
    was = [x, y - 1.15, z]
    for (let k = 1; k < 7; k++) { const p = [x - s[o + 3]! * .12 * k + Math.sin(time * 3.1 - k * .8) * .07 * k, y - 1.15 - k * .32, z - s[o + 5]! * .12 * k + Math.cos(time * 2.6 - k * .7) * .05 * k]; along(b, "limb", was, p, .012, .012, C.white); put(b, "flag", p[0]!, p[1]! + .08, p[2]!, .34, .24, .3, k % 2 ? C.gold : C.blood, CLOTH, { thing: t, yaw: k, p1: k, p2: .4 }); was = p }
  }
  for (let i = 0; i < DIYAS; i++) {
    const o = oY + i * stride.Y, on = s[o + 4]!; if (!on) continue
    const bob = Math.sin(time * 2 + i) * .012
    put(b, "octo", s[o]!, -.22 + bob, s[o + 1]!, .46, .1, .46, C.gold); put(b, "tulip", s[o]!, -.26 + bob, s[o + 1]!, .36, .16, .36, C.rose); put(b, "flame", s[o]!, -.1 + bob, s[o + 1]!, .17, (.36 + .05 * Math.sin(time * 11 + i * 2)) * on, .17, C.gold, GLOW, { p1: on })
  }
  // two boats: one is rowed, the other carries fruit and a lantern
  for (let i = 0; i < 2; i++) {
    const a = s[oV + i * stride.V]!, bob = Math.sin(time * 1.6 + i) * .02, t = { thing: thing("garden/boat"), yaw: i ? 0 : Math.PI / 2 }, at = (l: number, y: number, side = 0): [number, number, number] => i ? [side, y + bob, a + l] : [a + l, y + bob, -side]
    put(b, "hull", ...at(0, .02), 1.16, .74, 1.35, i ? C.turq : C.coral, MATTE, t); put(b, "hull", ...at(0, .05), 1.02, .6, 1.2, C.wood, MATTE, t)
    put(b, "box", ...at(-.55, -.02), .92, .06, .26, C.sand, MATTE, t); put(b, "box", ...at(.55, -.02), .92, .06, .26, C.sand, MATTE, t)
    if (i) { for (let k = 0; k < 9; k++) put(b, "bead", ...at(-.28 + (k % 3) * .22, -.02 + (k > 6 ? .12 : 0), -.2 + Math.floor(k / 3) % 3 * .2), .24, .24, .24, k % 2 ? C.gold : C.coral, MATTE, { thing: t.thing }); along(b, "limb", at(.95, .1), at(.95, 1.05), .03, .03, C.wood, MATTE, { thing: t.thing }); lantern(b, at(.95, 1.05), [0, 1, 0], .26, C.gold, night, t.thing) }
  }
  // the swing
  const a = s[oS]!, sx = 9.1, sy = 3.3, sz = -4, L = 2.6, sn = Math.sin(a), cs = Math.cos(a)
  for (const e of [-.45, .45]) put(b, "box", sx + e, sy - cs * L / 2, sz + sn * L / 2, .05, L, .05, C.white, MATTE, { basis: [1, 0, 0, 0, cs, sn, 0, -sn, cs] })
  put(b, "box", sx, sy - cs * L, sz + sn * L, 1.2, .1, .5, C.blood, MATTE, { thing: thing("garden/swing") })
  // the drop, and what it lets go
  const y = dropY(time), d = drip(tick)
  put(b, "drop", 0, y, 0, 3.5, 4, 3.5, C.blood, GLOSS, { thing: dropThing })
  lampsOut.set([0, 2, 0, .5 + night * .9], 13 * 4)
  const bead = (f: number, from: number, size: number) => { const w = Math.cos(f * 14) * .1 * (1 - f), h = from - (from - .58) * f * f; put(b, "drop", 0, h, 0, size * (1 - w), size * (1.12 + w * 2 + f * .25), size * (1 - w), C.blood, GLOSS, { thing: dropThing, p1: 1 }) }
  if (d.fall >= 0) bead(d.fall, y - .55, .5)
  const crown = (age: number, n: number, up: number, size: number) => { if (age > 0 && age < .7) for (let k = 0; k < n; k++) { const a = k / n * TAU + n, h = .6 + up * age - 6 * age * age; if (h > .55) put(b, "ball", Math.cos(a) * age * up * .42, h, Math.sin(a) * age * up * .42, size * (1 - age), size * (1 - age), size * (1 - age), C.blood, GLOSS, { thing: dropThing, p1: 1 }) } }
  crown(d.age, 7, 2.6, .2)
  if (fresh) { const t = tick - fresh.tick; if (t >= 0 && t < FALL_TICKS) bead(t / FALL_TICKS, y - .3, .8); crown((t - FALL_TICKS) / 60, 11, 3.6, .3) }
}
const TAU = Math.PI * 2

/// A lantern hung by its top: `u` is which way is up for it.
function lantern(b: Batch, p: number[], u: number[], size: number, c: number[], on: number, t: number) {
  const l = Math.hypot(u[1]!, u[0]!) || 1, r = [u[1]! / l, -u[0]! / l, 0], f = [-u[2]! * r[1]!, u[2]! * r[0]!, r[1]! * u[0]! - r[0]! * u[1]!].map(v => -v), w = [r[0]!, u[0]!, f[0]!, r[1]!, u[1]!, f[1]!, r[2]!, u[2]!, f[2]!]
  put(b, "lantern", p[0]! - u[0]! * size * .55, p[1]! - u[1]! * size * .55, p[2]! - u[2]! * size * .55, size * .95, size * 1.15, size * .95, c, GLOW, { p1: on, thing: t, basis: w })
  put(b, "octo", p[0]! - u[0]! * size * 1.1, p[1]! - u[1]! * size * 1.1, p[2]! - u[2]! * size * 1.1, size * .46, size * .14, size * .46, C.black, MATTE, { thing: t, basis: w })
}

function bird(b: Batch, s: Float64Array, i: number, time: number, t: number) {
  const o = oB + i * stride.B, vx = s[o + 3]!, vy = s[o + 4]!, vz = s[o + 5]!, down = s[o + 6] === 2, green = i % 5 === 1, k = green ? .68 : .78
  let l = Math.hypot(vx, down ? 0 : vy, vz) || 1, fx = vx / l, fy = down ? 0 : vy / l * .7, fz = vz / l
  if (l < .001) { fx = 1; fz = 0 }
  let x = s[o]!, y = s[o + 1]!, z = s[o + 2]!
  if (down) { const p = Math.sin(time * 2.3 + i * 2.4), peck = Math.max(0, p - .35) * 1.4 * (.65 + .35 * Math.sin(time * 17 + i)); fy = .22 - peck * 1.15; y += .24 * k + (s[o + 7]! > 0 ? Math.sin(s[o + 7]! / 14 * Math.PI) * .16 : 0) }
  l = Math.hypot(fx, fy, fz); fx /= l; fy /= l; fz /= l
  const g = Math.hypot(fx, fz) || 1, rx = fz / g, rz = -fx / g, ux = fy * rz, uy = fz * rx - fx * rz, uz = -fy * rx, c = green ? C.leaf : C.white
  put(b, "bird", x, y, z, k, k, k, c, MATTE, { thing: t, basis: [rx, ux, fx, 0, uy, fy, rz, uz, fz] })
  put(b, "cone", x + fx * .56 * k + ux * .08 * k, y + fy * .56 * k + uy * .08 * k, z + fz * .56 * k + uz * .08 * k, .09, .16, .09, green ? C.blood : C.gold, MATTE, { thing: t, basis: [rx, fx, ux, 0, fy, uy, rz, fz, uz] })
  const glide = Math.min(1, Math.max(0, Math.sin(time * .9 + i * 1.3) * 1.6 - .4 - vy * .5)), flap = Math.sin(time * 15 + i * 1.7) * .85 * (1 - glide) + .14 + glide * .12
  for (const e of [-1, 1]) {
    if (down) { // folded along the back
      const wx = -fx * .95 + rx * e * .12, wy = -fy * .95 + .02, wz = -fz * .95 + rz * e * .12
      put(b, "wing", x + rx * e * .13 * k + fx * .2 * k + ux * .1, y + fy * .2 * k + uy * .1 * k, z + rz * e * .13 * k + fz * .2 * k + uz * .1, .95 * k, .9 * k, .8 * k, green ? C.green : C.dove, MATTE, { thing: t, basis: [wx, rx * e, ux, wy, 0, uy, wz, rz * e, uz] }); continue
    }
    const co = Math.cos(flap) * e, sn = Math.sin(flap)
    put(b, "wing", x + ux * .06, y + uy * .06, z + uz * .06, 1.35 * k, 1.35 * k, 1.35 * k, green ? C.green : C.dove, MATTE, { thing: t, basis: [rx * co + ux * sn, ux, fx, uy * sn, uy, fy, rz * co + uz * sn, uz, fz] })
  }
}

// ---- the day

const oklab = (h: string) => {
  const [r, g, b] = lin2(h), l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b)
  return [.2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s]
}
const lin2 = (h: string) => [1, 3, 5].map(i => { const v = parseInt(h.slice(i, i + 2), 16) / 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4 }) as [number, number, number]
const unlab = ([L, a, b]: number[]) => {
  const l = (L! + .3963377774 * a! + .2158037573 * b!) ** 3, m = (L! - .1055613458 * a! - .0638541728 * b!) ** 3, s = (L! - .0894841775 * a! - 1.291485548 * b!) ** 3
  return [4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s].map(v => Math.min(1, Math.max(0, v)))
}
/// The sky holds still while a section is read, and turns between two of them: from, to, sky, sun, light of the sky.
const day: [number, number, string, string, string][] = [
  [0, .07, "#a90d1b", "#ffc48e", "#9c6272"], [.095, .125, "#b8141d", "#ffc795", "#9c6470"], [.175, .235, "#f6a51f", "#ffe0ad", "#8c7a72"], [.28, .325, "#ffd15c", "#fff0cf", "#93908a"], [.35, .352, "#ffeecb", "#fff6e2", "#9a9c98"],
  [.385, .435, "#8fd3cb", "#fff8e6", "#8fa3a6"], [.48, .54, "#c9e8e2", "#fff4dc", "#93a4a8"], [.585, .63, "#ffb4a2", "#ffdcae", "#94808a"], [.675, .725, "#f28a3e", "#ff9f58", "#7d5f72"], [.775, .82, "#a90d1b", "#e85a3c", "#5b3560"], [.87, .92, "#420a30", "#6a3b78", "#39306e"], [.965, 1, "#12143f", "#33407e", "#2c3474"],
]
const labs = day.map(([t, end, a, b, c]) => ({ t, end, sky: oklab(a), sun: oklab(b), amb: oklab(c) }))
const mixv = (a: number[], b: number[], f: number) => a.map((v, i) => v + (b[i]! - v) * f)
export function sky(p: number): { sky: number[]; css: string; lum: number; light: Pick<Light, "sunDir" | "sunCol" | "skyCol" | "night" | "ink" | "haze">; discs: Disc[] } {
  p = Math.min(1, Math.max(0, p))
  let i = 0; while (i + 2 < labs.length && labs[i + 1]!.t < p) i++
  const a = labs[i]!, b = labs[i + 1]!, f0 = Math.min(1, Math.max(0, (p - a.end) / (b.t - a.end))), f = f0 * f0 * (3 - 2 * f0)
  const s = unlab(mixv(a.sky, b.sky, f)), sun = unlab(mixv(a.sun, b.sun, f)), amb = unlab(mixv(a.amb, b.amb, f))
  const lum = .2126 * s[0]! + .7152 * s[1]! + .0722 * s[2]!
  const enc = s.map(v => Math.round(255 * (v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055)))
  const night = Math.min(1, Math.max(0, (p - .76) / .16))
  // from low in the east, over the front of the garden, to low in the west; then the moon
  const w = Math.min(1, p / .8), az = 1.75 - w * 2.0, el = p > .84 ? .75 : .3 + Math.sin(Math.min(1, w) * Math.PI) * .72
  const dir = [Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)]
  const power = p > .84 ? .75 : p > .78 ? .75 : 1.45
  const discs: Disc[] = []
  if (night > 0) for (let k = 0; k < 130; k++) {
    const h = Math.sin(k * 91.7) * 43758.5, x = (h - Math.floor(h)) * 2 - 1, g = Math.sin(k * 47.3) * 9631.7, y = (g - Math.floor(g)) * 2 - 1, r = .0016 + ((k * 7919) % 97) / 97 * .003
    discs.push([x, y, r, 1, .93, .8, night * (.35 + (k % 5) * .13), 1, .5])
  }
  return { sky: s, css: `rgb(${enc.join(" ")})`, lum, light: { sunDir: dir, sunCol: sun.map(v => v * power), skyCol: amb.map(v => v * 1.55), night, ink: [.05, .055, .2], haze: enc.map(v => v / 255) }, discs }
}

export function project(vp: M4, x: number, y: number, z: number): [number, number, number] {
  const w = vp[3]! * x + vp[7]! * y + vp[11]! * z + vp[15]!
  return [(vp[0]! * x + vp[4]! * y + vp[8]! * z + vp[12]!) / w, (vp[1]! * x + vp[5]! * y + vp[9]! * z + vp[13]!) / w, w]
}
export { Batch, LIGHTS, things }
export { still } from "./garden"
