#!/usr/bin/env python3
"""zip_range.py: read a few members of a remote zip archive by HTTP byte range.

    zip_range.py URL --list                 prints `size<TAB>name` for every member
    zip_range.py URL OUTDIR MEMBER...       writes each member to OUTDIR under its base name

Only the standard library. The archive is never downloaded whole: the directory at its end is
read first, then the bytes of each member wanted. Each member's CRC-32 is checked by `zipfile`.
"""
import io
import os
import sys
import time
import urllib.request
import zipfile

AGENT = "zip-range/1 (python urllib)"
BLOCK = 1 << 20


class Remote(io.RawIOBase):
    """A read-only, seekable view of a remote file, read a megabyte at a time and cached."""

    def __init__(self, url):
        self.url = url
        self.pos = 0
        self.blocks = {}
        with self._open(0, 0) as r:
            total = r.headers.get("Content-Range", "")
            if r.status != 206 or "/" not in total:
                raise SystemExit("zip_range: the server does not serve byte ranges")
            self.size = int(total.rsplit("/", 1)[1])

    def _open(self, first, last):
        req = urllib.request.Request(self.url, headers={"Range": "bytes=%d-%d" % (first, last), "User-Agent": AGENT})
        for attempt in range(6):
            try:
                return urllib.request.urlopen(req, timeout=120)
            except Exception as e:  # a rate limit or a dropped connection: wait and try again
                wait = 5 * (attempt + 1)
                sys.stderr.write("zip_range: %s; again in %d s\n" % (e, wait))
                time.sleep(wait)
        raise SystemExit("zip_range: gave up on " + self.url)

    def _block(self, n):
        if n not in self.blocks:
            first = n * BLOCK
            last = min(self.size, first + BLOCK) - 1
            with self._open(first, last) as r:
                self.blocks[n] = r.read()
            if len(self.blocks) > 64:
                self.blocks.pop(next(iter(self.blocks)))
        return self.blocks[n]

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos

    def readinto(self, b):
        if self.pos >= self.size:
            return 0
        block = self._block(self.pos // BLOCK)
        at = self.pos % BLOCK
        n = min(len(b), len(block) - at)
        b[:n] = block[at:at + n]
        self.pos += n
        return n


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    url = sys.argv[1]
    z = zipfile.ZipFile(io.BufferedReader(Remote(url), buffer_size=BLOCK))
    if sys.argv[2] == "--list":
        for i in z.infolist():
            print("%d\t%s" % (i.file_size, i.filename))
        return
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for member in sys.argv[3:]:
        target = os.path.join(out, os.path.basename(member))
        with z.open(member) as src, open(target + ".part", "wb") as dst:
            while True:
                chunk = src.read(BLOCK)
                if not chunk:
                    break
                dst.write(chunk)
        os.replace(target + ".part", target)
        sys.stderr.write("zip_range: %s (%d bytes)\n" % (target, os.path.getsize(target)))


if __name__ == "__main__":
    main()
