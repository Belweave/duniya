#!/usr/bin/env python3
"""Draws subtitles, prompts and the pause menu over a bright ground, a dark one and a room, and writes PNG files to look at.
No window opens. The words are drawn by the package's own test `pictures for eyes`, which this gives a list.

  tools/turn.py python3 pkg/text/tools/look.py OUT [--ground PICTURE.png]

--ground takes a picture of 2560 by 1664 with eight bits a colour and no row filters, as pkg/gfx/tools/look.sh writes with
--width 2560 --height 1664. Without it the pictures over a room are left out, and that is said. Exit 1 if a picture was not made.
"""
import os, shutil, struct, subprocess, sys, tempfile, zlib

FULL = (2560, 1664)
# ground, name, size, language, screen, painter
WANTED = [
    ("bright", "subtitle-bright-2560", FULL, "en", "story", "soft"),
    ("bright", "subtitle-bright-2560-chip", FULL, "en", "story", "chip"),
    ("dark", "subtitle-dark-2560-chip", FULL, "fr", "story", "chip"),
    ("room", "room-story-2560-chip", FULL, "en", "story", "chip"),
    ("room", "room-pause-2560-chip", FULL, "en", "pause", "chip"),
    ("bright", "pause-bright-1920-chip", (1920, 1080), "fr", "pause", "chip"),
    ("bright", "story-1280-chip", (1280, 720), "fr", "story", "chip"),
    ("dark", "pause-1280-chip", (1280, 720), "fr", "pause", "chip"),
    ("bright", "story-narrow-chip", (600, 1000), "fr", "story", "chip"),
    ("bright", "all-1280-soft", (1280, 720), "en", "all", "soft"),
    ("dark", "all-1280-chip", (1280, 720), "en", "all", "chip"),
    ("bright", "pause-narrow-chip", (600, 1000), "fr", "pause", "chip"),
]


def bands(size, top, foot):
    """A sky that goes from one colour to another, with a hard dark or light bar in every eighth of it."""
    w, h = size
    out = bytearray()
    for y in range(h):
        k = y / (h - 1)
        c = [round(a + (b - a) * k) for a, b in zip(top, foot)]
        if y * 16 // h % 4 == 3: c = [min(255, v + 14) for v in c]
        out += bytes(c) * w
    return bytes(out)


def png(size, rgb):
    w, h = size
    raw = b"".join(b"\0" + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))
    def part(kind, data): return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(raw, 6)) + part(b"IEND", b"")


def unpng(path):
    """The dots of a PNG file whose rows have no filter."""
    d = open(path, "rb").read()
    at, body = 8, b""
    while at < len(d):
        n, kind = struct.unpack(">I4s", d[at:at + 8])
        if kind == b"IHDR": w, h, bits, colour = struct.unpack(">IIBB", d[at + 8:at + 18])
        if kind == b"IDAT": body += d[at + 8:at + 8 + n]
        at += 12 + n
    if (w, h) != FULL or bits != 8 or colour != 6: sys.exit(f"{path} is not a picture of {FULL[0]} by {FULL[1]} with four bytes a dot")
    raw, row = zlib.decompress(body), w * 4 + 1
    if any(raw[y * row] for y in range(h)): sys.exit(f"{path} has filtered rows")
    rows = b"".join(raw[y * row + 1:(y + 1) * row] for y in range(h))
    out = bytearray(w * h * 3)
    for k in range(3): out[k::3] = rows[k::4]
    return bytes(out)


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-") or (len(a) > 1 and (len(a) != 3 or a[1] != "--ground")): sys.exit(__doc__)
    out, wanted = a[0], WANTED
    if len(a) == 1:
        wanted = [w for w in WANTED if w[0] != "room"]
        print("left out: the pictures over a room (no --ground)")
    os.makedirs(out, exist_ok=True)
    folder = tempfile.mkdtemp(prefix="text-look-", dir=os.environ.get("XDG_CACHE_HOME"))
    try:
        lines = []
        for ground, name, size, language, screen, painter in wanted:
            g = f"{ground}-{size[0]}"
            if not os.path.exists(f"{folder}/{g}"):
                dots = unpng(a[2]) if ground == "room" else bands(size, (196, 214, 234), (252, 252, 250)) if ground == "bright" else bands(size, (6, 8, 14), (24, 22, 26))
                open(f"{folder}/{g}", "wb").write(dots)
            lines.append(f"{g} {name} {size[0]} {size[1]} {language} {screen} {painter}")
            # The old picture goes first: a failed run must not be judged by it.
            if os.path.exists(f"{out}/{name}.png"): os.remove(f"{out}/{name}.png")
        open(f"{folder}/list.txt", "w").write("\n".join(lines) + "\n")
        r = subprocess.run(["blood", "test", "pkg/text", "-k", "pictures for eyes"], env=dict(os.environ, TEXT_LOOK=folder, BLOOD_NO_VERDICT_CACHE="1"), capture_output=True, text=True)
        if r.returncode or " passed=1 " not in r.stdout + r.stderr: print(r.stdout + r.stderr); return 1
        for _, name, size, *_ in wanted:
            open(f"{out}/{name}.png", "wb").write(png(size, open(f"{folder}/{name}", "rb").read()))
            print(f"{out}/{name}.png")
    finally:
        shutil.rmtree(folder)
    return 0


sys.exit(main())
