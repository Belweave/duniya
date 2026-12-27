# [compiler] In a deriver, `Field.doc` is empty for every struct except the derive's target

## Version

`blood 0.0.24 (store vintage #e480e909)`, Linux x86_64 (Ubuntu 26.04.1).

## Minimal reproduction

One deriver, `probe.see`, writes a function that returns the fields it saw as `name="doc"`.
It is applied to a struct `Look` with one documented field, to a struct `Outer` that has a
field of type `Look`, and to a function `step(a: Look)`. So the same field of the same struct
is read three ways: as the target's own, through a field's type, and through a parameter's type.

`workspace.blood`

```blood
Workspace {
    members: ["probe"]
    toolchain: "0.0.24"
}
```

`probe/package.blood`

```blood
Package {
    name: "probe"
    caps: []
}
```

`probe/src/probe.blood`

```blood
namespace probe

/// Writes a function that returns what this deriver saw: its target's own fields, then the
/// fields of the struct that the target's first field or first parameter is typed as.
pub fn see(s: std.meta.Schema) -> std.meta.DerivePlan {
    let b = std.meta.builder(s)
    match std.meta.def_info(s, s.target).shape {
        .Struct { fields, .. } => {
            let text = std.meta.str_lit(mut b, "${show(fields)}${through(s, fields[0].ty)}")
            std.meta.emit(b, [std.meta.ImplFn { name: "seen", overflow: .Default, body: text }])
        },
        .Fn { sig, .. } => {
            let text = std.meta.str_lit(mut b, through(s, sig.params[0].ty))
            let str_ty = std.meta.push_ty(mut b, std.meta.TyNode.Str)
            std.meta.define(b, [], str_ty, text)
        },
        _ => std.meta.DerivePlan.Refuse { field: "", reason: "a struct or a function" },
    }
}

/// The fields of the struct that `t` names, or nothing.
fn through(s: std.meta.Schema, t: std.meta.Ty) -> str {
    if std.meta.ty_node(s, t) is .Named { def, .. } {
        if std.meta.def_info(s, def).shape is .Struct { fields, .. } { return show(fields) }
    }
    ""
}

fn show(fields: Vec<std.meta.Field>) -> str {
    let out = ""
    for f in fields { out.push("${f.name}=\"${f.doc}\" ") }
    out
}

@deriver(probe.see)
pub trait Seen { fn seen() -> str }

@derive(probe.Seen)
pub struct Look {
    /// The camera.
    camera: str,
}

@derive(probe.Seen)
pub struct Outer {
    /// The look.
    look: Look,
}

@derive(probe.Seen)
pub fn step(a: Look) -> u32 { 0 }

test "the target's own field" { assert Seen.seen<Look>() == "camera=\"The camera.\" " }
test "the same field through a field's type" { assert Seen.seen<Outer>() == "look=\"The look.\" camera=\"The camera.\" " }
test "the same field through a parameter's type" { assert Seen_for_step() == "camera=\"The camera.\" " }
```

Command (`run.sh` does this):

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test probe
```

## Actual

```
"look="The look." camera="" " != "look="The look." camera="The camera." "
"camera="" " != "camera="The camera." "
listed=0 picked=3 executed=3 passed=1 failed=2 skipped=0 refused=0
```

The first test passes: on its own target the deriver sees `camera="The camera."`. Through
`Outer.look`'s type and through `step`'s parameter type the same field has `doc == ""`. Its
name and type are there. It makes no difference whether `Look` has a `@derive` of its own.
In a separate run, `std.meta.def_info(s, def).doc` of a struct that is not the target was empty too.

## Expected

The same `std.meta.Field`, with its doc comment, however the deriver reached the struct. If
doc comments are meant to be carried for the target only, then the docs of `std.meta.Field.doc`
and `std.meta.DefInfo.doc` should say so; today an absent comment and an unseen one look alike.

## Workaround

Put a second derive on the struct itself and have it emit the doc text; the deriver on the
function then calls what the struct's derive wrote, instead of reading the fields.
