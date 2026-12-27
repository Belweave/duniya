/// Reads one command's definition and writes the three things an agent, a person and a guide need.
/// A small model of what `cmd.Command` does at compile time (pkg/cmd). It knows just enough Blood for this box.
export type Field = { name: string; type: string; doc: string; unit: string; positional: boolean; fallback: string | null }
export type Command = { name: string; doc: string; when: string; example: string; fields: Field[] }

export function read(src: string): Command | string {
  const head = src.match(/pub struct (\w+)\s*\{([\s\S]*)\}\s*$/)
  if (!head) return "no `pub struct Name { .. }` here"
  const before = src.slice(0, head.index)
  const doc = [...before.matchAll(/^\s*\/\/\/ ?(.*)$/gm)].map(m => m[1]).join(" ").trim()
  if (!doc) return "the command has no `///` line saying what it does"
  const attr = (k: string, s: string) => s.match(new RegExp(`${k}:\\s*"([^"]*)"`))?.[1] ?? ""
  const fields: Field[] = []
  let pending = "", unit = "", positional = false
  for (const raw of head[2]!.split("\n")) {
    const line = raw.trim()
    if (!line) continue
    if (line.startsWith("///")) { pending += (pending ? " " : "") + line.slice(3).trim(); continue }
    if (line.startsWith("@")) { unit = attr("unit", line) || unit; positional ||= /positional:\s*true/.test(line); continue }
    const f = line.match(/^(\w+)\s*:\s*([\w.<>]+)\s*(?:=\s*([^,]+))?,?$/)
    if (!f) return `cannot read this line: ${line}`
    if (!pending) return `the argument \`${f[1]}\` has no \`///\` line`
    fields.push({ name: f[1]!, type: f[2]!, doc: pending, unit, positional, fallback: f[3]?.trim() ?? null })
    pending = ""; unit = ""; positional = false
  }
  return { name: head[1]!.replace(/(?!^)([A-Z])/g, "-$1").toLowerCase(), doc, when: attr("when", before), example: attr("example", before), fields }
}
const kind = (t: string) => /^(u|i)\d+$/.test(t) ? "integer" : /^f\d+$/.test(t) ? "number" : t === "bool" ? "boolean" : "string"

export const asHelp = (c: Command) => {
  const use = c.fields.map(f => f.positional ? `<${f.name}>` : f.fallback === null ? `--${f.name} <${f.name}>` : `[--${f.name} <${f.name}>]`).join(" ")
  return `$ duniya ${c.name} --help\n${c.doc}\n\nduniya ${c.name} ${use}\n\n` + c.fields.map(f => `  ${f.positional ? `<${f.name}>` : `--${f.name}`}  ${f.doc}${f.unit ? ` (${f.unit})` : ""}${f.fallback !== null ? ` [${f.fallback}]` : ""}`).join("\n")
}
export const asTool = (c: Command) => JSON.stringify({
  name: c.name, description: c.doc,
  inputSchema: {
    type: "object",
    properties: Object.fromEntries(c.fields.map(f => [f.name, { type: kind(f.type), description: f.doc + (f.unit ? ` (${f.unit})` : "") }])),
    required: c.fields.filter(f => f.fallback === null).map(f => f.name),
  },
}, null, 2)
export const asGuide = (c: Command) => `# ${c.name}\n\n${c.doc}\n\nUse it when ${c.when || "…"}.\n\n` + c.fields.map(f => `- \`${f.name}\`: ${f.doc}`).join("\n") + (c.example ? `\n\nExample: \`${c.example}\`` : "")
