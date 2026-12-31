"""A SHEET OF COURSES for the eye (`routes.py sheet OUT.png`): four of each of six wishes, those that are most unlike each other, each in the inks of its world, with a name and the one word that measures say it is."""
import math, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
# A wish, the seeds that are tried, and the four worlds of its column.
COLUMNS = [("kind", 15000, "desert snow harbour night"), ("kart", 900, "harbour desert night snow"), ("pass", 15000, "snow harbour desert snow"),
           ("leaps", 900, "desert night snow harbour"), ("dark", 900, "snow harbour desert night"), ("streets", 24000, "night night harbour night")]
FIRST = {"desert": "Ochre Vulture Agave Mesa Copper Dust", "snow": "Frost Raven Cabin Lantern Fir Ermine", "harbour": "Rust Gull Cargo Anchor Tide Crane", "night": "Neon Moth Amber Tram Midnight Velvet"}
# What a measure is called when a course has most of it: the word, and what its name ends with.
TRAITS = {"up": ("steep", "Climb"), "level": ("flat", "Flats"), "long": ("long", "Trail"), "short": ("short", "Sprint"), "leaps": ("airborne", "Leap"), "dark": ("buried", "Burrow"), "cuts": ("sly", "Dodge"),
          "bridges": ("knotted", "Knot"), "turns": ("winding", "Coil"), "runs": ("fast", "Mile"), "sharp": ("pointed", "Corner")}


def inks():
    """What each world of examples/ways says its inks are, as a picture wants them."""
    text = (ROOT / "examples/ways/game/src/worlds.blood").read_text()
    paint = lambda t: "#%02x%02x%02x" % tuple(round(255 * (1.055 * c ** (1 / 2.4) - 0.055 if c > 0.0031308 else 12.92 * c)) for c in map(float, re.findall(r"[\d.]+", t)))
    named = {m[1]: paint(m[2]) for m in re.finditer(r"const (\w+): kit\.Stuff = ink\(([^)]*)\)", text)}
    out = {}
    for m in re.finditer(r"pub const (\w+): World = World \{(.*?)things:", text, re.S):
        got = {f[1]: named.get(f[2]) or paint(f[3]) for f in re.finditer(r"(\w+): (\w+)(?:\(([^)]*)\))?", m[2])}
        got["call"] = got["kerb"] if got["kerb"] != got["arrow"] else got["calls"]
        out[m[1].lower()] = got
    return out


def measures(w):
    p, n = w["p"], len(w["p"])
    at = lambda i: p[i % n]
    way = [math.atan2(at(i + 1)[0] - at(i)[0], at(i + 1)[1] - at(i)[1]) for i in range(n)]
    bend = [abs((way[(i + 2) % n] - way[i - 2] + math.pi) % (2 * math.pi) - math.pi) for i in range(n)]
    runs = best = 0
    for i in range(2 * n): runs = runs + 1 if bend[i % n] < 0.05 else 0; best = max(best, min(runs, n))
    up = max(q[2] for q in p) - min(q[2] for q in p)
    return {"up": up, "level": -up, "long": w["long"], "short": -w["long"], "leaps": len(w["leaps"]), "dark": sum(q[3] == 2 for q in p) / n, "cuts": len(w["cuts"]),
            "bridges": sum(at(i)[3] == 1 != at(i - 1)[3] for i in range(n)), "turns": sum(bend) / w["long"], "runs": best * w["long"] / n, "sharp": max(bend)}


def ways(R, seeds, wish):
    out = []
    for l in R.run("plans", str(len(seeds)), wish, ",".join(map(str, seeds))).splitlines():
        w = l.split()
        if l.startswith("#") or not w: continue
        P = lambda ps: [tuple(map(float, p.split(","))) for p in ps]
        if w[0] == "byway": out[-1]["cuts"].append(P(w[1:]))
        elif w[0] == "leap": out[-1]["leaps"].append(int(w[1]))
        else: out.append(dict(seed=w[1], long=float(w[2]), p=P(w[4:]), cuts=[], leaps=[]))
    return out
def looks(w):
    """Its shape as ink on a small grid."""
    xs, zs = [p[0] for p in w["p"]], [p[1] for p in w["p"]]
    k = 11 / max(max(xs) - min(xs), max(zs) - min(zs)); g = {}
    for p in w["p"]:
        x, z = int(6 + (p[0] - (max(xs) + min(xs)) / 2) * k), int(6 + (p[1] - (max(zs) + min(zs)) / 2) * k)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1): g[x + a, z + b] = 1
    return set(g)
