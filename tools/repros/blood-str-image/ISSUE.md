# [std] A `str` from a literal in a hot-loaded image dangles after the image is unloaded; `std.Storable` admits it and `.clone()` does not copy it

## Version

`blood 0.0.24 (store vintage #e480e909)`, Linux x86_64 (Ubuntu 26.04.1). Not checked on macOS or Windows.

## Minimal reproduction

A host built with `--export-rt` keeps a `Vec<str>` in a `std.hot` box. Image one pushes a
literal, a `.clone()` of a literal, and a text built at run time. The host unloads image one
with `dlclose`, loads image two, and reads the three texts again.

`workspace.blood`

```blood
Workspace {
    members: ["host", "image"]
    toolchain: "0.0.24"
}
```

`host/package.blood`

```blood
Package {
    name: "host"
    entry: "host.main"
    caps: [.Stdio, .Env]
    deps: [Dep { name: "image" }]
    ffi: Ffi { symbols: ["dlopen", "dlsym", "dlclose", "@indirect"] }
}
```

`host/src/host.blood`

```blood
/// Keeps an `image.State` in a box, has image one push three texts into it, unloads image
/// one, loads image two, and reads the texts again. Arguments: the paths of the two images.
namespace host

extern service Dl {
    fn dlopen(path: std.ffi.CStr, flags: i32) -> u64 = "dlopen"
    fn dlsym(handle: u64, name: std.ffi.CStr) -> u64 = "dlsym"
    fn dlclose(handle: u64) -> i32 = "dlclose"
    @indirect fn push(fp: u64, state: u64) -> u64
}

fn open(path: str) -> u64 needs { Dl } {
    provide { std.mem.Arena } {
        let c = try { std.ffi.CStr.from_str(path)? } catch { std.Malformed { .. } => return 0 }
        Dl.dlopen(c, 2)
    }
}

fn show(state: u64) needs { std.sys.Stdio } {
    let want = ["one: a literal", "one: a cloned literal", "one: built at run time 2"]
    std.hot.with_box<image.State, ()>(state) { s =>
        for i in 0..3 {
            let mark = if s.texts[i] == want[i] { "same" } else { "DIFFERENT" }
            std.sys.Stdio.eprintln("  expected [${want[i]}] read [${s.texts[i]}] $mark")
        }
    }
}

pub fn main() -> u8 needs { std.sys.Stdio, std.sys.Env } {
    let args = std.os.args()
    let state = std.hot.box_new(image.State { texts: [] })
    provide { std.Unsafe } { provide { Dl } {
        let one = open(args[0])
        if one == 0 { std.sys.Stdio.eprintln("host: cannot open ${args[0]}"); return 2 }
        let _ = Dl.push(Dl.dlsym(one, c"image_one"), state)
        std.sys.Stdio.eprintln("image one loaded:")
        show(state)
        let closed = Dl.dlclose(one)
        let two = open(args[1])
        std.sys.Stdio.eprintln("image one unloaded (dlclose returned $closed), image two loaded (${two != 0}):")
        show(state)
    } }
    0
}
```

`image/package.blood`

```blood
Package {
    name: "image"
    caps: []
    ffi: Ffi { symbols: ["image_one", "image_two"] }
}
```

`image/src/image.blood`

```blood
namespace image

/// What the host keeps in its box.
pub struct State { texts: Vec<str> }

/// Image one: pushes a literal, a clone of a literal, and a text built at run time.
@export("image_one")
pub fn one(state: u64) -> u64 {
    std.hot.with_box_mut<State, u64>(state) { mut s =>
        s.texts.push("one: a literal")
        s.texts.push("one: a cloned literal".clone())
        s.texts.push("one: built at run time ${s.texts.len()}")
        s.texts.len()
    }
}

/// Image two: the same function with other text. The host loads it and never calls it.
@export("image_two")
pub fn two(state: u64) -> u64 {
    std.hot.with_box_mut<State, u64>(state) { mut s =>
        s.texts.push("TWO: A LITERAL")
        s.texts.push("TWO: A CLONED LITERAL".clone())
        s.texts.push("TWO: BUILT AT RUN TIME ${s.texts.len()}")
        s.texts.len()
    }
}
```

Command (`run.sh` does this, with `.dylib` on macOS):

```sh
blood build host.main --export-rt -o out/host
blood build image.one --dev --emit dylib --state-type image.State -o out/one.so
blood build image.two --dev --emit dylib --state-type image.State -o out/two.so
out/host "$PWD/out/one.so" "$PWD/out/two.so"
```

## Actual

```
image one loaded:
  expected [one: a literal] read [one: a literal] same
  expected [one: a cloned literal] read [one: a cloned literal] same
  expected [one: built at run time 2] read [one: built at run time 2] same
image one unloaded (dlclose returned 0), image two loaded (true):
  expected [one: a literal] read [nan __asan_ini] DIFFERENT
  expected [one: a cloned literal] read [acktrace -0.0 mallopt] DIFFERENT
  expected [one: built at run time 2] read [one: built at run time 2] same
```

No trap and no diagnostic: the host reads bytes of image two through the old pointers.
Variants, each run once on the same machine:

- No second image (only `dlclose`): `blood crash: SIGSEGV (signal 11)` at the first read.
- A second image of another size: the same SIGSEGV.
- The second image is image one again: all three read `same`, by accident.
- Built without `--state-type`, the box holding a bare `Vec<str>`: the same wrong text as above.

## Expected

A value that `std.Storable` admits and a box holds stays valid for as long as the box does, or
the compiler says no. Any one of these would do:

- `.clone()` of a `str` whose bytes are static copies them, at least in an image built with
  `--emit dylib` (the guide says the opposite today: "`.clone()` copies heap (inline/static is free)").
- Moving a value into a box, or putting it back after `with_box_mut`, copies static text out of
  the image.
- `std.Storable` refuses what can hold image-static text, as it already refuses a `fn` ("its
  code pointer belongs to the image that built it, and a reload may unload that image").

Today only `box_new`'s doc mentions it ("Keep originating images loaded while the value can
reference their constants or code"), nothing checks it, and the usual remedy, `.clone()`, does
nothing. Both literals here are under 24 bytes and still point into the image.

## Workaround

Copy every text that the box keeps by building a new one, in the image, before it is stored:

```blood
fn own(s: str) -> str {
    let o = ""
    o.push(s)
    o
}
```

With `s.texts.push(own("one: a literal"))` all three lines read `same` after the unload. Or
never unload an image.
