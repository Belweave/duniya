Filed on 27 December 2026 as https://github.com/Joseluk/bgpu/issues/9, from "What happened?" down. Title:

    Metal: timestamps resolved in the same submission as their pass are sometimes the frame before's (end before begin)

### What happened?

On Metal, `resolve_query_set` often returns the previous frame's timestamps when it is submitted together with the pass that writes them.

**Done.** Each frame, the program below records one render pass (one triangle, a 64x64 texture, no window) with `timestamp_writes` into queries 0 and 1, then `resolve_query_set(set, 0..2, buffer, frame * 256)` in the same encoder, then `submit` and `poll()`. After 4000 frames it reads the buffer back.

**Expected.** In every frame `end >= begin`, and a `begin` later than the frame before's, because a frame is submitted only after the one before was waited for.

**Got.** Frames whose `end` is earlier than their `begin`, and frames whose `begin` is the frame before's to the nanosecond:

```
resolved in the submission of the pass: frames=4000 end_before_begin=629 begin_of_frame_before=363 unwritten=0 first: frame 4 begin=2034278724617333 end=2034278724373875, frame 3 begin=2034278718725416 end=2034278724373875
```

Frame 4's `end` is frame 3's.

It is a race. In 20 runs of 2000 frames, `end < begin` came in 20 to 1328 frames and a repeated `begin` in 8 to 185; in 20 runs of 4000 frames, made while another program kept the GPU busy, in 798 to 1738 and in 362 to 776. None of the 40 runs had none; one run of 1000 frames did. `unwritten` counts frames whose `begin` read 0, as the only frame's did in 3 of 20 runs of one frame. In a run with five passes a frame the last showed it most (155 of 200 frames) and the two before it sometimes (5 and 14).

The same happens with the resolve in a second command buffer of the same `submit`, and in a `submit` of its own straight after the pass's. It does not happen when the resolve is submitted after `poll()` has returned, which `--workaround` does: 0 frames in 40 runs of the same lengths.

### What does wgpu or naga do?

Not tried.

### Versions

