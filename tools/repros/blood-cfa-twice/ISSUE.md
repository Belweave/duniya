Filed as anomalyco/blood#8580 on 27 December 2026 (run on Linux and on the M3). Title:

# [compiler] A test that reads a `@c_symbol` address and asserts on a float is refused by the C compiler step: `multiple definition of local value named 'cfa_0'`

## Version

`blood 0.0.24 (store vintage #e480e909)`, Linux x86_64 and macOS arm64: the same on both.

## Minimal reproduction

`probe/package.blood`:

```blood
Package {
    name: "probe"
    caps: []
    ffi: Ffi { symbols: ["probe_host"] }
}
```

`probe/src/probe.blood`:

```blood
namespace probe

@c_fn("probe_host")
pub fn host(x: u64) -> u64 { x }

extern service Down {
    @c_symbol("probe_host") fn host() -> std.ffi.CFn<fn(u64) -> u64>
}

test "an address and a float in one test" {
    provide { Down } {
        let at = Down.host()
        let x: f64 = 7.5
        assert x == 7.5
    }
}
```

Then `blood check probe` and `BLOOD_NO_VERDICT_CACHE=1 blood test probe`.

## Actual

`blood check probe` says `ok: check`. `blood test probe` refuses the test with an error from the compiler's own output, and exits 2:

```
refused probe.an address and a float in one test: [lower] rejected emit: cc exit 1: <hash>.ll:66:3: error: multiple definition of local value named 'cfa_0'
  %cfa_0 = and i64 %cfx_0, 9223372036854775807
  ^
 (shard_0)
listed=0 picked=1 executed=0 passed=0 failed=0 skipped=0 refused=1
```

What changes it, each tried in a new folder:

| Form | Result |
|---|---|
| as above | refused |
| the assert before the `provide` block, the read after it | refused |
| `assert x < 8.0`, or `assert x > 0.0 && x < 8.0` | refused |
| `let ok = x == 7.5` and then `assert ok` | refused |
| `--release`, `--engine native`, `BLOOD_TEST_CC=libllvm` | refused |
| an integer instead of the float (`let x: u64 = 7`, `assert x == 7`) | passes |
| the comparison without an `assert` (`let ok = x == 7.5`) | passes |
| the read in a function of its own (`fn host_at() -> u64 needs { Down } { Down.host().raw() }`) | passes |
| the read and the float assert together in a plain function that the test calls | passes |
| two tests, one with the read and one with the float assert | pass |
| the same statements in `main`, built with `blood build` (`--dev`, `--release`, `--opt 0`, `--asan`, `--ubsan`) | builds |

So it takes a `test` block whose own body holds both a read of a `@c_symbol` address and an `assert` that looks at a float.

A guess at the cause: `blood build --emit ir` of a program that reads the address has the line `%cfa_0 = ptrtoint ptr @probe_host to i64`, and the refused line, `%cfa_0 = and i64 %cfx_0, 9223372036854775807`, looks like the sorting of a float into NaN, infinity or a number for the message of a failed assert. Two different pieces of generated code seem to share the prefix `cfa_`. In the larger test where this was met the name was `cfa_2`, and that test compiled with one float assert and was refused with two, so the two numbers do not always meet.

## Expected

The test compiles and passes, as it does when the read is moved into a function of its own. A program that `blood check` accepts is not refused by the compiler's own back end.

## Workaround

Read the address in a function of its own and call that from the test.
