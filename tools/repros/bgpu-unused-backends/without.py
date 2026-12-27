#!/usr/bin/env python3
"""without.py BGPU_PKG WHAT...: in a scratch copy of bgpu, puts what this program never uses behind `if HERE`, a constant that is
false. It is a measurement, not a proposal for the code: it shows what a constant known when the program is built would leave out.

WHAT: Dx12 Vulkan Gles (back ends), readers (GLSL and SPIR-V as shader source), traces."""
import re, sys
from pathlib import Path

HELP = """namespace %s

const HERE: bool = false

fn absent<T: ?Discard>() -> T {
    while true {}
    absent()
}

fn gone<T: ?Discard>(move x: T) {
    while true {}
    gone(move x)
}
"""
ARM = re.compile(r"^(\s*)((?:\.\w+(?:\([^)]*\))?(?: \| )?)+) => (.*?),?$")
CLOSE = re.compile(r"^(.*)(bgpu_hal\.(\w+)\.\w+\.close\(move (\w)\))(.*)$")


def back_ends(hal, off):
    n = 0
    for f in sorted(hal.glob("*.blood")):
        lines = f.read_text().split("\n")
        for i, l in enumerate(lines):
            arm, close = ARM.match(l), CLOSE.match(l)
            # What calls nothing, such as a back end's name, is asked of every back end and stays.
            if arm and "(" in arm.group(3) and not arm.group(3).endswith("{"):
                names = re.findall(r"\.([A-Z]\w+)", arm.group(2))
                if names and off.issuperset(names):
                    # The only one that is asked of every back end: it says no, as Direct3D 12 does on a Mac now.
                    no = 'fail InstanceError { message: "left out" }' if "Instance.init(desc" in arm.group(3) else "absent()"
                    lines[i] = f"{arm.group(1)}{arm.group(2)} => if HERE {{ {arm.group(3)} }} else {{ {no} }},"; n += 1
            # An encoder holds an empty one of each back end and closes them all: those stay.
            elif close and "drain_with" in l and close.group(3).capitalize() in off:
                lines[i] = f"{close.group(1)}if HERE {{ {close.group(2)} }} else {{ gone(move {close.group(4)}) }}{close.group(5)}"; n += 1
        f.write_text("\n".join(lines))
    (hal / "here.blood").write_text(HELP % "bgpu_hal")
    return n


def swap(f, a, b):
    t = f.read_text()
    if a not in t: sys.exit(f"without.py: {f} has no {a!r}")
    f.write_text(t.replace(a, b)); return t.count(a)


pkg, what = Path(sys.argv[1]), set(sys.argv[2:])
n, off, core = 0, what & {"Dx12", "Vulkan", "Gles"}, pkg / "bgpu-core"
if off: n += back_ends(pkg / "bgpu-hal", off)
if what & {"readers", "traces"}: (core / "here.blood").write_text(HELP % "bgpu_core")
if "readers" in what:
    f = core / "resource/shader.blood"
    n += swap(f, "try { bnaga.glsl_in.parse(text, options)? }", "try { (if HERE { bnaga.glsl_in.parse(text, options)? } else { absent() }) }")
    n += swap(f, "try { bnaga.spv_in.parse(words, options)? }", "try { (if HERE { bnaga.spv_in.parse(words, options)? } else { absent() }) }")
if "traces" in what:
    for f in sorted(core.rglob("*.blood")):
        if "trace" in f.parent.name: continue
        text, k = re.subn(r"\b((?:l\.state\[0\]|s)\.trace\.is_on)", r"(HERE && \1)", f.read_text())
        f.write_text(text); n += k
    n += swap(core / "instance/adapter.blood", "if !(desc.trace is .Off)", "if HERE && !(desc.trace is .Off)")
print(f"put behind a constant: {n} places")
