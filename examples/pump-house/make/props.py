"""Makes props/wheel.glb and props/raft.glb: plain Python, no packages. Metres, y up."""
import json, math, random, struct, zlib, sys, os
R = random.Random(7)

def png(w, h, rule):
    raw = b''.join(b'\0' + bytes(max(0, min(255, int(c * 255))) for x in range(w) for c in rule(x / w, y / h)) for y in range(h))
    def part(n, d): return struct.pack('>I', len(d)) + n + d + struct.pack('>I', zlib.crc32(n + d))
    return b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + part(b'IDAT', zlib.compress(raw, 9)) + part(b'IEND', b'')

class Mesh:
    def __init__(s): s.p, s.n, s.t, s.i = [], [], [], []
    def grid(s, rows, closed=False):
        """rows of (point, normal, uv); quads between them, seen from outside."""
        b, w = len(s.p), len(rows[0])
        for r in rows:
            for p, n, t in r: s.p.append(p); s.n.append(n); s.t.append(t)
        for a in range(len(rows) - 1):
            for c in range(w - 1):
                k = b + a * w + c
                s.i += [k, k + 1, k + w + 1, k, k + w + 1, k + w]
    def ring(s, big, small, at=(0, 0, 0), axis='x', m=40, k=10):
        rows = []
        for a in range(m + 1):
            u = 2 * math.pi * a / m; r = []
            for c in range(k + 1):
                v = 2 * math.pi * c / k
                d = big + small * math.cos(v)
                q = (small * math.sin(v), d * math.cos(u), d * math.sin(u)); n = (math.sin(v), math.cos(v) * math.cos(u), math.cos(v) * math.sin(u))
                if axis == 'z': q, n = (q[1], q[2], q[0]), (n[1], n[2], n[0])
                if axis == 'y': q, n = (q[2], q[0], q[1]), (n[2], n[0], n[1])
                r.append((tuple(q[j] + at[j] for j in range(3)), n, (a / m * 4, c / k)))
            rows.append(r)
        s.grid(rows)
    def rod(s, a, b, r0, r1=None, k=12, caps=True, tex=(0, 0, 1, 1)):
        r1 = r0 if r1 is None else r1
        d = [b[j] - a[j] for j in range(3)]; L = math.sqrt(sum(x * x for x in d)); d = [x / L for x in d]
        h = (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)
        u = cross(h, d); l = math.sqrt(dot(u, u)); u = [x / l for x in u]; v = cross(d, u)
        def at(c, r, o): return tuple(o[j] + r * (math.cos(c) * u[j] + math.sin(c) * v[j]) for j in range(3))
        rows = []
        for o, r, y in ((a, r0, 0), (b, r1, 1)):
            rows.append([(at(-2 * math.pi * c / k, r, o), at(-2 * math.pi * c / k, 1, (0, 0, 0)), (tex[0] + tex[2] * c / k, tex[1] + tex[3] * y)) for c in range(k + 1)])
        s.grid(rows)
        if caps:
            for o, r, n, sg in ((a, r0, [-x for x in d], 1), (b, r1, d, -1)):
                m = len(s.p); s.p.append(tuple(o)); s.n.append(tuple(n)); s.t.append((.5, .5))
                for c in range(k + 1): s.p.append(at(-2 * math.pi * c / k, r, o)); s.n.append(tuple(n)); s.t.append((.5 + .3 * math.cos(c), .5 + .3 * math.sin(c)))
                for c in range(k): s.i += [m, m + 1 + c + (1 if sg > 0 else 0), m + 1 + c + (0 if sg > 0 else 1)]
    def box(s, lo, hi, tex, tilt=0.0):
        """`tex`: where on the picture its boards lie, u along z. A little tilt about z, so that no two boards lie alike."""
        mid = [(lo[j] + hi[j]) / 2 for j in range(3)]; c, q = math.cos(tilt), math.sin(tilt)
        def rot(p): x, y = p[0] - mid[0], p[1] - mid[1]; return (mid[0] + x * c - y * q, mid[1] + x * q + y * c, p[2])
        for ax in range(3):
            for sg in (-1, 1):
                n = [0, 0, 0]; n[ax] = sg
                a, b = (ax + 1) % 3, (ax + 2) % 3
                if sg < 0: a, b = b, a
                k = len(s.p)
                for da, db in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    p = [0, 0, 0]; p[ax] = hi[ax] if sg > 0 else lo[ax]; p[a] = hi[a] if da else lo[a]; p[b] = hi[b] if db else lo[b]
                    s.p.append(rot(p)); s.n.append((n[0] * c - n[1] * q, n[0] * q + n[1] * c, n[2]))
                    s.t.append((tex[0] + (p[2] - lo[2]) * .4, tex[1] + ((p[0] - lo[0]) if ax != 0 else (p[1] - lo[1])) * .4))
                s.i += [k, k + 1, k + 2, k, k + 2, k + 3]

