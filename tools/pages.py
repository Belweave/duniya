#!/usr/bin/env python3
"""Does every link and every path that a page names lead somewhere? Reads every Markdown file that Git holds or would add.

  tools/pages.py            says each one that leads nowhere, by page and line. Exit 0 none, 1 some, 2 wrong use
  tools/pages.py --plants   puts one of each kind of fault into a small repository of its own and says whether each is found

A link must lead to a file or a folder, and to a heading if it names one. A path in the text (`tools/check.sh`) is looked for from the
top of the repository, from the page's folder and from the package the page lies in. It counts as a path of ours when its first part is
a name at one of those places, so `out/of/thin.air` in a story about something else is left alone.
Left out: addresses on the net; what Git ignores and what lies in an out/, for a run makes it; vendor/, which may not be fetched; `./x`, which
is in the reader's folder and not in ours; a path with a blank to fill in (NAME, *, <..>, $..); and what tools/pages.txt names."""
import fnmatch, os, re, subprocess, sys, tempfile
from pathlib import Path


def git(at, *a, **k): return subprocess.run(["git", "-C", str(at), *a], capture_output=True, text=True, **k).stdout


def headings(text):
    """The names a heading can be reached by, as GitHub makes them: the second of two alike ends in -1."""
    out, seen = set(), {}
    for h in re.findall(r"(?m)^#{1,6} +(.*?)\s*$", re.sub(r"(?ms)^```.*?^```", "", text)):
        h = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h)
        name = re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-")
        n = seen.get(name, 0); seen[name] = n + 1; out.add(f"{name}-{n}" if n else name)
    return out


def check(root):
    root = Path(root); files = [f for f in git(root, "ls-files", "-co", "--exclude-standard", "-z").split("\0") if f and (root / f).exists()]
    folders = {str(p) for f in files for p in Path(f).parents}
    known = set(files) | folders
    # The maintainers' own folder has a list of its own, for a public file does not speak of it.
    lines = [l.split("#")[0].split("=>") for f in ("tools/pages.txt", "private/pages.txt") if f in known for l in (root / f).read_text().splitlines()]
    left = [l[0].strip() for l in lines if len(l) == 1 and l[0].strip()]
    allowed = [(l[0].strip(), l[1].strip()) for l in lines if len(l) == 2]
    pages = [f for f in files if f.endswith(".md") and not f.startswith("vendor/") and not any(fnmatch.fnmatch(f, p) for p in left)]
    tops = {f.split("/")[0] for f in files if "/" in f} | {"private"}
    found, maybe, heads = [], [], {}
    for page in pages:
        text, here = (root / page).read_text(), os.path.dirname(page)
        package = next((str(p) for p in Path(page).parents if f"{p}/package.blood" in known), here)
        fenced = [m.span() for m in re.finditer(r"(?ms)^ *```.*?^ *```", text)] + [m.span() for m in re.finditer(r"`[^`\n]+`", text)]
        links = []
        for m in re.finditer(r"\]\(<?([^)\s>]+)>?[^)]*\)|^\[[^\]]+\]:\s*(\S+)|(?:href|src)=\"([^\"]+)\"", text, re.M):
            if any(a <= m.start() < b for a, b in fenced): continue
            links.append(m.span()); to = next(g for g in m.groups() if g); line = text.count("\n", 0, m.start()) + 1
            if re.match(r"[a-zA-Z][\w+.-]*:|//", to) or to.startswith("/"): continue
            file, _, head = to.partition("#")
            at = os.path.normpath(os.path.join(here, file)) if file else page
            if at.startswith("vendor/"): continue
            if at not in known: maybe.append((page, line, to, "leads nowhere", at)); continue
            if head and at.endswith(".md"):
                if at not in heads: heads[at] = headings((root / at).read_text())
                if head not in heads[at]: found.append((page, line, to, "no such heading"))
        for m in re.finditer(r"(?<![\w/.~$:<*{}@#=\\-])(?:\.\./)*[\w-][\w.-]*(?:/[\w.-]+)+/?(?![\w/-])(?![\w/.(\[:-]*[*<{$])", text):
            if any(a <= m.start() < b for a, b in links): continue
            path = m.group(0).rstrip("./"); parts = [p for p in path.split("/") if p != ".."]
            if len(parts) < 2 or re.search(r"(^|/)[A-Z]{3,}(/|$|\.(?!md))|(^|/)NAME", path) or parts[0] == "vendor" or "out" in parts: continue
            if any(fnmatch.fnmatch(page, g) and fnmatch.fnmatch(path, p) for g, p in allowed): continue
            # `docs/a.md` from the top, from the page's folder, from its package. A first part that is at none of them is no path of ours.
            places = [os.path.normpath(os.path.join(b, path)) for b in ("", here, package)]
            if any(p in known for p in places): continue
            ours = [p for b, p in zip(("", here, package), places) if not p.startswith("..") and (parts[0] in tops if b == "" else os.path.normpath(os.path.join(b, parts[0])) in folders)]
            if not ours: continue
            if parts[0] == "private" and not (root / "private").exists(): continue      # a folder of the maintainers' own, not in a published copy
            maybe.append((page, text.count("\n", 0, m.start()) + 1, path, "is not there", ours[0]))
    # What Git ignores is made by a run: it need not be there.
    asked = sorted({p for m in maybe for p in (m[4], m[4] + "/")})
    ignored = set(git(root, "check-ignore", "--no-index", "--stdin", input="\n".join(asked)).splitlines()) if asked else set()
    found += [m[:4] for m in maybe if m[4] not in ignored and m[4] + "/" not in ignored]
    return sorted(found), len(pages)


