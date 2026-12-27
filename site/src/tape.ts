/// The tape: what was done at which tick, and a kept copy of the world every so often.
/// Going back is taking the nearest copy and stepping forward from it.
import { apply, fresh, hash, tick, TICK, type Edit } from "./sim"

const EVERY = 50
export class Tape {
  edits: Edit[] = []
  private kept: Float64Array[] = [fresh()]
  state = fresh()

  get at() { return this.state[TICK]! }

  /// Steps a copy forward until the copies reach `to`. Called in idle time, so that a long scroll has little to do.
  warm(to: number, budget = 6) {
    const end = performance.now() + budget
    while ((this.kept.length - 1) * EVERY < to) {
      const s = this.kept[this.kept.length - 1]!.slice()
      for (let i = 0; i < EVERY; i++) this.one(s)
      this.kept.push(s)
      if (performance.now() > end) return false
    }
    return true
  }

  private one(s: Float64Array) {
    const t = s[TICK]!
    for (const e of this.edits) if (e.tick === t) apply(s, e)
    tick(s)
  }

  /// Takes the world to a tick, back or forward. Returns how many ticks were stepped to get there.
  to(t: number) {
    t = Math.max(0, Math.round(t))
    let n = 0
    if (t < this.at || t - this.at > EVERY) {
      this.warm(t - t % EVERY, 1e9)
      const k = Math.floor(t / EVERY)
      if (t < this.at || k * EVERY > this.at) this.state = this.kept[k]!.slice()
    }
    while (this.at < t) { this.one(this.state); n++ }
    return n
  }

  /// Writes something onto the tape at the tick we are at. What was kept after it no longer holds.
  edit(...list: Edit[]) {
    const e = list[0]!
    this.edits = this.edits.filter(x => x.tick < e.tick)
    this.edits.push(...list)
    this.kept.length = Math.min(this.kept.length, Math.floor(e.tick / EVERY) + 1)
    // an edit is applied as its tick is stepped, so the copy taken at that very tick is still true
  }

  clear() { this.edits = []; this.kept.length = 1; const t = this.at; this.state = fresh(); this.to(t) }
  hash() { return hash(this.state) }
}
