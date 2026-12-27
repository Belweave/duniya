/// The agent / terminal switch and every copy button.
export function setup() {
  for (const box of document.querySelectorAll<HTMLElement>("[data-setup]")) {
    const tabs = [...box.querySelectorAll<HTMLButtonElement>("[role=tab]")]
    const panes = [...box.querySelectorAll<HTMLElement>("[role=tabpanel]")]
    const pick = (i: number, focus = false) => {
      tabs.forEach((t, k) => { t.setAttribute("aria-selected", String(k === i)); t.tabIndex = k === i ? 0 : -1 })
      panes.forEach((p, k) => { p.hidden = k !== i })
      if (focus) tabs[i]!.focus()
    }
    tabs.forEach((t, i) => {
      t.onclick = () => pick(i)
      t.onkeydown = e => {
        const d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0
        if (d) { e.preventDefault(); pick((i + d + tabs.length) % tabs.length, true) }
      }
    })
    pick(0)
    for (const b of box.querySelectorAll<HTMLButtonElement>(".copy")) b.onclick = async () => {
      const text = b.parentElement!.querySelector("pre")!.textContent!
      try { await navigator.clipboard.writeText(text); b.textContent = "Copied" }
      catch { getSelection()?.selectAllChildren(b.parentElement!.querySelector("pre")!); b.textContent = "Press ⌘C" }
      setTimeout(() => { b.textContent = "Copy" }, 1600)
    }
  }
}
