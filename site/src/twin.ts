/// The same tape on another thread, from tick 0, told every hundredth hash as it goes.
import { fresh, hash, tick } from "./sim"
onmessage = (e: MessageEvent<{ flip: number }>) => {
  const s = fresh(), t0 = performance.now()
  for (let i = 1; i <= 10000; i++) {
    if (i === e.data.flip) new Uint32Array(s.buffer)[17]! ^= 1 << 18 // one bit of where the first crate stands. The very lowest bit would not do: the world can swallow it
    tick(s)
    if (i % 100 === 0) postMessage({ i: i / 100 - 1, hash: hash(s), ms: performance.now() - t0 })
  }
}
