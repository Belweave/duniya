Filed as Joseluk/bgpu#8 on 27 December 2026. Title:

    bgpu-window v0.1.3 is refused by Blood 0.0.24 (`view_escapes` in wayland.blood), so no program that opens a window builds

### What happened?

With Blood 0.0.24, one function of `bgpu-window` is refused: `describe_shell` in `wayland.blood`. It is reached from `Display.open`, so `blood build` refuses every program that opens a window through the package, on macOS as well as on Linux.

In a checkout at `v0.1.3` with a `toolchain: "0.0.24"` line added to `workspace.blood`:

```
$ blood check pkg/bgpu-window
[access] rejected view_escapes: borrowed view (borrowed at expr 64) (bgpu_window:bgpu_window.describe_shell) at pkg/bgpu-window/wayland.blood:138:22 (expr 137)
138 |         for list in [i.requests, i.events] {
 at pkg/bgpu-window/wayland.blood:132:17 (expr 64): `i` borrows `all` here
132 |         let i = all[k]
error: 1 definition(s) refused
```

`main` has the same line today. The same shape in a few lines:

```blood
namespace probe

struct Item { requests: Vec<str>, events: Vec<str> }

fn total() -> u64 {
    let all = [Item { requests: ["x"], events: ["yz"] }]
    let i = all[0]
    let pair = [i.requests, i.events]
    pair[0].len() + pair[1].len()
}

test "counts" { assert total() == 2 }
```

Blood 0.0.23 runs this test and it passes. Blood 0.0.24 gives `executed=0 … refused=1` with the refusal above. Both versions already refuse `[all[0], all[1]]`, an array of element views, so 0.0.24 looks like it closed a gap rather than opened a fault; I have not asked the Blood project.

A change that builds, `wayland.blood` line 138:

```diff
-        for list in [i.requests, i.events] {
+        for list in [i.requests.clone(), i.events.clone()] {
```

With that one line changed the package checks and builds on 0.0.24, and on macOS a window opened and showed frames for three seconds. I have not run the Wayland path itself.

### What does wgpu or naga do?

Not applicable: this is about the Blood source of the window package.

### Versions

bgpu `v0.1.3` (`bgpu-native-v0.1.3`). Blood 0.0.24 (store vintage #e480e909) refuses, Blood 0.0.23 (#d1b78d0b) accepts. macOS 27 on an Apple M3.
