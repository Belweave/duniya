#!/usr/bin/env python3
"""What a run's figure did, in numbers, from the diary that walk writes beside its tape: OUT/NAME.fig, a line a tick.

  measure.py FILE.fig ...

Foot slide: how fast the place that carries a foot (its ball when the clip has it down, else its heel) moves over the ground
in ticks where it is down now and was a tick before. On ground that moves this counts the ground's way too.
Answers to the stick: each time what is wanted of the walker changes, how long until the capsule and the figure's hips move
(over 0.1 m/s), or stand (under 0.1), or face the new way (within 10 degrees), and how far they went meanwhile.
Of a turn also how it stands in the second after: ticks with no foot down, ticks with both feet more than 0.25 m behind the hips
(the way it is to go), or both so far ahead of them: hanging; the longest stretch of each; and how far the root is from the capsule.
"""
import math, sys

HZ = 60.0
class T:
    def __init__(s, w):
        f = [float(x) for x in w[1:13]]
        s.n, s.at, s.v, s.face, s.wish = int(w[0]), f[0:3], (f[3], f[4]), f[5], (f[6], f[7])
        s.root, s.rface, s.clip, s.frame = f[8:11], f[11], w[13], int(w[14])
        s.rate, s.jumped, s.slips = float(w[15]), int(w[16]), int(w[17])
        s.hips = [float(x) for x in w[18:21]]
        s.feet = [([float(x) for x in w[a:a + 3]], [float(x) for x in w[a + 3:a + 6]], int(w[a + 6])) for a in (21, 28)]
        s.hface = float(w[35]) if len(w) > 35 else None

def flat(a, b): return math.hypot(a[0] - b[0], a[2] - b[2])
def turn(a, b): return abs((a - b + math.pi) % (2 * math.pi) - math.pi)
def longest(oks):
    n = most = 0
    for ok in oks: n = n + 1 if ok else 0; most = max(most, n)
    return f"{sum(oks)} ticks, {most} in a row"
def after_turn(ts, to):
    x, z = math.sin(to), math.cos(to)
    aside = lambda t: [((h[0] + b[0]) / 2 - t.hips[0]) * x + ((h[2] + b[2]) / 2 - t.hips[2]) * z for h, b, _ in t.feet]
    ts = ts[:60]
    return (f"; in the second after: no foot down {longest([not (t.feet[0][2] or t.feet[1][2]) for t in ts])}; both feet behind {longest([max(aside(t)) < -.25 for t in ts])}; "
            f"both ahead {longest([min(aside(t)) > .25 for t in ts])}; root from capsule at most {100 * max(flat(t.at, t.root) for t in ts):.0f} cm; hips at least {100 * min(t.hips[1] - t.at[1] for t in ts):.0f} cm up")
def part(xs, p): return sorted(xs)[min(len(xs) - 1, int(len(xs) * p))] if xs else 0.0

def main():
    for path in sys.argv[1:]:
        ts = [T(l.split()) for l in open(path) if l.strip()]
        name = path.split("/")[-1][:-4]
        slides, low, gaps = [], [], []
        for a, b in zip(ts, ts[1:]):
            gaps.append(flat(b.at, b.root))
            for (h0, b0, d0), (h1, b1, d1) in zip(a.feet, b.feet):
                if d0 & 2 and d1 & 2: slides.append(flat(b1, b0) * HZ)
                elif d0 & 1 and d1 & 1: slides.append(flat(h1, h0) * HZ)
                low.append(min(h1[1], b1[1]) - b.at[1])
        print(f"{name}: slide mean {100 * sum(slides) / max(1, len(slides)):.2f} cm/s, 95 of 100 under {100 * part(slides, .95):.1f}, worst {100 * max(slides, default=0):.0f}, over {len(slides)} foot-ticks; "
              f"slips {ts[-1].slips}; jumps {sum(t.jumped for t in ts)} in {len(ts) / HZ:.1f} s; root from capsule mean {100 * sum(gaps) / len(gaps):.0f} cm, most {100 * max(gaps):.0f}; lowest sole {100 * min(low):.1f} cm")
        i = 1
        while i < len(ts):
            a, b = ts[i - 1], ts[i]
            was, now = math.hypot(*a.wish), math.hypot(*b.wish)
            if (was > 0) != (now > 0) or abs(was - now) > 0.5 or (now > 0 and turn(math.atan2(*a.wish), math.atan2(*b.wish)) > 0.5):
                said = []
                rest = ts[i:]
                for other in range(1, len(rest)):
                    if rest[other].wish != rest[0].wish: rest = rest[:other]; break
                def first(ok): return next((k for k in range(1, len(rest)) if ok(rest[k - 1], rest[k])), None)
                def sec(k): return "never" if k is None else f"{(k + 1) / HZ:.2f} s"
                speed_c = lambda p, q: flat(p.at, q.at) * HZ
                speed_h = lambda p, q: flat(p.hips, q.hips) * HZ
                if was == 0:
                    said = [f"from rest to {now:.1f} m/s: hips move after {sec(first(lambda p, q: speed_h(p, q) > .1))}, at nine tenths of the speed after {sec(first(lambda p, q: speed_h(p, q) > .9 * now))} (capsule {sec(first(lambda p, q: speed_c(p, q) > .9 * now))})"]
                elif now == 0:
                    k, h = first(lambda p, q: speed_c(p, q) < .1), first(lambda p, q: speed_h(p, q) < .1)
                    far = lambda j, key: "?" if j is None else f"{flat(getattr(rest[0], key), getattr(rest[j], key)):.2f} m"
                    said = [f"from {was:.1f} m/s to rest: capsule stands after {sec(k)}, {far(k, 'at')}; hips after {sec(h)}, {far(h, 'hips')}"]
                else:
                    d = math.degrees(turn(math.atan2(*a.wish), math.atan2(*b.wish)))
                    to = math.atan2(*b.wish)
                    said = [f"turn of {d:.0f} degrees at {was:.1f} to {now:.1f} m/s: capsule faces it after {sec(first(lambda p, q: turn(q.face, to) < .175))}, figure after {sec(first(lambda p, q: turn(q.rface, to) < .175))}{'' if rest[0].hface is None else ', its hips within 30 degrees after ' + sec(first(lambda p, q: turn(q.hface, to) < .524))}" + after_turn(rest, to)]
                    if d < 10: said = [f"from {was:.1f} to {now:.1f} m/s: hips at nine tenths of the way there after {sec(first(lambda p, q: (speed_h(p, q) - was) / (now - was) > .9))}"]
                print(f"  tick {b.n}: {said[0]}")
            i += 1
        clips = {}
        for t in ts: clips[t.clip] = clips.get(t.clip, 0) + 1
        print("  clips: " + ", ".join(f"{k} {v}" for k, v in sorted(clips.items(), key=lambda x: -x[1])[:8]))

main()