def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def dot(a, b): return sum(x * y for x, y in zip(a, b))

def turn_out(m):
    """Every triangle's corners go counter-clockwise as seen from where its normals point."""
    for k in range(0, len(m.i), 3):
        a, b, c = m.i[k:k + 3]; pa, pb, pc = m.p[a], m.p[b], m.p[c]
        g = cross([pb[j] - pa[j] for j in range(3)], [pc[j] - pa[j] for j in range(3)])
        if dot(g, m.n[a]) + dot(g, m.n[b]) + dot(g, m.n[c]) < 0: m.i[k + 1], m.i[k + 2] = c, b

def save(path, parts, materials, pictures):
    blob, views, acc, prims = b'', [], [], []
    def put(d, target=None):
        nonlocal blob
        blob += b'\0' * (-len(blob) % 4); v = {'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(d)}
        if target: v['target'] = target
        views.append(v); blob += d; return len(views) - 1
    for m, mat in parts:
        turn_out(m)
        at = {}
        for key, rows, kind in (('POSITION', m.p, 'VEC3'), ('NORMAL', m.n, 'VEC3'), ('TEXCOORD_0', m.t, 'VEC2')):
            v = put(b''.join(struct.pack('<%df' % len(r), *r) for r in rows), 34962)
            a = {'bufferView': v, 'componentType': 5126, 'count': len(rows), 'type': kind}
            if key == 'POSITION': a['min'] = [min(r[j] for r in rows) for j in range(3)]; a['max'] = [max(r[j] for r in rows) for j in range(3)]
            acc.append(a); at[key] = len(acc) - 1
        v = put(struct.pack('<%dI' % len(m.i), *m.i), 34963); acc.append({'bufferView': v, 'componentType': 5125, 'count': len(m.i), 'type': 'SCALAR'})
        prims.append({'attributes': at, 'indices': len(acc) - 1, 'material': mat})
    images = [{'bufferView': put(p), 'mimeType': 'image/png'} for p in pictures]
    name = os.path.basename(path)[:-4]
    g = {'asset': {'version': '2.0', 'generator': 'make/props.py'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': name}], 'meshes': [{'name': name, 'primitives': prims}],
         'materials': materials, 'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': 0}]}
    if images: g['images'] = images; g['textures'] = [{'source': i, 'sampler': 0} for i in range(len(images))]; g['samplers'] = [{'wrapS': 10497, 'wrapT': 10497}]
    blob += b'\0' * (-len(blob) % 4); g['buffers'][0]['byteLength'] = len(blob)
    j = json.dumps(g).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
    print(path, sum(len(m.i) for m, _ in parts) // 3, 'triangles', 28 + len(j) + len(blob), 'bytes')

def noise(seed, n):
    r = random.Random(seed); g = [[r.random() for _ in range(n)] for _ in range(n)]
    def at(u, v):
        x, y = u * n % n, v * n % n; i, j = int(x), int(y); a, b = x - i, y - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        p, q = (i + 1) % n, (j + 1) % n
        return (g[j][i] * (1 - a) + g[j][p] * a) * (1 - b) + (g[q][i] * (1 - a) + g[q][p] * a) * b
    return at

def wheel(path):
    red, iron = Mesh(), Mesh()
    red.ring(0.40, 0.030, m=56, k=12)
    for i in range(6):
        a = math.pi / 3 * i; c, s = math.cos(a), math.sin(a)
        # Spokes that bow out towards whoever turns it.
        pts = [(0.055 * math.sin(math.pi * t) + 0.03 * (1 - t), c * (0.05 + 0.34 * t), s * (0.05 + 0.34 * t)) for t in (0, .25, .5, .75, 1)]
        for p, q in zip(pts, pts[1:]): red.rod(p, q, 0.021, 0.019, k=10, caps=False)
    iron.rod((-0.16, 0, 0), (0.07, 0, 0), 0.036, k=16); iron.rod((-0.02, 0, 0), (0.05, 0, 0), 0.075, 0.062, k=20); iron.rod((0.07, 0, 0), (0.10, 0, 0), 0.03, k=6)
    iron.rod((0.0, 0.40, 0), (0.17, 0.40, 0), 0.016, k=10); iron.rod((0.06, 0.40, 0), (0.18, 0.40, 0), 0.026, 0.023, k=12)
    rust = noise(3, 24); fine = noise(5, 90)
    def paint(u, v):
        k = 0.6 * rust(u, v) + 0.4 * fine(u, v)
        if k > 0.62: return (0.20, 0.10, 0.055)
        d = 0.75 + 0.5 * fine(v, u); return (0.60 * d, 0.075 * d, 0.045 * d)
    save(path, [(red, 0), (iron, 1)], [
        {'name': 'paint', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0.15, 'roughnessFactor': 0.38}},
        {'name': 'iron', 'pbrMetallicRoughness': {'baseColorFactor': [0.22, 0.21, 0.20, 1], 'metallicFactor': 0.9, 'roughnessFactor': 0.42}}], [png(256, 256, paint)])

