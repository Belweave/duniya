Posted as a comment on anomalyco/blood#2623 on 27 December 2026. The fault was already reported there (open, on 0.0.19, 0.0.20 and 0.0.23). What follows the line is the comment: the same on 0.0.24, in two packages and without C sources.

---

Still present on 0.0.24, and it does not need three packages or C sources: two members and a libc symbol show it.

### Version

`blood 0.0.24 (store vintage #e480e909)`, Linux x86_64.

### Minimal reproduction

`workspace.blood`:

```blood
Workspace {
    members: ["low", "high"]
    toolchain: "0.0.24"
}
```

`low/package.blood` and `low/src/low.blood`:

```blood
Package {
    name: "low"
    caps: []
    ffi: Ffi { symbols: ["abs"] }
}
```

```blood
namespace low

pub extern service C { fn abs(n: i32) -> i32 = "abs"; }

pub fn size(n: i32) -> i32 needs { C } { C.abs(n) }

test "the C function answers" {
    provide { C } { assert size(-3) == 3 }
}
```

`high/package.blood` and `high/src/high.blood`:

```blood
Package {
    name: "high"
    caps: []
    deps: [Dep { name: "low" }]
}
```

```blood
namespace high

pub fn twice(n: i32) -> i32 needs { low.C } { low.size(n) * 2 }
```

### Actual

```
blood check high   ok: check
blood check low    error: 1 definition(s) refused
blood test low     listed=0 picked=1 executed=0 passed=0 failed=0 skipped=0 refused=1

[check] rejected service_wiring: cannot provide `low.C`: package does not declare capability `.Ffi` (low.the C function answers) at low/src/low.blood:8:5 (expr 0)
```

`low` does declare `ffi`, and it did not change. The package that is wrong, `high`, checks clean. The hint mentions `allow_ffi: true` "on every `Dep` that leads to this package", but no line names `high` or its `package.blood`.

With `Dep { name: "low", allow_ffi: true }` all three are clean and the test runs (`executed=1 passed=1`).

Two more forms:

- When `low` has no `provide` of its own (the test removed), `blood check` of the whole workspace is clean. The missing `allow_ffi` is then reported nowhere.
- When `high` has a test of its own that says `provide { low.C }`, that test is refused in `high`, with the same sentence, and `low`'s test is still refused as well.

### Expected

As in the report above: the refusal belongs to `high`, at its `Dep`, and `low`'s own tests keep running.

### Workaround

`allow_ffi: true` on every `Dep` that names the package.
