// Serves ./dist at http://localhost:4327 and rebuilds on every save. A build that fails leaves the last good page up.
import { watch } from "node:fs"
import { readFileSync } from "node:fs"
import { join } from "node:path"
import { out } from "./build"

const port = Number(process.env.PORT ?? 4327)
const readers = new Set<ReadableStreamDefaultController>()
// in a process of its own, so that a change to build.ts or sim.ts is taken too
const build = async () => { const p = Bun.spawn(["bun", "-e", `await (await import(${JSON.stringify(join(import.meta.dir, "build.ts"))})).build(true)`], { stdout: "inherit", stderr: "inherit" }); if (await p.exited) throw new Error("the build failed; the last good page stays up") }
await build()
Bun.serve({
  port,
  idleTimeout: 0,
  async fetch(req) {
    const path = decodeURIComponent(new URL(req.url).pathname)
    if (path === "/__live") {
      let me: ReadableStreamDefaultController
      return new Response(new ReadableStream({
        start(c) { me = c; readers.add(c); c.enqueue(": hello\n\n") },
        cancel() { readers.delete(me) },
      }), { headers: { "content-type": "text/event-stream", "cache-control": "no-store" } })
    }
    if (path.includes("..")) return new Response("no", { status: 400 })
    const file = Bun.file(join(out, path.endsWith("/") ? path + "index.html" : path))
    if (!(await file.exists())) return new Response("not found", { status: 404 })
    return new Response(file, { headers: { "cache-control": "no-store" } })
  },
})
console.log(`http://localhost:${port}`)
// On macOS copying a file into ./dist also tells of a change to the original. Only new bytes count.
const known = new Map<string, unknown>()
const isNew = (name: string) => { let h: unknown = 0; try { h = Bun.hash(readFileSync(join(import.meta.dir, name))) } catch {} const was = known.get(name); known.set(name, h); return was !== h }
for (const name of new Bun.Glob("**/*.{ts,css,html,svg,txt,png,webp,woff2}").scanSync(import.meta.dir)) if (!/^(dist|node_modules|shots)/.test(name)) isNew(name)
let timer: ReturnType<typeof setTimeout>, onlyCss = true
watch(import.meta.dir, { recursive: true }, (_, name) => {
  if (!name || /^(dist|node_modules|shots|\.)/.test(name) || !/\.(ts|css|html|svg|txt|png|webp|woff2)$/.test(name) || !isNew(name)) return
  if (!name.endsWith(".css")) onlyCss = false
  clearTimeout(timer)
  timer = setTimeout(async () => {
    const say = onlyCss ? "css" : "all"
    onlyCss = true
    try {
      await build()
      for (const r of readers) try { r.enqueue(`data: ${say}\n\n`) } catch { readers.delete(r) }
    } catch (e) { console.error(e) }
  }, 120)
})