def raft(path):
    wood, dark = Mesh(), Mesh()
    X, Z = 1.08, 1.20
    n = 9; w = 2 * X / n
    for i in range(n):
        x = -X + w * i; y = 0.468 + R.uniform(0, .012)
        wood.box((x + .008, y, -Z + R.uniform(0, .05)), (x + w - .008, y + .068, Z - R.uniform(0, .05)), (R.random(), i * .125 + .01), R.uniform(-.012, .012))
    for z in (-.92, 0, .92): wood.box((-X + .02, .37, z - .07), (X - .02, .468, z + .07), (R.random(), R.random()))
    for x in (-.62, .62):
        # Two rows of casks that carry it: staves with a belly, and hoops.
        for z in (-.56, .56):
            for a, b, p, q in ((-.46, -.2, .152, .180), (-.2, .2, .180, .180), (.2, .46, .180, .152)): wood.rod((x, .186, z + a), (x, .186, z + b), p, q, k=20, caps=abs(a) > .4 or abs(b) > .4, tex=(0, .3, 1, .25))
            for h, r in ((-.40, .160), (-.18, .184), (.18, .184), (.40, .160)): dark.ring(r, .008, at=(x, .186, z + h), axis='z', m=24, k=6)
    # Rope lashed over the beams, and an iron ring at each corner.
    for x in (-.84, -.36, .36, .84):
        for z in (-.92, .92): dark.ring(.088, .013, at=(x, .468, z), axis='x', m=20, k=6)
    a, b = noise(11, 10), noise(13, 64)
    def grain(u, v):
        s = math.sin((v * 8 + 1.6 * a(u * .25, v)) * 26) * .5 + .5
        k = .45 + .34 * s + .35 * (b(u * .15, v) - .5) + .3 * (a(v, u) - .5)
        return (0.36 * k + .05, 0.235 * k + .035, 0.14 * k + .025)
    save(path, [(wood, 0), (dark, 1)], [
        {'name': 'wood', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0.0, 'roughnessFactor': 0.48}},
        {'name': 'rope', 'pbrMetallicRoughness': {'baseColorFactor': [0.16, 0.12, 0.075, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.8}}], [png(512, 512, grain)])

here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'props')
wheel(os.path.join(here, 'wheel.glb')); raft(os.path.join(here, 'raft.glb'))
