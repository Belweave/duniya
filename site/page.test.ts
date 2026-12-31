import { expect, test } from "bun:test"
import { asHelp, asTool, read } from "./src/define"
import { wear } from "./src/figure"
import { blocks, outX, outZ, posts, wet } from "./src/ground"
import { fresh, FOOT, girth, GO, hash, LX, oL, oW, PEOPLE, people, RX, stride, tick, U, WAY } from "./src/sim"
import { DRIP, drip, Feel } from "./src/feel"
import { Batch, LIGHTS } from "./src/gl"
import { move } from "./src/scene"
import { Tape } from "./src/tape"

test("the same tape gives the same bits, and one flipped bit does not", () => {
  const run = (flip: boolean) => { const s = fresh(); for (let i = 0; i < 3000; i++) { if (flip && i === 1500) new Uint32Array(s.buffer)[17]! ^= 1 << 18; tick(s) } return hash(s) }
  expect(run(false)).toBe(run(false))
  expect(run(true)).not.toBe(run(false))
})
test("rewinding and coming forward lands on the same hash, with an edit on the way", () => {
  const t = new Tape(), at: Record<number, string> = {}
  t.to(1000); t.edit({ tick: 1000, kind: "swap", floatAt: 5, push: 2 })
  for (const k of [1000, 1001, 1777, 4000]) { t.to(k); at[k] = t.hash() }
  for (const k of [1777, 1000, 4000, 1001]) { t.to(k); expect(t.hash()).toBe(at[k]!) }
  const plain = new Tape(); plain.to(4000); expect(plain.hash()).not.toBe(at[4000]!)
})
test("a new edit after a rewind forgets the old future", () => {
  const t = new Tape(); t.to(500); t.edit({ tick: 500, kind: "push", thing: 0, x: 5, y: 5, z: 0 }); t.to(900); const a = t.hash()
  t.to(500); t.edit({ tick: 500, kind: "push", thing: 0, x: 5, y: 5, z: 0 }); t.to(900); expect(t.hash()).toBe(a)
})
test("the page's own definition is read, an added argument reaches the tool, and a missing doc is refused", async () => {
  const src = (await Bun.file(import.meta.dir + "/index.html").text()).match(/<textarea id="def"[^>]*>([\s\S]*?)<\/textarea>/)![1]!
  const c = read(src); if (typeof c === "string") throw new Error(c)
  expect(c.name).toBe("push"); expect(asHelp(c)).toContain("duniya push <thing> --by")
  const more = read(src.replace(/\n\}\s*$/, "\n    /// Turn it.\n    spin: f32 = 0.0,\n}")); if (typeof more === "string") throw new Error(more)
  expect(JSON.parse(asTool(more)).inputSchema.properties.spin.type).toBe("number")
  expect(read(src.replace("    /// The impulse.\n", ""))).toContain("by")
})
test("the springs for the eye, the hand and the drawing never write to the world", () => {
  const t = new Tape(), plain = new Tape(), f = new Feel(), b = new Batch(), lamps = new Float32Array(LIGHTS * 4)
  for (let i = 1; i <= 400; i++) {
    t.to(i); plain.to(i)
    f.aim({ eye: [40, 25, 40], at: [0, 1, 0], fov: .36 }, 1.6, Math.sin(i / 9) * .3, Math.cos(i / 13) * .3); f.point(t.state, true); if (i % 40 === 0) { f.press(); f.land(t.state) }
    f.step(t.state, 1 / 60, false, -1); move(b, t.state, null, lamps, .5, .5, f)
  }
  expect(f.busy).toBe(true); expect(t.hash()).toBe(plain.hash())
  // and left alone they come to rest, so that nothing is drawn for nothing
  f.gone(); for (let i = 0; i < 900; i++) f.step(t.state, 1 / 60, false, -1)
  expect(f.busy).toBe(false)
})
test("the drop drips by the tick alone", () => { for (const k of [0, 100, 240, 300]) expect(drip(k + DRIP * 7)).toEqual(drip(k)) })
test("all day long nobody walks through anybody, through a solid thing or over the water, and nobody is stuck", () => {
  const s = fresh(), W = stride.W, wrong: string[] = [], on = people.map((p, i) => i).filter(i => !people[i]!.ride && people[i]!.y === undefined), sits = new Set([8, 9, 12]), slack = .03
  const far = new Float64Array(PEOPLE), idle = new Float64Array(PEOPLE), was = new Float64Array(PEOPLE * 2)
  // the room each is given is at least what they wear
  for (const i of on) expect(girth[i]!).toBeGreaterThanOrEqual(wear[i]!.k * wear[i]!.wide * 1.09 - .005)
  for (const i of on) { was[i * 2] = s[oW + i * W]!; was[i * 2 + 1] = s[oW + i * W + 2]! }
  for (let t = 1; t <= 10000; t++) {
    tick(s)
    for (const i of on) {
      const o = oW + i * W, x = s[o]!, z = s[o + 2]!, d = Math.hypot(x - was[i * 2]!, z - was[i * 2 + 1]!); far[i]! += d; was[i * 2] = x; was[i * 2 + 1] = z
      if (d * 60 > 3.2) wrong.push(`${t}: ${i} is thrown`)
      if (s[o + GO]! > .35 && d * 60 < s[o + GO]! * .4) idle[i]!++
      if (wet(x, z, .1)) wrong.push(`${t}: ${i} over the water by ${Math.hypot(outX, outZ)}`)
      for (const [q, k] of [[LX, 0], [RX, 1]] as const) if (!(s[o + U]! > 0 && s[o + FOOT] === k) && wet(s[o + q]!, s[o + q + 1]!, .03)) wrong.push(`${t}: a foot of ${i} in the water`)
      if (!sits.has(i)) {
        for (const [a, b, r] of posts) if (Math.hypot(a - x, b - z) < r + girth[i]! - slack) wrong.push(`${t}: ${i} in the post at ${a}, ${b}`)
        for (const [a, b, c, e] of blocks) if (Math.hypot(Math.max(a - x, 0, x - b), Math.max(c - z, 0, z - e)) < girth[i]! - slack) wrong.push(`${t}: ${i} in the block at ${a}, ${c}`)
      }
      for (const j of on) if (j > i && !(sits.has(i) && sits.has(j)) && Math.hypot(s[oW + j * W]! - x, s[oW + j * W + 2]! - z) < girth[i]! + girth[j]! - slack) wrong.push(`${t}: ${i} in ${j}`)
    }
  }
  expect(wrong.slice(0, 5)).toEqual([])
  for (const i of on) if (people[i]!.ways.length > 1) { expect(far[i]!).toBeGreaterThan(25); expect(s[oW + i * W + WAY]!).toBeGreaterThan(18); expect(idle[i]!).toBeLessThan(150) }
  for (let k = 0; k < 12; k++) expect(s[oL + k]!).toBe(1)
})
test("every demo that the page lists has its folder's link, two pictures and a size, and the server's rules let its program run", async () => {
  const at = import.meta.dir + "/demos/", page = await Bun.file(at + "index.html").text(), made = await Bun.file(import.meta.dir + "/../tools/demos.py").text()
  const names = [...page.matchAll(/<!-- size ([a-z-]+) -->/g)].map(m => m[1]!)
  expect(names.length).toBeGreaterThan(0)
  for (const n of names) {
    expect(page.split(`href="/demos/${n}/"`).length).toBe(3); expect(made).toContain(`"${n}": (`)
    for (const f of [`${n}.webp`, `${n}-small.webp`]) { expect(page).toContain(f); expect(await Bun.file(at + f).exists()).toBe(true) }
  }
  // Vercel takes the last rule that fits. A demo's page brings its own script policy; the list of them keeps the site's.
  const rules = (await Bun.file(import.meta.dir + "/vercel.json").json()).headers as { source: string, headers: { key: string, value: string }[] }[]
  const says = (path: string, key: string) => rules.filter(r => new RegExp(`^${r.source}$`).test(path)).flatMap(r => r.headers).findLast(h => h.key === key)?.value
  for (const path of ["/", "/demos/"]) expect(says(path, "Content-Security-Policy")).toContain("script-src 'self';")
  expect(says(`/demos/${names[0]}/`, "Content-Security-Policy")).toBe("frame-ancestors 'none'")
  expect(says("/tools/dhak/", "Content-Security-Policy")).toBe("frame-ancestors 'none'")
  expect(says(`/demos/${names[0]}/a.0123456789ab.wasm`, "Cache-Control")).toContain("immutable")
  expect(says(`/demos/${names[0]}/`, "Cache-Control")).toBeUndefined()
})
