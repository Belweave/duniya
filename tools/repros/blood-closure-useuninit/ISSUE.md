Not filed as an issue of its own: Blood's tracker has this family open (#3750, #569, #1684, with a patch, #723). The program, the output and eight rows of the table were posted on 27 December 2026 as one comment, https://github.com/anomalyco/blood/issues/3750#issuecomment-8117161023. Not tried on 0.0.25, which came out the same night. What follows is the full text as written. Title:

# [compiler] A loop that passes a function value with `mut`, then declares a local a closure takes, is refused: `BIR ownership rule UseUninit`

## Version

`blood 0.0.24 (store vintage #e480e909)`, macOS arm64 and Linux x86_64: the same on both.

## Minimal reproduction

`probe/package.blood`:

```blood
Package {
    name: "probe"
    caps: []
}
```

`probe/src/probe.blood`:

```blood
namespace probe

fn nothing() {}

fn set(mut f: fn() -> ()) { f = nothing }

fn ask(give: () -> u64) -> u64 { give() }

test "a closure takes a local of the loop" {
    let f: fn() -> () = nothing
    let i: u64 = 0
    while i < 4 {
        set(mut f)
        let now = i
        i = ask() { now + 1 }
    }
    assert i == 4
}
```

Then `blood check probe` and `BLOOD_NO_VERDICT_CACHE=1 blood test probe`.

## Actual

`blood check probe` refuses the test and exits 1:

```
[lower] unsupported ownership: BIR ownership rule UseUninit: reading from an uninitialized or already-moved slot (probe:probe.a closure takes a local of the loop) at probe/src/probe.blood:13:9 (expr 11)
  --> probe/src/probe.blood:13:9
   |
13 |         set(mut f)
error: 1 definition(s) refused
```

`blood test probe` says the same, ends in `listed=0 picked=1 executed=0 passed=0 failed=0 skipped=0 refused=1`, and exits 2.

Nothing in the loop is moved, and nothing is read before it is set: `f` is set before the loop and
only passed with `mut`, and `now` is set on the line before the closure that takes it.

What changes it, each tried in a new folder:

| Form | Result |
|---|---|
| as above | refused |
| the two lines the other way round: `let now = i`, then `set(mut f)` | passes |
| `set(mut f)` after the line with the closure | passes |
| the closure takes `i`, which is declared outside the loop, and there is no `now` | passes |
| `now` declared outside the loop and assigned in it (`now = i`) | passes |
| a `break` at the end of the loop's body, so that it runs once | passes |
| the function value passed without `mut` (`fn set(f: fn() -> ()) { f() }`), or called in place (`f()`) | passes |
| a `u64` in place of the function value (`let f: u64 = 0`, `fn set(mut f: u64) { f = 1 }`) | passes |
| `for _ in 0..4u64 { .. }`, or `loop { if i >= 4 { break } .. }` | refused |
| a closure with a parameter (`{ x => now + x }`) | refused |
| both calls can fail and are followed by `?` | refused |
| the same statements in a plain function that the test calls | refused |
| the same statements in `main`, built with `blood build`, with and without `--release` | refused |
| `blood test` with `--release`, or with `--engine native` | refused |
| the function value as a field of a struct, and the struct passed with `mut` (`struct Held { count: u64, call: fn() -> () }`, `fn set(mut h: Held) { h.count += 1 }`) | refused |
| that struct, and only its other field passed with `mut` (`set(mut h.count)`) | refused |
| that struct, changed in place and not through a call (`h.count += 1`) | passes |
| that struct without the function field | passes |
| a `Vec` moved out of such a struct before the loop (`let w = h.items`), and `w` passed with `mut` in the loop | refused |

So it takes a loop that goes round more than once, and in its body, in this order: a call that is
given with `mut` a function value, or a part of a struct that holds one, or a value moved out of
such a struct; then a `let`; then a closure that takes that local.

## Expected

The test compiles and passes, as it does with the two lines the other way round. The order of a
call and a `let` that have nothing to do with one another does not decide whether a loop is
accepted.

## Workaround

Declare the local before the call, or put the line with the closure in a function of its own and
pass the local to it.
