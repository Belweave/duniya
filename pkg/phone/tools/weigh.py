#!/usr/bin/env python3
"""What one lit frame writes to memory and reads from it, pass by pass, and what its pictures hold: counted from the sizes in `pkg/gfx`, not measured.

  weigh.py [WIDTHxHEIGHT] [--dots N] [--without PART,PART]     shown at that size (2556x1179), N dots reckoned (1064960); parts: fog mirror hide bloom clear metalfx

A chip that draws in tiles keeps a pass in memory of its own and pays for what goes out at its end (written), for what comes back at its start and for each picture that is
looked at (read). So the bytes a frame moves are its cost there more than its sums are. Reads are counted once a dot of the pass for each picture it looks at, as if each were
looked at in one place: the true number is larger where a pass looks round itself, and smaller where the chip packs pictures or finds them in its cache."""
import math, sys

# `frames_bgpu.blood`: BASE, NORMAL, KIND, MOVED, DEPTH, LIGHT, LOOSE, OPEN, SHOWN.
base = normal = kind = moved = depth = hidden = shown = 4; light = 8; loose = 1
FOG, GRID, MAP, PARTS = 160 * 104 * 64, 24 * 11 * 24 * 16, 1024 * 1024 * 4, ("fog", "mirror", "hide", "bloom", "clear")


def sizes(w, h, most):
    """`Sizes.shown_at`: as many dots as there is time for, an even number each way."""
    k = min(1.0, max(1 / 3, math.sqrt(most / (w * h))))
    return w * h, math.prod(n if k == 1 else min(max(math.ceil(n * k * 0.5) * 2, 2), n) for n in (w, h))


def frame(w, h, most, on, metalfx):
    """(pass, bytes written, bytes read)"""
    O, I = sizes(w, h, most); H = I / 4
    bloom = [((w + 63) // 64 * 16 >> i) * ((h + 63) // 64 * 16 >> i) * light for i in range(5)]
    p = [("lamps into clusters (compute)", GRID, 0), ("one shadow map of a lamp that moved", MAP, 0), ("what is seen: 4 pictures and depth", I * (base + normal + kind + moved + depth), 0)]
    if "fog" in on: p += [("fog filled (compute)", FOG * 8, FOG * 8), ("fog summed (compute)", FOG * 8, FOG * 8)]
    if "mirror" in on: p += [("mirrors, half size", H * 2 * light, H * (depth + normal + kind + light)), ("mirrors settled", H * light, H * (depth + normal + 4 * light)), ("  and copied for the next frame", 2 * H * light, 2 * H * light)]
    if "hide" in on: p += [("corners, half size", H * hidden, H * (depth + normal)), ("corners softened", H * hidden, H * hidden)]
    p += [("the light", I * light, I * (base + normal + kind + depth) + H * (hidden + light) + I * 4)]
    if "clear" in on or "mirror" in on: p += [("  light copied", I * light, I * light)]
    if "clear" in on: p += [("  depth copied", I * depth, I * depth), ("glass, water, sparks", I * (light + loose + depth), I * (light + depth))]
    else: p += [("where the past is not trusted, emptied", I * loose, 0)]
    p += [("the upscale", O * light, I * (light + depth + moved + loose) + (0 if metalfx else O * light))]
    if "bloom" in on: p += [("glare down and up, 9 passes", sum(bloom) * 2 - bloom[-1], sum(bloom) * 2 + O * light / 4)]
    return p + [("the last look, and words", O * shown, O * light + bloom[0])]


def held(w, h, most, metalfx):
    """Bytes of the pictures that are as large as the screen or a part of it, and of what is there whatever its size."""
    O, I = sizes(w, h, most); H = I / 4
    return (I * (base + normal + kind + moved + 2 * depth + 2 * light + loose) + H * (5 * light + 2 * hidden) + O * (shown + light * (1 if metalfx else 2)) + O * light / 12, 6 * MAP + 3 * FOG * 8 + 36 * 512 * 512 * 4 * 4 / 3 + 600000 * 32 + 2400000 * 4)


def main(a):
    most, off = 1280 * 832, []
    if "--dots" in a: i = a.index("--dots"); most = int(a[i + 1]); del a[i:i + 2]
    if "--without" in a: i = a.index("--without"); off = a[i + 1].split(","); del a[i:i + 2]
    metalfx = "metalfx" not in off
    w, h = map(int, (a or ["2556x1179"])[0].split("x"))
    on, (O, I) = [p for p in PARTS if p not in off], sizes(w, h, most)
    print(f"{w}x{h} shown, {I:,} dots reckoned, {'MetalFX' if metalfx else 'our own upscale'}; parts: {' '.join(on) or 'none'}\n  {'MB':<44}{'written':>8}{'read':>8}")
    all_of_it = frame(w, h, most, on, metalfx)
    for name, out, back in all_of_it: print(f"  {name:<44}{out / 1e6:8.1f}{back / 1e6:8.1f}")
    out, back = sum(p[1] for p in all_of_it), sum(p[2] for p in all_of_it)
    size, fixed = held(w, h, most, metalfx)
    print(f"  {'a frame':<44}{out / 1e6:8.1f}{back / 1e6:8.1f}\n  60 a second: {(out + back) * 60 / 1e9:.1f} GB/s. Pictures as large as the screen hold {size / 1e6:.0f} MB, maps, fog, surfaces and room for meshes {fixed / 1e6:.0f} MB")


if __name__ == "__main__": main(sys.argv[1:])
