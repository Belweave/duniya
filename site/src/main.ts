import { exhibits } from "./page"
import { setup } from "./setup"
import { World } from "./world"
document.documentElement.classList.add("live")
setup()
const world = new World(document.querySelector<HTMLCanvasElement>("#world")!)
exhibits(world)
Object.assign(window, { world })