def far(a, b): return 1 - len(a & b) / len(a | b)


def draw(w, x0, y0, cw, ch, I, title, word):
    """One course from above and from the south, its ground cut away: in the inks of its world."""
    tilt, lift = 0.80, 1.5
    pts = w["p"]; low = min(p[2] for p in pts)
    T = [(-p[0], -p[1] * tilt, (p[2] - low) * lift) for p in pts]
    xs = [t[0] for t in T]; ys = [t[1] - t[2] for t in T] + [t[1] for t in T]
    k = min((cw - 56) / (max(xs) - min(xs)), (ch - 118) / (max(ys) - min(ys)), 1.15)
    cx, cy = x0 + cw / 2 - k * (max(xs) + min(xs)) / 2, y0 + (ch - 62) / 2 + 4 - k * (max(ys) + min(ys)) / 2
    half = 6.4; n = len(pts)
    def edge(P, i, closed=True):
        a, b = (P[i - 1], P[(i + 1) % len(P)]) if closed else (P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)])
        dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz) or 1; p = P[i]
        return [(p[0] + dz / l * h, p[1] - dx / l * h, p[2]) for h in (half, -half)]
    S = lambda p, h=None: f"{cx - p[0]*k:.1f},{cy - p[1]*tilt*k - ((p[2] - low) if h is None else h)*lift*k:.1f}"
    s = []
    # What stands on the ground, from the far side to the near one: its shadow, its side, its top.
    shade = "".join(f"M{S(a,0)} L{S(b,0)} " for a, b in zip(pts, pts[1:] + pts[:1]))
    s.append(f'<path d="{shade}" stroke="{I["verge"]}" stroke-width="{(half*2+5)*k:.1f}" stroke-linecap="round" fill="none"/>')
    parts = [("main", pts, i, (i + 1) % n) for i in range(n)]
    for c in w["cuts"]: parts += [("cut", c, i, i + 1) for i in range(len(c) - 1)]
    order = sorted(parts, key=lambda q: (-(q[1][q[2]][1]), q[1][q[2]][2]))
    # Lower things first where they lie one over the other: a bridge is drawn after what it goes over.
    for up in (0, 1):
        for kind, P, i, j in order:
            on = P[i][3] if kind == "main" else 0
            if (on == 1) != (up == 1): continue
            (la, ra), (lb, rb) = edge(P, i, kind == "main"), edge(P, j, kind == "main")
            if on != 1:
                for a, b in ((la, lb), (ra, rb)):
                    s.append(f'<path d="M{S(a)} L{S(b)} L{S(b,0)} L{S(a,0)} Z" fill="{I["deck"]}" stroke="{I["deck"]}" stroke-width="0.6"/>')
            else:
                if i % 6 == 0: s.append(f'<path d="M{S(P[i],0)} L{S(P[i])}" stroke="{I["deck"]}" stroke-width="{2.4*k:.1f}"/>')
                for a, b in ((la, lb), (ra, rb)): s.append(f'<path d="M{S(a)} L{S(b)} L{S((b[0],b[1],b[2]-2.2))} L{S((a[0],a[1],a[2]-2.2))} Z" fill="{I["rail"]}" stroke="{I["rail"]}" stroke-width="0.6"/>')
            top = {"main": I["road"] if on != 2 else I["face"], "cut": I["side"]}[kind]
            s.append(f'<path d="M{S(la)} L{S(lb)} L{S(rb)} L{S(ra)} Z" fill="{top}" stroke="{top}" stroke-width="0.8"/>')
            if kind == "main" and on == 1: s += [f'<path d="M{S(a)} L{S(b)}" stroke="{I["rail"]}" stroke-width="{2.2*k:.1f}"/>' for a, b in ((la, lb), (ra, rb))]
    # Where the road is as dark as the land its lamps show it, on both sides as in the world itself.
    light = lambda c: sum(int(c[i:i + 2], 16) for i in (1, 3, 5))
    if abs(light(I["road"]) - light(I["land"])) < 60:
        for i in range(0, n, 7):
            if pts[i][3] == 2: continue
            for p in edge(pts, i): q = S(p).split(","); s.append(f'<circle cx="{q[0]}" cy="{q[1]}" r="{2.1*k:.1f}" fill="{I["arrow"]}"/>')
    for x in w["leaps"]:
        l, r = edge(pts, x); s.append(f'<path d="M{S(l)} L{S(r)}" stroke="{I["kerb"]}" stroke-width="{6*k:.1f}"/>')
    l, r = edge(pts, 0); s.append(f'<path d="M{S(l)} L{S(r)}" stroke="{I["paint"]}" stroke-width="{5*k:.1f}"/>')
    up = max(p[2] for p in pts) - low
    # Its heights unrolled, from the start round to the start, over a band with its name.
    by = y0 + ch - 58
    prof = " ".join(f"{x0 + cw*i/n:.1f},{by - (p[2]-low)*0.55:.1f}" for i, p in enumerate(pts + pts[:1]))
    s.append(f'<path d="M{x0},{y0+ch} L{prof} L{x0+cw},{y0+ch} Z" fill="{I["board"]}"/>')
    t = lambda x, y, size, words, ink, more="": f'<text x="{x}" y="{y}" font-size="{size}" font-family="Avenir Next, Helvetica" fill="{ink}" {more}>{words}</text>'
    s.append(t(x0 + 20, y0 + ch - 27, 23, title, I["arrow"], 'font-weight="bold"') + t(x0 + 20, y0 + ch - 10, 12.5, f'{w["long"]:.0f} m, {up:.0f} m up and down, seed {w["seed"]}', I["arrow"], 'opacity="0.75"'))
    s.append(t(x0 + cw - 20, y0 + ch - 27, 19, word, I["call"], 'text-anchor="end" font-style="italic"'))
    return f'<g><clipPath id="c{x0}-{y0}"><rect x="{x0}" y="{y0}" width="{cw}" height="{ch}"/></clipPath><g clip-path="url(#c{x0}-{y0})"><rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" fill="{I["land"]}"/>' + "\n".join(s) + "</g></g>"


