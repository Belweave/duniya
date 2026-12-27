### Version

blood 0.0.24 (store vintage #e480e909), macOS arm64 and Linux x86-64: the same on both.

### Minimal reproduction

A deriver that writes out a function's `needs` row in the order `std.meta.FnSig.needs` holds it:

```blood
namespace probe

pub fn see(s: std.meta.Schema) -> std.meta.DerivePlan {
    let b = std.meta.builder(s)
    match std.meta.def_info(s, s.target).shape {
        .Fn { sig, .. } => {
            let out = ""
            for d in sig.needs { out.push("${std.meta.def_info(s, d).path} ") }
            let text = std.meta.str_lit(mut b, out)
            let str_ty = std.meta.push_ty(mut b, std.meta.TyNode.Str)
            std.meta.define(b, [], str_ty, text)
        },
        _ => std.meta.DerivePlan.Refuse { field: "", reason: "a function" },
    }
}

@deriver(probe.see)
pub trait Seen { fn seen() -> str }

pub service Watch { fn w() -> u32; }
pub service Helm { fn h() -> u32; }
pub service Sessions { fn s() -> u32; }
pub service Counter { fn c() -> u32; }
pub service Zebra { fn z() -> u32; }
pub service Apple { fn a() -> u32; }

@derive(probe.Seen)
pub fn six() -> u32 needs { Watch, Helm, Sessions, Counter, Zebra, Apple } { Watch.w() + Helm.h() + Sessions.s() + Counter.c() + Zebra.z() + Apple.a() }

test "the row comes as it was written" {
    assert Seen_for_six() == "probe.Watch probe.Helm probe.Sessions probe.Counter probe.Zebra probe.Apple "
}
```

Build it two ways with `BLOOD_NO_VERDICT_CACHE=1 blood test probe`:

1. In a new folder, first with only `Zebra` and `Apple` declared and `needs { Zebra, Apple }`, then with the file above.
2. In another new folder, with the file above only.

### Actual

The same source gives two different rows, depending on what the folder built before:

```
written:                      Watch Helm Sessions Counter Zebra Apple
two services, built first:    "probe.Apple probe.Zebra "
six, after that build:        "probe.Apple probe.Zebra probe.Counter probe.Helm probe.Sessions probe.Watch "
six, in a folder built fresh: "probe.Apple probe.Counter probe.Helm probe.Sessions probe.Watch probe.Zebra "
```

Neither is the order written. The row looks sorted by something that keeps its value across builds, so the services known from an earlier build come first.

How it was met: a command registry derived from function signatures printed each command's services in one order on one machine and another order on a second machine, from the same commit, because the two checkouts had different build histories.

### Expected

A deriver's input is a function of the source: the same row whatever was built before. The order as written would be the least surprising; any order that depends only on the source would do.

### Workaround

Sort the row by path inside the deriver.
