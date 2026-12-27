A feature request, not filed. "What do you want to do?" and "How could it work?" are the two fields of bgpu's form. Title:

    Let a program leave out the back ends, shader languages and traces it never uses

### What do you want to do?

Ship a small program for macOS. Ours draws with Metal and writes its shaders in WGSL, but it also carries the back ends for Vulkan, Direct3D 12 and OpenGL, the writers of their shader languages, the readers of GLSL and SPIR-V, and the writer of traces. Together they are 43 per cent of the smallest program that opens a device.

The program below opens a device and makes one compute pipeline. Built with `blood build --release` for Apple silicon, from bgpu as it is and from copies in which what is named was put behind a constant that is false:

| | bytes | of it code |
|---|---|---|
| bgpu as it is | 5,070,777 | 3,946,736 |
| without Direct3D 12 | 4,623,928 | 3,587,504 |
| without Direct3D 12, Vulkan and OpenGL | 3,630,587 | 2,759,536 |
| and without GLSL and SPIR-V as shader source | 3,547,995 | 2,750,064 |
| and without traces | 2,852,997 | 2,162,352 |

All five make the pipeline, on Metal, with no error. The last two rows belong together: the writer of traces reads GLSL and SPIR-V as well, so the readers only go when both do.

What holds them, as far as I can see:

- Each operation of `bgpu_hal` is a `match` on the back end with an arm for each. The back end is a value of the running program, so every arm is reachable, and through the arms `bnaga.hlsl`, `bnaga.spv` and `bnaga.glsl_out`. Only WebAssembly is told apart before the match, by `std.os.target() is .Wasm`.
- `bgpu_core.read_shader` matches on `ShaderSource`, so `bnaga.glsl_in` and `bnaga.spv_in` are reachable from a program that only ever passes `.Wgsl`.
- `DeviceDescriptor.trace` is a value too, so everything under `bgpu-core/trace` stays, and `bnaga.wgsl_out` with it.

In our game's program, which is larger, `--lto=full` changed the size by a tenth of a per cent.

### How could it work?

What wgpu does with Cargo features: something known when the program is built. Two steps, the first of which needs no new API:

1. Direct3D 12 behind `std.os.target() is .Windows`, as the browser is now behind `.Wasm`. It cannot be opened anywhere else, and `Instance.init` already refuses it there. That is 447 KB of the program above. Vulkan and OpenGL are different, since a Mac may have `libvulkan.dylib` or `libEGL.dylib`.
2. A choice by the program for the rest. Blood has no build features that I know of, so perhaps constants in one small package that a workspace can replace with its own (`bgpu_config`, say: `VULKAN`, `GLES`, `DX12`, `NOOP`, `GLSL_SOURCE`, `SPIRV_SOURCE`, `TRACE`, all true as delivered), each tested before the `match` or in its arm. A constant that is false is enough: the compiler then drops the arm and all that only it reached, which is how the table was measured.

A back end left out would be refused by `Instance.init` with a message, as one that the system lacks is now.

### Versions

bgpu `v0.1.3` (1602855). Blood 0.0.25 (store vintage #e480e909). macOS 27.0.1 on an Apple M3.

### How to see it

`run.sh` builds and runs all five, with the workspace and the package file beside it. `without.py` is what puts the parts behind a constant in a copy. It is for measuring only.

<details>
<summary>probe/src/main.blood</summary>

```blood
/// Opens the best adapter and a device on it, makes one compute pipeline from WGSL, and says which back end it was.
/// What counts is not what it does but how large it is: it holds every back end of bgpu.
namespace probe

const WGSL: str = "
@group(0) @binding(0) var<storage, read_write> out: array<u32>;
@compute @workgroup_size(1) fn main() { out[0] = 7u; }
"

pub fn main() -> u8 needs { std.sys.Stdio, std.sys.Env } {
    provide { std.Unsafe } { provide { bgpu.Gpu, std.Log.Null } {
        try { run()? } catch {
            bgpu.Error { message, .. } => {
                std.sys.Stdio.eprintln("stopped: $message")
                1
            }
        }
    } }
}

fn run() -> u8 needs { bgpu.Gpu, std.Log, std.sys.Stdio } fails { bgpu.Error } {
    let instance = bgpu.Instance.new()
    defer instance.close()
    let adapter = instance.request_adapter()?
    defer adapter.close()
    let d = adapter.request_device()?
    defer d.close()
    d.keep_errors()
    let module = d.create_shader_module(source: .Wgsl(WGSL))
    let _ = d.create_compute_pipeline(module: module, entry_point: "main")
    std.sys.Stdio.eprintln("a pipeline on ${adapter.get_info().name} (${adapter.get_info().backend}), errors=${d.take_errors().len()}")
    0
}
```

</details>
