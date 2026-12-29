#!/usr/bin/env python3
"""Every planted fault still finds the text that it changes. The tables of pkg/*/tools/plant.py are read, and not run: it takes a second, where to plant
them all takes hours. A fault whose text is gone, or is there twice, holds nothing any more, and nobody hears of it until somebody plants them all.

  tools/stale.py             names each such fault. Exit 1 if there is one.
  tools/stale.py --plants    shows that it does, on tables of its own

It reads tables of (what the fault is, file, text to find, text to put, ..). A tool that has another form is named as not read; it says so itself
when it is run."""
import ast, glob, os, sys, tempfile


def tables(path):
    """The rows of a tool's tables, as far as they are plain values; and what `fill` puts in later (pkg/api)."""
    names, rows, filled = {}, [], {}
    for s in ast.parse(open(path).read()).body:
        if isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) and getattr(s.value.func, "id", "") == "fill":
            try: filled[ast.literal_eval(s.value.args[0])] = ast.literal_eval(s.value.args[1])
            except ValueError: pass
        if not isinstance(s, ast.Assign): continue
        # Only names, texts and sums of them: no call, so nothing of the tool runs.
        if any(isinstance(n, (ast.Call, ast.Attribute, ast.Lambda, ast.Await, ast.ListComp, ast.GeneratorExp)) for n in ast.walk(s.value)): continue
        try: value = eval(compile(ast.Expression(s.value), path, "eval"), {"__builtins__": {}}, names)
        except Exception: continue
        for to in s.targets:
            if isinstance(to, ast.Name): names[to.id] = value
            elif isinstance(to, ast.Tuple) and isinstance(value, tuple):
                for a, b in zip(to.elts, value): names[a.id] = b
        if isinstance(value, list): rows += [r for r in value if isinstance(r, tuple) and len(r) >= 4 and all(isinstance(x, str) for x in r[:4])]
    return [(r[0], r[1], filled.get(r[0], r[2])) for r in rows]


def read(root):
    seen, bad, unread = 0, [], []
    for path in sorted(glob.glob(os.path.join(root, "pkg/*/tools/plant.py"))):
        package, here = path.split(os.sep)[-3], 0
        for what, name, find in tables(path):
            at = next((p for p in (os.path.join(root, "pkg", package, "src", name), os.path.join(root, name)) if os.path.isfile(p)), None)
            if at is None: continue
            here += 1
            n = open(at).read().count(find)
            if n != 1: bad.append(f"{package}: {what}: its text is there {n} times in {os.path.relpath(at, root)}")
        seen += here
        if not here: unread.append(package)
    return seen, bad, unread


def plants():
    wrong = 0
    for what, text, says in [("a fault that finds its text is well", "one two\n", 0), ("one whose text is gone is named", "one\n", 1), ("one whose text is there twice is named", "two two\n", 1)]:
        with tempfile.TemporaryDirectory() as root:
            for d in ("src", "tools"): os.makedirs(os.path.join(root, "pkg/a", d))
            open(os.path.join(root, "pkg/a/src/a.blood"), "w").write(text)
            open(os.path.join(root, "pkg/a/tools/plant.py"), "w").write('T = "a test"\nPLANTS = [("two is three", "a.blood", "two", "three", T)]\nraise SystemExit("this was run")\n')
            seen, bad, unread = read(root)
            ok = seen == 1 and len(bad) == says and not unread
        print(("ok: " if ok else "NO: ") + what); wrong += not ok
    return 1 if wrong else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--plants"]: sys.exit(plants())
    seen, bad, unread = read(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    for b in bad: print("STALE " + b)
    print(f"faults={seen} stale={len(bad)}; of another form, and not read: {' '.join(unread)}")
    sys.exit(1 if bad or not seen else 0)