def plants():
    good = "# One\n\n## A `b`, c\n\nSee [two](docs/two.md), [there](#a-b-c), `tools/run.sh` and `tools/NAME.sh`, `out/made.txt`, and/or `x/y.z`, `./tools`, docs/theirs.md.\n"
    cases = {"nothing planted": (good, 0), "a link to no file": (good + "[x](docs/three.md)\n", 1), "a link to no heading": (good + "[x](docs/two.md#three)\n", 1),
             "a link to no heading of its own page": (good + "[x](#d)\n", 1), "a path to no file": (good + "Run `tools/walk.sh`.\n", 1),
             "a path in a block of commands": (good + "```sh\ntools/walk.sh --fast\n```\n", 1), "a path in plain words": (good + "It is in docs/three.md, at the end.\n", 1)}
    bad = 0
    for name, (text, wanted) in cases.items():
        with tempfile.TemporaryDirectory(prefix="pages-") as d:
            d = Path(d); git(d, "init", "-q"); (d / "docs").mkdir(); (d / "tools").mkdir()
            (d / "README.md").write_text(text); (d / "docs/two.md").write_text("# Two\n\n[one](../README.md#one)\n"); (d / "tools/run.sh").write_text("\n"); (d / ".gitignore").write_text("out/\n")
            (d / "docs/old.md").write_text("[x](gone.md)\n"); (d / "tools/pages.txt").write_text("docs/old.md   # of a day that is past\nREADME.md => docs/theirs.md\n")
            got = len(check(d)[0]); ok = got == wanted; bad += not ok
            print(f"{'ok' if ok else 'NOT OK'}: {name}: {got} found")
    print(f"pages --plants: {'GREEN' if not bad else 'RED'}: planted={len(cases) - 1} survived={bad}")
    return 1 if bad else 0


if sys.argv[1:] == ["--plants"]: sys.exit(plants())
if sys.argv[1:]: print(__doc__); sys.exit(2)
found, n = check(Path(__file__).resolve().parents[1])
for page, line, to, why in found: print(f"{page}:{line}: `{to}` {why}")
print(f"pages: {'RED' if found else 'ok'}: {len(found)} lead nowhere in {n} pages")
sys.exit(1 if found else 0)
