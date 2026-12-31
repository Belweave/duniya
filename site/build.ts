// Builds the page into ./dist. No dependency beyond Bun. `bun build.ts` for a release, dev.ts for work.
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs"
import { join } from "node:path"
import { fresh, hash, tick } from "./src/sim"

const here = import.meta.dir
export const out = process.env.OUT ?? join(here, "dist")

/// The page's own tape, run here. The reader's machine is held against these.
function hashes() {
  const s = fresh(), all: string[] = []
  for (let i = 1; i <= 10000; i++) { tick(s); if (i % 100 === 0) all.push(hash(s)) }
  return all
}

/// The demos are programs, and none of them is in the repository: `tools/demos.py` makes them in out/demos. A release without one is refused.
function demos(mark: string, dev: boolean) {
  cpSync(join(here, "demos"), join(out, "demos"), { recursive: true })
  const page = readFileSync(join(here, "demos/index.html"), "utf8").replaceAll("<!-- mark -->", mark)
  writeFileSync(join(out, "demos/index.html"), page.replace(/<!-- size ([a-z-]+) -->/g, (_, name) => {
    const from = join(here, "../out/demos", name)
    if (!existsSync(join(from, "index.html"))) { if (dev) return "Not made yet, nothing"; throw new Error(`the demo ${name} is not made: tools/demos.py ${name}`) }
    cpSync(from, join(out, "demos", name), { recursive: true })
    return `${(readdirSync(from).filter(f => f !== "notices.txt").reduce((n, f) => n + Bun.gzipSync(readFileSync(join(from, f))).length, 0) / 1e6).toFixed(1)} MB`
  }))
}

/// Dhak is a program of its own, in a repository of its own: `dhak live out/tools/dhak.html` makes its page. A release without it is refused.
/// Its script policy names its own two scripts by their hash. A site can give the sound's thread a file, so it gets one.
function dhak(dev: boolean) {
  const from = join(here, "../out/tools/dhak.html"), to = join(out, "tools/dhak")
  if (!existsSync(from)) { if (dev) return; throw new Error("Dhak's page is not made: in its folder, bin/dhak live PATH_TO_DUNIYA/out/tools/dhak.html") }
  const page = readFileSync(from, "utf8"), scripts = [...page.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]!)
  if (scripts.length !== 2 || page.split("<!-- site -->").length !== 2) throw new Error("Dhak's page is not the one this build knows")
  const seals = scripts.map(s => `'sha256-${new Bun.CryptoHasher("sha256").update(s).digest("base64")}'`).join(" ")
  const head = `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self' 'wasm-unsafe-eval' ${seals}; style-src 'unsafe-inline'; img-src 'self'; font-src data:; base-uri 'none'; form-action 'none'">\n` + readFileSync(join(here, "tools/dhak-head.html"), "utf8").trim()
  mkdirSync(to, { recursive: true })
  writeFileSync(join(to, "index.html"), page.replace("<!-- site -->", () => head))
  writeFileSync(join(to, "motor.js"), scripts[0]!)
  cpSync(join(here, "tools/dhak.png"), join(to, "card.png"))
}

export async function build(dev = false) {
  mkdirSync(out, { recursive: true })
  const js = await Bun.build({
    entrypoints: [join(here, "src/main.ts"), join(here, "src/twin.ts")].filter(existsSync),
    outdir: out,
    minify: !dev,
    target: "browser",
    format: "esm",
    naming: "[name].js",
    define: { HASHES: JSON.stringify(hashes()) },
  })
  if (!js.success) throw new AggregateError(js.logs, "the page's code did not build")
  // The mark lives in one file. Swap mark.svg and the header, the footer and the favicon follow.
  const mark = readFileSync(join(here, "mark.svg"), "utf8").replace(/<\?xml.*?\?>/, "").trim()
  let html = readFileSync(join(here, "index.html"), "utf8").replaceAll("<!-- mark -->", mark)
  let n = 0
  const setup = readFileSync(join(here, "setup.html"), "utf8").trim()
  html = html.replaceAll("<!-- setup -->", () => setup.replaceAll("-N\"", `-${++n}"`))
  if (dev) html = html.replace("</body>", `<script>new EventSource("/__live").onmessage=e=>{if(e.data==="css"){for(const l of document.querySelectorAll('link[rel=stylesheet]'))l.href=l.href.split("?")[0]+"?"+Date.now()}else location.reload()}</script></body>`)
  writeFileSync(join(out, "index.html"), html)
  for (const f of ["style.css", "favicon.svg", "still.webp", "still-phone.webp", "engine", "brand", "card.png", "touch.png", "llms.txt", "fonts", "robots.txt", "404.html"]) {
    const from = join(here, f)
    if (existsSync(from)) cpSync(from, join(out, f), { recursive: true })
  }
  demos(mark, dev)
  dhak(dev)
  // The one installer, served beside the page that names it.
  cpSync(join(here, "../tools/install/install.sh"), join(out, "install.sh"))
}

if (import.meta.main) {
  rmSync(out, { recursive: true, force: true })
  await build()
  console.log("built", out)
}