bgpu `v0.1.3` (1602855, which is also `main` today). Blood 0.0.24 (store vintage #e480e909). macOS 27.2.1 on an Apple M4. The same program on an Apple M3 with macOS 27.0.1: `end < begin` in 272 of 4000 frames and a repeated `begin` in 82; none with the wait.

### How to see it

bgpu at `v0.1.3` in `vendor/bgpu` as the README says, the three files below, then `blood build --release probe.main -o out/probe && ./out/probe && ./out/probe --workaround`. A number as an argument is how many frames to draw.

<details>
<summary>workspace.blood, probe/package.blood, probe/src/main.blood</summary>

```
Workspace {
    members: ["probe", "vendor/bgpu/pkg/*"]
    toolchain: "0.0.24"
}
```

```
Package {
    name: "probe"
    src: "src"
    entry: "probe.main"
    deps: [
        Dep { name: "bgpu", allow_ffi: true, caps: [.Env] }
        Dep { name: "bgpu_types", caps: [.Env] }
    ]
    caps: [.Stdio, .Env]
    ffi: Ffi {}
}
```

```blood
/// Each frame one render pass writes its begin and end timestamps into queries 0 and 1, the two are
/// resolved into a buffer, and the frame is waited for. Then every frame's pair is read back.
/// With `--workaround` the resolve is submitted after the wait instead of with the pass.
/// A number among the arguments is how many frames to draw.
namespace probe

/// bgpu resolves queries only at offsets that are multiples of 256 bytes: 32 numbers a frame.
const SLOT: u64 = 256
const WGSL: str = "
@vertex fn vs(@builtin(vertex_index) i: u32) -> @builtin(position) vec4<f32> {
    return vec4<f32>(f32(i & 1u) * 4.0 - 1.0, f32(i & 2u) * 2.0 - 1.0, 0.0, 1.0);
}
@fragment fn fs() -> @location(0) vec4<f32> { return vec4<f32>(1.0); }
"

pub fn main() -> u8 needs { std.sys.Stdio, std.sys.Env } {
    let (frames, after_wait): (u64, bool) = (4000, false)
    for a in std.os.args() {
        if a == "--workaround" { after_wait = true } else { frames = try { std.num.parse_u64(a)? } catch { _ => frames } }
    }
    provide { std.Unsafe } { provide { bgpu.Gpu, std.Log.Null } {
        try { run(frames, after_wait)? } catch {
            bgpu.Error { message, .. } => {
                std.sys.Stdio.eprintln("stopped: $message")
                1
            }
        }
    } }
}

fn wait(d: bgpu.Device) needs { bgpu.Gpu, std.Log } fails { bgpu.Error } {
    let _ = try { d.poll()? } catch { _ => fail bgpu.Error { kind: .DeviceLost, message: "poll() failed" } }
}

fn run(frames: u64, after_wait: bool) -> u8 needs { bgpu.Gpu, std.Log, std.sys.Stdio } fails { bgpu.Error } {
    let instance = bgpu.Instance.new()
    defer instance.close()
    let adapter = instance.request_adapter()?
    defer adapter.close()
    std.sys.Stdio.eprintln("adapter: ${adapter.get_info().name} (${adapter.get_info().backend})")
    if !adapter.features().contains(bgpu_types.Features.TIMESTAMP_QUERY) { fail bgpu.Error { kind: .Unavailable, message: "the adapter has no TIMESTAMP_QUERY" } }
    let d = adapter.request_device(required_features: bgpu_types.Features.TIMESTAMP_QUERY)?
    defer d.close()
    d.keep_errors()

    let module = d.create_shader_module(source: .Wgsl(WGSL))
    let pipeline = d.create_render_pipeline(
        vertex: .{ module: module, entry_point: "vs" },
        fragment: .Some(.{ module: module, entry_point: "fs", targets: [.Some(.{ format: .Rgba8Unorm })] }),
    )
    let target = d.create_texture(size: .{ width: 64, height: 64, depth_or_array_layers: 1 }, format: .Rgba8Unorm, usage: bgpu_types.TextureUsages.RENDER_ATTACHMENT)
    let view = d.create_view(target)
    let set = d.create_query_set(ty: .Timestamp, count: 2)
    let marks = d.create_buffer(size: frames * SLOT, usage: bgpu_types.BufferUsages.QUERY_RESOLVE | bgpu_types.BufferUsages.COPY_SRC)

    for f in 0..frames {
        let e = d.create_command_encoder()
        let pass = e.begin_render_pass(
            color_attachments: [.Some(.{ view: view, ops: .{ load: .Clear(bgpu_types.Color { r: 0.0, g: 0.0, b: 0.0, a: 1.0 }) } })],
            timestamp_writes: .Some(bgpu.PassTimestampWrites { query_set: set, beginning_of_pass_write_index: .Some(0), end_of_pass_write_index: .Some(1) }),
        )
        pass.set_pipeline(pipeline)
        pass.draw(0..3)
        pass.end(mut e)
        if !after_wait { e.resolve_query_set(set, 0..2, marks, f * SLOT) }
        let _ = d.submit([e.finish()])
        wait(d)?
        if after_wait {
            let r = d.create_command_encoder()
            r.resolve_query_set(set, 0..2, marks, f * SLOT)
            let _ = d.submit([r.finish()])
        }
    }
    wait(d)?
    let errors = d.take_errors()
    if !errors.is_empty() { fail bgpu.Error { kind: .Validation, message: errors[0].message.clone() } }

    // Frame f was submitted after frame f - 1 was waited for, so: begin(f - 1) <= end(f - 1) < begin(f) <= end(f).
    let t = bgpu.to_u64s(d.download_buffer(marks, 0, .Some(frames * SLOT))?)
    let (end_before_begin, begin_of_frame_before, unwritten): (u64, u64, u64) = (0, 0, 0)
    let (early, again) = ("", "")
    for f in 0..frames {
        let (begin, end) = (t[f * (SLOT / 8)], t[f * (SLOT / 8) + 1])
        if begin == 0 { unwritten += 1 }
        if f == 0 || begin == 0 { continue }
        let (begin_before, end_before) = (t[(f - 1) * (SLOT / 8)], t[(f - 1) * (SLOT / 8) + 1])
        let pair = "frame $f begin=$begin end=$end, frame ${f - 1} begin=$begin_before end=$end_before"
        if end < begin {
            end_before_begin += 1
            if early == "" && begin_before != 0 { early = " first: $pair" }
        }
        if begin == begin_before {
            begin_of_frame_before += 1
            if again == "" { again = " first: $pair" }
        }
    }
    let first = if early != "" { early } else { again }
    let how = if after_wait { "after poll(), in a submission of its own" } else { "in the submission of the pass" }
    std.sys.Stdio.eprintln("resolved $how: frames=$frames end_before_begin=$end_before_begin begin_of_frame_before=$begin_of_frame_before unwritten=$unwritten$first")
    0
}
```

</details>