def named(all_):
    """For each the word whose measure stands out most among all of them; none is said more than three times, and no name twice."""
    M = [measures(w) for w, _ in all_]
    mean = {k: sum(m[k] for m in M) / len(M) for k in TRAITS}
    dev = {k: (sum((m[k] - mean[k]) ** 2 for m in M) / len(M)) ** 0.5 or 1 for k in TRAITS}
    # A thing that is not there at all makes no name.
    said = sorted((((m[k] - mean[k]) / dev[k], i, k) for i, m in enumerate(M) for k in TRAITS if m[k]), reverse=True)
    word, used = {}, {}
    for _, i, k in said:
        if i not in word and used.get(k, 0) < 3: word[i] = k; used[k] = used.get(k, 0) + 1
    out, first = [], {}
    for i, (w, world) in enumerate(all_):
        k = first[world] = first.get(world, -1) + 1; names = FIRST[world].split()
        out.append((names[k % len(names)] + " " + TRAITS[word[i]][1], TRAITS[word[i]][0]))
    return out


def sheet(R, out):
    cw, ch, rows, grid = 400, 410, 4, []
    for wish, many, worlds in COLUMNS:
        all_ = ways(R, [int(a[0]) for a in R.found(1, many, wish)], wish)
        G = [looks(w) for w in all_]
        # The four that are most unlike each other and all that is on the sheet.
        for world in worlds.split():
            taken = [q[2] for q in grid]
            best = max((i for i in range(len(all_)) if not any(q[1] is all_[i] for q in grid)), key=lambda i: min([far(G[i], t) for t in taken] or [1]))
            grid.append((wish, all_[best], G[best], world))
    print("the two most alike share %.0f %% of their ground" % (100 - 100 * min(far(a[2], b[2]) for i, a in enumerate(grid) for b in grid[:i])))
    I, N = inks(), named([(q[1], q[3]) for q in grid])
    # Each is driven over by the proof that stands apart, in the world it is shown in.
    lab = str(R.proof_lab(R.HERE / "kept/kind.blood"))
    def proves(q): return R.subprocess.run([lab, q[0], q[1]["seed"], "1", q[3]], check=True, stdout=R.subprocess.PIPE, text=True).stdout
    with ThreadPoolExecutor(3) as ex: told = list(ex.map(proves, grid))
    for q, (name, word), t in zip(grid, N, told): print(f'{q[0]:8}{q[1]["seed"]:>6} {q[3]:8} {name}, {word}: ' + ("no fault" if "1 courses out of 1 seeds, 0 with a fault" in t else "FAULTS\n" + t))
    W, H = cw * len(COLUMNS), ch * rows
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="#f6ead0"/>']
    for i, q in enumerate(grid): s.append(draw(q[1], (i // rows) * cw + 6, (i % rows) * ch + 6, cw - 12, ch - 12, I[q[3]], *N[i]))
    R.picture("\n".join(s) + "</svg>", W, H, out)
