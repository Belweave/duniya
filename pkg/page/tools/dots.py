"""Pictures as `gfx.png` writes them (eight bits, four colours, no filter): read, held against one another, and put side by side."""
import struct, zlib
from pathlib import Path


def read(png):
    """The size and the rows, four bytes a dot."""
    w, h, *kind = struct.unpack(">IIBBBBB", png[16:29])
    if kind != [8, 6, 0, 0, 0]: raise ValueError("not a picture of gfx.png")
    at, data = 8, b""
    while at < len(png):
        n, name = struct.unpack(">I4s", png[at:at + 8])
        if name == b"IDAT": data += png[at + 8:at + 8 + n]
        at += 12 + n
    raw, step = zlib.decompress(data), w * 4 + 1
    if any(raw[y * step] for y in range(h)): raise ValueError("a row is filtered")
    return w, h, [raw[y * step + 1:(y + 1) * step] for y in range(h)]


def apart(a, b):
    """How many dots differ at all, how many by more than 2 of 255 in a colour, the furthest, and the mean of a colour over all dots."""
    (w, h, x), (w2, h2, y) = a, b
    if (w, h) != (w2, h2): raise ValueError(f"{w}x{h} against {w2}x{h2}")
    some = more = most = total = 0
    for r, s in zip(x, y):
        if r == s: continue
        off = [abs(i - j) for i, j in zip(r, s)]
        total += sum(off)
        for d in map(max, off[0::4], off[1::4], off[2::4]):
            if d: some += 1; more += d > 2; most = max(most, d)
    return {"dots": w * h, "differ": some, "by_more_than_2": more, "furthest": most, "mean": total / (w * h * 3)}


def write(at, w, rows):
    part = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    Path(at).write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, len(rows), 8, 6, 0, 0, 0)) + part(b"IDAT", zlib.compress(b"".join(b"\0" + bytes(r) for r in rows), 6)) + part(b"IEND", b""))


def beside(at, pictures, box=None):
    """Pictures of one size next to one another, whole or the part `box` (left, top, width, height) of each."""
    w, h, _ = pictures[0]; l, t, bw, bh = box or (0, 0, w, h)
    write(at, bw * len(pictures), [b"".join(p[2][y][l * 4:(l + bw) * 4] for p in pictures) for y in range(t, t + bh)])
