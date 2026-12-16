"""Low-poly world for 'Gravity Town': static mesh (terrain, town, trees, mountains) + dynamic floating objects."""
import math
import numpy as np

rng = np.random.default_rng(7)
WATER_Y = -0.35
LAKE = (70.0, -12.0, 27.0)          # cx, cz, radius
TOWER = (0.0, 0.0)
CLOCK_C = np.array([0.0, 24.0, 3.62])  # clock face centre (faces +z)
SIREN = np.array([9.5, 10.6, 9.5])    # siren light position
MACHINE = np.array([36.0, 0.0, 6.0])


# ---------------------------------------------------------------- primitives (return tris (N,3,3), cols (N,3))
def _rot_y(p, a):
    c, s = math.cos(a), math.sin(a)
    q = p.copy(); q[..., 0] = c * p[..., 0] + s * p[..., 2]; q[..., 2] = -s * p[..., 0] + c * p[..., 2]
    return q


CUBE_Q = [  # quads of unit cube [-.5,.5]^3 (x,z) and [0,1] in y
    [(-.5, 0, .5), (.5, 0, .5), (.5, 1, .5), (-.5, 1, .5)], [(.5, 0, -.5), (-.5, 0, -.5), (-.5, 1, -.5), (.5, 1, -.5)],
    [(.5, 0, .5), (.5, 0, -.5), (.5, 1, -.5), (.5, 1, .5)], [(-.5, 0, -.5), (-.5, 0, .5), (-.5, 1, .5), (-.5, 1, -.5)],
    [(-.5, 1, .5), (.5, 1, .5), (.5, 1, -.5), (-.5, 1, -.5)], [(-.5, 0, -.5), (.5, 0, -.5), (.5, 0, .5), (-.5, 0, .5)]]


def quads_to_tris(qs):
    out = []
    for q in qs:
        out += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    return np.array(out, np.float32)


UNIT_CUBE = quads_to_tris(CUBE_Q)


def box(x, y, z, sx, sy, sz, col, ry=0.0):
    t = UNIT_CUBE * np.array([sx, sy, sz], np.float32)
    t = _rot_y(t, ry) + np.array([x, y, z], np.float32)
    return t, np.tile(np.array(col, np.float32), (len(t), 1))


def roof(x, y, z, sx, h, sz, col, ry=0.0):
    """gable roof, ridge along x."""
    a, b = sx / 2, sz / 2
    p = [(-a, 0, b), (a, 0, b), (a, h, 0), (-a, h, 0), (a, 0, -b), (-a, 0, -b)]
    P = lambda i: p[i]
    tris = [[P(0), P(1), P(2)], [P(0), P(2), P(3)], [P(4), P(5), P(3)], [P(4), P(3), P(2)], [P(1), P(4), P(2)], [P(5), P(0), P(3)]]
    t = np.array(tris, np.float32)
    t = _rot_y(t, ry) + np.array([x, y, z], np.float32)
    cols = np.tile(np.array(col, np.float32), (len(t), 1)); cols[4:] *= 0.8
    return t, cols


def cone(x, y, z, r, h, col, n=7, ry=0.0):
    tris = []
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n + ry, 2 * math.pi * (i + 1) / n + ry
        p0 = (r * math.cos(a0), 0, r * math.sin(a0)); p1 = (r * math.cos(a1), 0, r * math.sin(a1))
        tris += [[p0, p1, (0, h, 0)], [p1, p0, (0, 0, 0)]]
    t = np.array(tris, np.float32) + np.array([x, y, z], np.float32)
    return t, np.tile(np.array(col, np.float32), (len(t), 1))


def cyl(x, y, z, r, h, col, n=10, top_col=None):
    tris, cols = [], []
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p0b, p1b = (r * math.cos(a0), 0, r * math.sin(a0)), (r * math.cos(a1), 0, r * math.sin(a1))
        p0t, p1t = (p0b[0], h, p0b[2]), (p1b[0], h, p1b[2])
        tris += [[p0b, p1b, p1t], [p0b, p1t, p0t], [p0t, p1t, (0, h, 0)], [p1b, p0b, (0, 0, 0)]]
        cols += [col, col, top_col or col, col]
    t = np.array(tris, np.float32) + np.array([x, y, z], np.float32)
    return t, np.array(cols, np.float32)


def ico(r=1.0, sub=0, jitter=0.0, seed=0):
    t = (1 + 5 ** .5) / 2
    v = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
                  (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float)
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    v = list(v / np.linalg.norm(v, axis=1)[:, None])
    for _ in range(sub):
        cache, nf = {}, []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in cache:
                m = (v[a] + v[b]) / 2; v.append(m / np.linalg.norm(m)); cache[k] = len(v) - 1
            return cache[k]
        for a, b, c in f:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a); nf += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        f = nf
    v = np.array(v)
    if jitter:
        v *= 1 + np.random.default_rng(seed).uniform(-jitter, jitter, (len(v), 1))
    return (v[np.array(f)] * r).astype(np.float32)


class Mesh:
    def __init__(self): self.t, self.c = [], []
    def add(self, tc): self.t.append(tc[0]); self.c.append(tc[1])
    def arrays(self):
        t = np.concatenate(self.t).astype(np.float32); c = np.concatenate(self.c).astype(np.float32)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        n = np.repeat(n[:, None], 3, axis=1); cc = np.repeat(c[:, None], 3, axis=1)
        return np.concatenate([t, n, cc], axis=2).reshape(-1, 9).astype(np.float32)


# ---------------------------------------------------------------- terrain
def vnoise(x, z, scale, seed):
    r = np.random.default_rng(seed); g = r.random((80, 80))
    xs, zs = x / scale + 40, z / scale + 40
    i, j = np.floor(xs).astype(int) % 79, np.floor(zs).astype(int) % 79
    fx, fz = xs - np.floor(xs), zs - np.floor(zs)
    fx, fz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
    a = g[i, j] * (1 - fx) + g[i + 1, j] * fx; b = g[i, j + 1] * (1 - fx) + g[i + 1, j + 1] * fx
    return a * (1 - fz) + b * fz


def sstep(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)


def height(x, z):
    n = vnoise(x, z, 40, 1) * 0.6 + vnoise(x, z, 17, 2) * 0.3 + vnoise(x, z, 7, 3) * 0.1
    db = np.maximum.reduce([np.abs(x) - 115, -95 - z, z - 230])
    hill = sstep(0, 60, db) * (6 + 32 * n)
    ridge = 1 - np.abs(vnoise(x, z, 55, 4) * 2 - 1)
    mount = sstep(-115, -190, z) * (35 + 95 * ridge * (0.5 + 0.5 * n))
    h = np.maximum(hill, mount) + 0.25 * (vnoise(x, z, 5, 5) - 0.5)
    d = np.hypot(x - LAKE[0], z - LAKE[1])
    h = np.where(d < LAKE[2] + 4, h - 3.2 * sstep(LAKE[2] + 4, LAKE[2] - 6, d), h)
    return h


FARM_COLS = [(0.97, 0.80, 0.22), (0.52, 0.80, 0.26), (0.30, 0.58, 0.20), "rose", (0.66, 0.50, 0.86), (0.93, 0.62, 0.20), "stripe"]


def terrain(mesh, half=300.0, step=3.0):
    xs = np.arange(-half, half + 0.1, step); n = len(xs)
    X, Z = np.meshgrid(xs, xs, indexing="ij"); Y = height(X, Z)
    P = np.stack([X, Y, Z], -1).astype(np.float32)
    tris = []
    a, b, c, d = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]
    flip = ((np.arange(n - 1)[:, None] + np.arange(n - 1)[None, :]) % 2 == 0)[..., None, None]
    t1 = np.where(flip, np.stack([a, d, c], 2), np.stack([a, d, b], 2))
    t2 = np.where(flip, np.stack([a, c, b], 2), np.stack([b, d, c], 2))
    T = np.concatenate([t1.reshape(-1, 3, 3), t2.reshape(-1, 3, 3)])
    cen = T.mean(1); cx, cy, cz = cen[:, 0], cen[:, 1], cen[:, 2]
    nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    slope = 1 - np.abs(nrm[:, 1])
    r = np.random.default_rng(3).random(len(T))
    col = np.zeros((len(T), 3), np.float32)
    grass = np.array([0.36, 0.70, 0.24]) * (0.9 + 0.2 * r[:, None])
    col[:] = grass
    # farms
    farm = (cz > 54) & (cz < 225) & (np.abs(cx) < 112) & (np.abs(cx) > 5)
    pid = (np.floor(cx / 18).astype(int) * 31 + np.floor(cz / 15).astype(int) * 17) % len(FARM_COLS)
    for k, fc in enumerate(FARM_COLS):
        m = farm & (pid == k)
        if fc == "stripe":
            row = (np.floor(cz / 3).astype(int) % 2 == 0)
            col[m & row] = (0.90, 0.22, 0.22); col[m & ~row] = (0.40, 0.70, 0.25)
        elif fc == "rose":
            row = (np.floor(cx / 3).astype(int) % 2 == 0)
            col[m & row] = (0.98, 0.55, 0.70); col[m & ~row] = (0.45, 0.74, 0.27)
        else:
            col[m] = np.array(fc) * (0.95 + 0.08 * r[m, None])
    edge = farm & ((np.abs((cz % 15) - 7.5) > 6.6) | (np.abs((cx % 18) - 9) > 8.1))
    col[edge] = (0.30, 0.55, 0.20)
    # hills and mountains
    rock = (slope > 0.42) & (cy > 6)
    col[rock] = np.array([0.56, 0.52, 0.50]) * (0.85 + 0.25 * r[rock, None])
    hiland = (cy > 14) & ~rock
    col[hiland] = np.array([0.28, 0.55, 0.22]) * (0.85 + 0.25 * r[hiland, None])
    snow = cy > 62 + 10 * r
    col[snow] = (0.95, 0.97, 1.0)
    sand = (np.hypot(cx - LAKE[0], cz - LAKE[1]) < LAKE[2] + 2.5)
    col[sand] = (0.88, 0.80, 0.56)
    mesh.t.append(T.astype(np.float32)); mesh.c.append(col)
    return X, Y, Z


def lake_mesh(n=40):
    cx, cz, R = LAKE; tris = []
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        tris.append([(cx, WATER_Y, cz), (cx + (R + 1.5) * math.cos(a1), WATER_Y, cz + (R + 1.5) * math.sin(a1)),
                     (cx + (R + 1.5) * math.cos(a0), WATER_Y, cz + (R + 1.5) * math.sin(a0))])
    m = Mesh(); m.t.append(np.array(tris, np.float32)); m.c.append(np.tile([[0.20, 0.55, 0.85]], (n, 1)).astype(np.float32))
    return m


# ---------------------------------------------------------------- town
PASTEL = [(0.98, 0.95, 0.86), (0.98, 0.86, 0.66), (0.80, 0.90, 0.98), (0.98, 0.80, 0.78), (0.86, 0.96, 0.80), (0.96, 0.92, 0.70)]
ROOFS = [(0.85, 0.24, 0.20), (0.25, 0.42, 0.78), (0.55, 0.30, 0.18), (0.35, 0.35, 0.40), (0.92, 0.45, 0.15)]
SHIRTS = [(0.95, 0.25, 0.25), (0.20, 0.55, 0.95), (0.98, 0.80, 0.15), (0.30, 0.80, 0.40), (0.85, 0.40, 0.90), (1.0, 0.55, 0.15)]
SKIN = [(0.98, 0.80, 0.62), (0.85, 0.62, 0.45), (0.62, 0.42, 0.28)]
PANTS = [(0.20, 0.22, 0.35), (0.15, 0.30, 0.55), (0.35, 0.25, 0.18), (0.25, 0.25, 0.28)]
HAIRS = [(0.10, 0.08, 0.06), (0.40, 0.22, 0.10), (0.85, 0.65, 0.25), (0.55, 0.15, 0.08), (0.05, 0.05, 0.05)]


def house(m, x, z, ry, w=7, d=7, h=None):
    h = h or rng.uniform(4, 6.5); wall = PASTEL[rng.integers(len(PASTEL))]; rc = ROOFS[rng.integers(len(ROOFS))]
    m.add(box(x, 0, z, w, h, d, wall, ry))
    m.add(roof(x, h, z, w + 0.8, rng.uniform(2.2, 3.4), d + 0.8, rc, ry))
    fx, fz = math.sin(ry), math.cos(ry)  # front faces local +z
    def local(lx, ly, lz):
        return x + math.cos(ry) * lx + math.sin(ry) * lz, ly, z - math.sin(ry) * lx + math.cos(ry) * lz
    px, py, pz = local(0, 0, d / 2 + 0.05); m.add(box(px, 0, pz, 1.3, 2.2, 0.2, (0.45, 0.25, 0.12), ry))
    for lx in (-w / 3, w / 3):
        px, py, pz = local(lx, 0, d / 2 + 0.05); m.add(box(px, 2.4 if h > 4.6 else 1.6, pz, 1.2, 1.2, 0.2, (0.25, 0.45, 0.75), ry))
    if rng.random() < 0.4:
        px, py, pz = local(w / 4, 0, 0); m.add(box(px, h + 0.8, pz, 0.8, 2.4, 0.8, (0.6, 0.35, 0.3), ry))


def tree(m, x, z, y=0.0, s=1.0, kind=None):
    kind = kind or ("round" if rng.random() < 0.6 else "pine")
    m.add(box(x, y, z, 0.5 * s, 1.6 * s, 0.5 * s, (0.45, 0.28, 0.15)))
    if kind == "round":
        g = np.array([0.22, 0.55, 0.18]) * rng.uniform(0.8, 1.25)
        t = ico(2.1 * s * rng.uniform(0.85, 1.2), 0, 0.15, int(rng.integers(1e6))) * np.array([1, 1.1, 1]) + np.array([x, y + 3.0 * s, z])
        m.t.append(t.astype(np.float32)); m.c.append(np.tile(g, (len(t), 1)).astype(np.float32))
    else:
        g = np.array([0.15, 0.45, 0.22]) * rng.uniform(0.8, 1.2)
        m.add(cone(x, y + 1.2 * s, z, 1.9 * s, 3.2 * s, g, 7, rng.uniform(0, 6)))
        m.add(cone(x, y + 3.0 * s, z, 1.4 * s, 2.8 * s, g * 1.1, 7, rng.uniform(0, 6)))


def person_static(m, x, z, ry, shirt, skin, reach=True, scale=1.0):
    s = scale
    def L(lx, lz):
        return x + math.cos(ry) * lx + math.sin(ry) * lz, z - math.sin(ry) * lx + math.cos(ry) * lz
    for lx in (-0.17, 0.17):
        px, pz = L(lx * s, 0); m.add(box(px, 0, pz, 0.26 * s, 0.85 * s, 0.3 * s, (0.2, 0.22, 0.35), ry))
    m.add(box(x, 0.85 * s, z, 0.62 * s, 0.65 * s, 0.36 * s, shirt, ry))
    m.add(box(x, 1.5 * s, z, 0.44 * s, 0.44 * s, 0.44 * s, skin, ry))
    for lx in (-0.38, 0.38):  # arms reaching forward to the rail
        px, pz = L(lx * s, 0.32 * s if reach else 0); m.add(box(px, 1.12 * s, pz, 0.18 * s, 0.18 * s, (0.75 if reach else 0.2) * s, shirt, ry))
    return 1.94 * s  # head top


def rail(m, x0, z0, x1, z1):
    L = math.hypot(x1 - x0, z1 - z0); ry = math.atan2(x1 - x0, z1 - z0); n = int(L / 2.5) + 1
    Y = (1.0, 0.80, 0.10)
    for i in range(n + 1):
        k = i / n; m.add(box(x0 + (x1 - x0) * k, 0, z0 + (z1 - z0) * k, 0.18, 1.2, 0.18, (0.2, 0.2, 0.22)))
    for y in (0.65, 1.15):
        m.add(box((x0 + x1) / 2, y, (z0 + z1) / 2, 0.12, 0.1, L, Y, ry))


def car(m, x, z, ry, col):
    def L(lx, lz):
        return x + math.cos(ry) * lx + math.sin(ry) * lz, z - math.sin(ry) * lx + math.cos(ry) * lz
    m.add(box(x, 0.35, z, 1.9, 0.75, 4.0, col, ry))
    px, pz = L(0, -0.2); m.add(box(px, 1.1, pz, 1.7, 0.65, 2.1, (0.75, 0.88, 0.98), ry))
    for lx in (-0.95, 0.95):
        for lz in (-1.3, 1.3):
            px, pz = L(lx, lz); m.add(box(px, 0, pz, 0.3, 0.6, 0.7, (0.12, 0.12, 0.14), ry))
            # chain: links from the car corner down to a peg in the road
            for i in range(5):
                k = i / 4; qx, qz = L(lx * (1 + 0.55 * k), lz * (1 + 0.18 * k))
                m.add(box(qx, 0.62 * (1 - k), qz, 0.22, 0.22, 0.22, (0.78, 0.78, 0.84), ry + 0.6 * (i % 2)))
            qx, qz = L(lx * 1.55, lz * 1.18); m.add(box(qx, 0, qz, 0.3, 0.12, 0.3, (0.55, 0.55, 0.6)))


def cow(m, x, z, ry):
    def L(lx, ly, lz):
        return x + math.cos(ry) * lx + math.sin(ry) * lz, ly, z - math.sin(ry) * lx + math.cos(ry) * lz
    W = (0.97, 0.97, 0.95); K = (0.12, 0.12, 0.12)
    for lx in (-0.35, 0.35):
        for lz in (-0.7, 0.7):
            px, py, pz = L(lx, 0, lz); m.add(box(px, 0, pz, 0.24, 0.8, 0.24, W, ry))
    m.add(box(x, 0.8, z, 1.0, 0.85, 2.0, W, ry))
    for (lx, lz, sx, sz) in ((0.51, 0.3, 0.02, 0.7), (-0.51, -0.4, 0.02, 0.6), (0.2, -0.6, 0.5, 0.02)):
        px, py, pz = L(lx, 0, lz); m.add(box(px, 1.0, pz, sx + 0.01, 0.45, sz + 0.01, K, ry))
    px, py, pz = L(0, 0, 1.25); m.add(box(px, 1.25, pz, 0.6, 0.6, 0.6, W, ry))
    px, py, pz = L(0, 0, 1.6); m.add(box(px, 1.25, pz, 0.5, 0.3, 0.15, (0.98, 0.65, 0.70), ry))
    for lx in (-0.32, 0.32):
        px, py, pz = L(lx, 0, 1.25); m.add(box(px, 1.75, pz, 0.12, 0.2, 0.12, (0.95, 0.9, 0.7), ry))
    # seat belt: red strap over the back + yellow buckle + ground pegs
    px, py, pz = L(0, 0, 0.1); m.add(box(px, 0.78, pz, 1.08, 0.93, 0.32, (0.92, 0.12, 0.15), ry))
    px, py, pz = L(0.56, 0, 0.1); m.add(box(px, 1.05, pz, 0.06, 0.3, 0.42, (1.0, 0.82, 0.1), ry))
    for lx in (-0.9, 0.9):
        px, py, pz = L(lx, 0, 0.1); m.add(box(px, 0, pz, 0.25, 0.3, 0.25, (0.5, 0.5, 0.55), ry))
        qx, qy, qz = L(lx * 0.75, 0, 0.1); m.add(box(qx, 0.25, qz, 0.35, 0.12, 0.2, (0.92, 0.12, 0.15), ry))


def fence(m, x0, z0, x1, z1):
    L = math.hypot(x1 - x0, z1 - z0); ry = math.atan2(x1 - x0, z1 - z0); n = int(L / 3) + 1
    for i in range(n + 1):
        k = i / n; m.add(box(x0 + (x1 - x0) * k, 0, z0 + (z1 - z0) * k, 0.25, 1.3, 0.25, (0.5, 0.32, 0.18)))
    for y in (0.5, 1.0):
        m.add(box((x0 + x1) / 2, y, (z0 + z1) / 2, 0.12, 0.14, L, (0.62, 0.40, 0.22), ry))


# ---------------------------------------------------------------- dynamic objects
class Dyn:
    """Instanced objects of one base mesh. Fields per instance; floating motion given tau (s since gravity went off)."""
    def __init__(self, base, emit=0.0):
        self.base = base; self.rows = []; self.emit = emit
    def add(self, pos, scl, rot, col, v, drift=(0, 0), spin=(0, 0, 0), floats=True, ground=None, splash=False, group=0):
        self.rows.append(dict(p=pos, s=scl, r=rot, c=col, v=v, d=drift, w=spin, f=floats, g=pos[1] if ground is None else ground, sp=splash, grp=group))
    def finalize(self):
        R = self.rows
        self.P = np.array([r["p"] for r in R], np.float32); self.S = np.array([r["s"] for r in R], np.float32)
        self.Rot = np.array([r["r"] for r in R], np.float32); self.C = np.array([r["c"] for r in R], np.float32)
        self.V = np.array([r["v"] for r in R], np.float32); self.D = np.array([r["d"] for r in R], np.float32)
        self.Wsp = np.array([r["w"] for r in R], np.float32); self.F = np.array([r["f"] for r in R], bool)
        self.G = np.array([r["g"] for r in R], np.float32); self.SP = np.array([r["sp"] for r in R], bool)
        self.GRP = np.array([r["grp"] for r in R], int)

    def pose(self, taus, accel=None):
        """taus: per-group tau dict {group: tau}. Returns instance array (N, 13)."""
        n = len(self.P); tau = np.array([taus.get(g, taus[0]) for g in self.GRP], np.float32)
        tau = np.where(self.F, tau, -1.0)
        P = self.P.copy(); Rt = self.Rot.copy(); S = self.S.copy()
        on = tau > 0
        te = np.where(on, np.minimum(tau, 10.0), 0); te = te - 0.7 * (1 - np.exp(-te / 0.7))  # gentle start
        acc = np.zeros(n, np.float32) if accel is None else accel
        lift = self.V * te + acc * te * te
        P[:, 1] += lift; P[:, 0] += self.D[:, 0] * te; P[:, 2] += self.D[:, 1] * te
        Rt += self.Wsp * te[:, None]
        fall = tau > 10
        if fall.any():
            tf = np.where(fall, tau - 10, 0)
            y10 = P[:, 1]; drop = 0.5 * 9.8 * tf * tf
            h = np.maximum(y10 - self.G, 0); tl = np.sqrt(2 * h / 9.8)
            landed = fall & (tf >= tl)
            y = np.where(landed, self.G, y10 - drop)
            tb = np.maximum(tf - tl, 0); bh = 0.06 * h * np.exp(-tb * 5) * np.abs(np.sin(tb * 11))
            y = np.where(landed, self.G + bh, y)
            P[:, 1] = np.where(fall, y, P[:, 1])
            P[:, 0] += np.where(fall, self.D[:, 0] * np.minimum(tf, tl), 0); P[:, 2] += np.where(fall, self.D[:, 1] * np.minimum(tf, tl), 0)
            Rt += np.where(fall, 1, 0)[:, None] * self.Wsp * 0.6 * np.minimum(tf, tl)[:, None]
            sk = np.where(landed & self.SP, np.clip(1 - (tf - tl) / 0.25, 0, 1), 1.0)
            S *= sk[:, None]
        E = np.full((n, 1), self.emit, np.float32)
        return np.concatenate([P, S, Rt, self.C, E], 1).astype(np.float32)


def base_cube():
    m = Mesh(); m.add(box(0, -0.5, 0, 1, 1, 1, (1, 1, 1))); return m


def base_blob():
    m = Mesh(); t = ico(0.5, 1, 0.08, 3); m.t.append(t); m.c.append(np.ones((len(t), 3), np.float32)); return m


def base_hat():
    m = Mesh(); m.add(cyl(0, 0, 0, 0.42, 0.06, (1, 1, 1), 10)); m.add(cyl(0, 0.06, 0, 0.26, 0.32, (1, 1, 1), 10))
    m.add(cyl(0, 0.08, 0, 0.27, 0.07, (0.15, 0.15, 0.18), 10)); return m


def base_bread():
    m = Mesh(); m.add(box(0, -0.18, 0, 0.9, 0.36, 0.45, (0.82, 0.52, 0.22)))
    for i in (-0.25, 0, 0.25): m.add(box(i, 0.17, 0, 0.08, 0.04, 0.38, (0.98, 0.85, 0.6)))
    return m


def base_crate():
    m = Mesh(); m.add(box(0, -0.5, 0, 1, 1, 1, (0.72, 0.50, 0.28)))
    for y in (-0.52, 0.42): m.add(box(0, y, 0, 1.04, 0.1, 1.04, (0.52, 0.34, 0.18)))
    return m


def base_barrel():
    m = Mesh(); m.add(cyl(0, -0.6, 0, 0.45, 1.2, (0.60, 0.38, 0.20), 10, (0.70, 0.48, 0.28)))
    for y in (-0.4, 0.3): m.add(cyl(0, y, 0, 0.47, 0.1, (0.3, 0.3, 0.32), 10))
    return m


def base_hand():
    m = Mesh(); m.add(box(0, -0.15, 0, 0.22, 1.0, 0.1, (1, 1, 1))); return m  # length 1 along +y from pivot (scaled)


def base_machine():
    m = Mesh()
    m.add(box(0, 0, 0, 3.4, 1.9, 2.2, (0.95, 0.95, 0.97)))
    m.add(box(0, 0.75, 1.12, 3.42, 0.35, 0.05, (0.15, 0.45, 0.95)))
    m.add(box(0, 0.75, -1.12, 3.42, 0.35, 0.05, (0.15, 0.45, 0.95)))
    for lx in (-1.2, 1.2):
        for lz in (-0.8, 0.8): m.add(box(lx, -0.3, lz, 0.18, 0.4, 0.18, (0.3, 0.3, 0.35)))
    m.add(cyl(0.6, 1.9, 0, 0.12, 1.0, (0.6, 0.6, 0.65), 8))
    dish = cone(0, 0, 0, 1.6, 0.9, (0.98, 0.98, 1.0), 12)[0]
    dish[..., 1] *= -1; dish[..., 1] += 0.9  # bowl opening up
    c, s = math.cos(0.6), math.sin(0.6); y, x = dish[..., 1].copy(), dish[..., 0].copy()
    dish[..., 0] = c * x - s * y; dish[..., 1] = s * x + c * y
    dish += np.array([0.6, 2.7, 0]); m.t.append(dish.astype(np.float32)); m.c.append(np.tile([[0.98, 0.98, 1.0]], (len(dish), 1)).astype(np.float32))
    m.add(box(1.0, 3.2, 0, 0.08, 1.2, 0.08, (0.3, 0.3, 0.35)))
    m.add(box(-1.0, 1.9, 0.6, 0.9, 0.5, 0.7, (0.25, 0.25, 0.3)))
    m.add(box(-1.0, 2.0, 0.96, 0.7, 0.3, 0.02, (0.2, 1.0, 0.6)))
    for lx in (-1.5, 1.5): m.add(box(lx, 1.9, -0.8, 0.2, 0.25, 0.2, (1.0, 0.2, 0.2)))
    return m


def build():
    S = Mesh()
    terrain(S)
    # roads, plaza
    G = (0.40, 0.40, 0.44)
    S.add(box(0, 0, 70, 8.5, 0.12, 300, G)); S.add(box(-55, 0, 0, 102, 0.12, 8.5, G)); S.add(box(25, 0, 0, 24, 0.12, 8.5, G))
    S.add(box(0, 0, -52, 8.5, 0.12, 50, G))
    for z in np.arange(-70, 220, 6):  # lane dashes
        if abs(z) > 16: S.add(box(0, 0.12, z, 0.25, 0.03, 2.4, (0.95, 0.95, 0.9)))
    S.add(cyl(0, 0, 0, 15, 0.16, (0.78, 0.72, 0.62), 20)); S.add(cyl(0, 0.16, 0, 11, 0.04, (0.86, 0.80, 0.70), 20))
    # clock tower
    S.add(box(0, 0, 0, 6, 22, 6, (0.90, 0.84, 0.70))); S.add(box(0, 22, 0, 7.2, 4.4, 7.2, (0.82, 0.74, 0.58)))
    S.add(box(0, 21.6, 0, 7.6, 0.5, 7.6, (0.6, 0.5, 0.4)))
    S.add(cone(0, 26.4, 0, 5.4, 8.5, (0.30, 0.40, 0.75), 4, math.pi / 4))
    S.add(box(0, 34.8, 0, 0.15, 2.2, 0.15, (0.9, 0.75, 0.2)))
    face = cyl(0, 0, 0, 2.5, 0.12, (0.99, 0.97, 0.9), 24, (0.99, 0.97, 0.9))[0]
    face = face[..., [0, 2, 1]]; face[..., 2] *= 1; face += CLOCK_C - np.array([0, 0, 0.06])
    S.t.append(face.astype(np.float32)); S.c.append(np.tile([[0.99, 0.97, 0.90]], (len(face), 1)).astype(np.float32))
    for i in range(12):
        a = 2 * math.pi * i / 12; L = 0.42 if i % 3 == 0 else 0.22
        S.add(box(CLOCK_C[0] + 2.05 * math.sin(a), CLOCK_C[1] + 2.05 * math.cos(a) - L / 2, CLOCK_C[2] + 0.1, 0.16, L, 0.05, (0.15, 0.12, 0.2)))
    ring = cyl(0, 0, 0, 2.75, 0.2, (0.55, 0.42, 0.25), 24)[0][..., [0, 2, 1]] + CLOCK_C - np.array([0, 0, 0.32])
    S.t.append(ring.astype(np.float32)); S.c.append(np.tile([[0.55, 0.42, 0.25]], (len(ring), 1)).astype(np.float32))
    for i, x in enumerate((-1.2, 1.2)):
        S.add(box(x, 2, 3.02, 1.4, 3.2 if i == 0 else 3.2, 0.1, (0.45, 0.28, 0.15)))
    # siren pole
    sx, _, sz = SIREN
    S.add(box(sx, 0, sz, 0.35, 10.2, 0.35, (0.55, 0.55, 0.6)))
    S.add(box(sx, 10.0, sz, 1.6, 0.3, 0.6, (0.5, 0.5, 0.55)))
    for d in (-1, 1):
        hc = cone(0, 0, 0, 0.55, 1.3, (0.85, 0.85, 0.88), 8)[0]
        hc = hc[..., [1, 0, 2]]; hc[..., 0] *= d; hc += np.array([sx + d * 0.2, 10.85, sz])
        S.t.append(hc.astype(np.float32)); S.c.append(np.tile([[0.85, 0.85, 0.88]], (len(hc), 1)).astype(np.float32))
    # houses along streets
    houses = []
    for z in np.arange(-62, 66, 10.5):
        if abs(z) < 17: continue
        for side in (-1, 1):
            houses.append((side * 14.5, z + rng.uniform(-1, 1), -side * math.pi / 2))
            if rng.random() < 0.85: houses.append((side * 27, z + rng.uniform(-2, 2), -side * math.pi / 2 + rng.choice([0, math.pi])))
    for x in np.arange(-92, -16, 10.5):
        for side in (-1, 1):
            houses.append((x + rng.uniform(-1, 1), side * 14.5, math.pi if side > 0 else 0))
    for x in (20, 30):
        houses.append((x, -14.5, 0))
    for (x, z, ry) in houses:
        if (-98 < x < -56 and 2 < z < 44): continue  # pasture
        house(S, x, z, ry)
    # bakery stall (in front of a house, west side of the main street)
    S.add(box(-7.8, 0, 12, 2.6, 1.0, 1.4, (0.62, 0.40, 0.22)))
    for i in range(6):
        S.add(box(-7.8, 2.7, 11.3 + i * 0.3 - 0.75, 3.0, 0.12, 0.3, (0.95, 0.25, 0.25) if i % 2 == 0 else (0.98, 0.98, 0.96)))
    for x in (-9.0, -6.6): S.add(box(x, 0, 12.6, 0.12, 2.7, 0.12, (0.4, 0.26, 0.14)))
    # rails along streets, people holding on
    people = []
    for side in (-1, 1):
        for (z0, z1) in ((-60, -16), (16, 62)):
            rail(S, side * 6.2, z0, side * 6.2, z1)
            for z in np.arange(z0 + 1.5, z1, rng.uniform(2.6, 3.4)):
                if rng.random() < (0.92 if side < 0 else 0.55): people.append((side * 6.95, z + rng.uniform(-0.3, 0.3), -side * math.pi / 2, (0, 0, side * 1.0)))
        rail(S, -60, side * 6.2, -17, side * 6.2)
        for x in np.arange(-58, -18, 3.2):
            if rng.random() < 0.45: people.append((x, side * 6.95, math.pi if side > 0 else 0, (1.0, 0, 0)))
    # plaza ring rail
    for i in range(16):
        a0, a1 = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
        if i in (0, 4, 8, 12, 15, 3, 7, 11): continue
        rail(S, 13 * math.sin(a0), 13 * math.cos(a0), 13 * math.sin(a1), 13 * math.cos(a1))
    rail(S, 31.5, 11.5, 35.5, 11.5)
    # cars (chained)
    for (x, z, ry) in ((2.2, 26, math.pi), (-2.2, 58, 0), (2.2, 48, math.pi), (-2.2, -30, 0), (2.2, -44, math.pi), (-30, 2.2, math.pi / 2),
                       (-46, -2.2, -math.pi / 2), (-74, 2.2, math.pi / 2), (-2.2, 90, 0), (2.2, 120, math.pi)):
        car(S, x, z, ry, SHIRTS[rng.integers(len(SHIRTS))])
    # pasture with cows
    fence(S, -97, 4, -58, 4); fence(S, -58, 4, -58, 43); fence(S, -58, 43, -97, 43); fence(S, -97, 43, -97, 4)
    cows = [(-70, 22, 0.6), (-76, 14, 2.2), (-84, 28, -0.8), (-66, 34, 3.6), (-90, 12, 1.2), (-79, 37, 0.1), (-89, 22, 2.8), (-64, 13, -1.6)]
    for (x, z, ry) in cows: cow(S, x, z, ry)
    S.add(box(-60.5, 0, 8, 2.2, 1.6, 2.2, (0.95, 0.85, 0.35)))  # hay
    # trees: town, farm borders, forests on hills
    town_trees = []
    for _ in range(70):
        x, z = rng.uniform(-100, 50), rng.uniform(-75, 75)
        if abs(x) < 11 or abs(z) < 11 or np.hypot(x, z) < 18 or np.hypot(x - LAKE[0], z - LAKE[1]) < LAKE[2] + 3: continue
        if (-98 < x < -56 and 2 < z < 44) or (28 < x < 50 and 6 < z < 32): continue
        if min(abs(abs(x) - 14.5), abs(abs(x) - 27)) < 5 and abs(z) > 14: continue
        tree(S, x, z, 0, rng.uniform(0.9, 1.3), "round"); town_trees.append((x, z))
    for _ in range(1400):
        x, z = rng.uniform(-290, 290), rng.uniform(-290, 290)
        y = float(height(np.array(x), np.array(z)))
        db = max(abs(x) - 115, -95 - z, z - 230)
        if db < 4 or y > 46 or (28 < x < 50 and 6 < z < 32): continue
        tree(S, x, z, y - 0.3, rng.uniform(1.1, 1.9))
    for _ in range(90):  # lake shore + farm edges
        a = rng.uniform(0, 2 * math.pi); r = LAKE[2] + rng.uniform(5, 18)
        x, z = LAKE[0] + r * math.cos(a), LAKE[1] + r * math.sin(a)
        if abs(z) < 6 or np.hypot(x - MACHINE[0], z - MACHINE[2]) < 9 or (28 < x < 50 and 6 < z < 32): continue
        tree(S, x, z, float(height(np.array(x), np.array(z))) - 0.2, rng.uniform(1.0, 1.5))
    # clouds
    for _ in range(26):
        cx, cy, cz = rng.uniform(-260, 260), rng.uniform(80, 120), rng.uniform(-300, 120)
        for k in range(rng.integers(3, 6)):
            t = ico(rng.uniform(7, 14), 1, 0.12, int(rng.integers(1e6))) * np.array([1.6, 0.6, 1.1]) + np.array([cx + rng.uniform(-14, 14), cy + rng.uniform(-2, 3), cz + rng.uniform(-6, 6)])
            S.t.append(t.astype(np.float32)); S.c.append(np.tile([[1.25, 1.25, 1.28]], (len(t), 1)).astype(np.float32))

    # ---- dynamic
    D = {}
    crate = Dyn(base_crate()); barrel = Dyn(base_barrel()); cube = Dyn(base_cube()); blob = Dyn(base_blob(), emit=0.12)
    hat = Dyn(base_hat()); bread = Dyn(base_bread())
    def fl(lo, hi): return float(rng.uniform(lo, hi))
    def spin(a): return tuple(rng.uniform(-a, a, 3))
    def drift(a): return tuple(rng.uniform(-a, a, 2))
    crowd = []
    for i, (x, z, ry, u) in enumerate(people):
        look = dict(skin=SKIN[rng.integers(3)], shirt=SHIRTS[rng.integers(len(SHIRTS))], stripe=None, pants=PANTS[rng.integers(len(PANTS))],
                    shoes=(0.15, 0.15, 0.18), hair=HAIRS[rng.integers(len(HAIRS))], style=["short", "bob", "short"][rng.integers(3)], hat=None, blush=False)
        sc = float(rng.uniform(0.82, 1.0)); top = 2.36 * sc
        if rng.random() < 0.5:
            look["hat"] = ROOFS[rng.integers(len(ROOFS))]; hat.add((x, top, z), (1, 1, 1), (0, fl(0, 6), 0), look["hat"], fl(1.0, 2.4), drift(0.35), spin(1.2))
            hat_i = len(hat.rows) - 1
        else:
            hat_i = -1
        crowd.append(dict(stand=(x, z), yaw=ry, u=u, look=look, s=sc, hat=hat_i, delay=fl(0, 0.9), L=fl(3, 9) * (1 if rng.random() < 0.5 else -1),
                          speed=fl(1.1, 1.6), ph=fl(0, 6.28), seed=fl(0, 6.28)))
    homework = Dyn(base_cube())
    for k in range(7):
        homework.add((-8.2 + fl(-0.3, 0.3), 2.8 + fl(0, 0.3), 20 + fl(-0.3, 0.3)), (0.7, 0.03, 0.9), (fl(-0.3, 0.3), fl(0, 3), 0), (1.0, 1.0, 0.98), fl(0.9, 1.8), (fl(0.6, 1.4), fl(0.4, 1.2)), (fl(-3, 3), fl(-2, 2), fl(-3, 3)), ground=0.02, group=4)
    for i in range(22):
        bread.add((-7.8 + fl(-1.0, 1.0), 1.18, 12 + fl(-0.5, 0.5)), (1, 1, 1), (0, fl(0, 3), 0), (1, 1, 1), fl(0.9, 2.2), drift(0.4), spin(1.5), ground=1.18)
    spots = [(-10.5, 10.4), (-9.5, 16.2), (9.8, 20), (9.5, -22), (-10, -30), (10, 33), (-10.2, 44), (8.5, 12), (-24, 9.8), (-40, -9.8), (24, 10.2), (20, -10)]
    for (x, z) in spots:
        for k in range(rng.integers(3, 6)):
            s = fl(0.8, 1.2)
            crate.add((x + fl(-1, 1), s / 2 + (k // 3) * s, z + fl(-1, 1)), (s, s, s), (0, fl(0, 1.5), 0), (1, 1, 1), fl(0.6, 2.0), drift(0.4), spin(0.8), ground=s / 2)
        for k in range(rng.integers(1, 3)):
            barrel.add((x + fl(-1.5, 1.5), 0.6, z + fl(-1.5, 1.5)), (1, 1, 1), (0, 0, 0), (1, 1, 1), fl(0.6, 1.8), drift(0.4), spin(0.7), ground=0.6)
    for _ in range(120):  # balls, boxes, buckets, apples etc. as bright cubes
        x, z = fl(-60, 40), fl(-60, 60)
        if abs(x) < 3.5 and abs(z) > 14: x += 6
        s = fl(0.35, 0.8)
        cube.add((x, s / 2, z), (s, s, s), (0, fl(0, 3), 0), SHIRTS[rng.integers(len(SHIRTS))], fl(0.7, 2.6), drift(0.5), spin(1.6), ground=s / 2)
    for (x, z) in town_trees[:40]:  # leaves
        for k in range(5):
            s = fl(0.25, 0.45)
            cube.add((x + fl(-1.5, 1.5), fl(2.5, 4.5), z + fl(-1.5, 1.5)), (s, s * 0.3, s), (0, fl(0, 3), 0), (0.30, 0.70, 0.20), fl(0.8, 2.2), drift(0.6), spin(2.0), ground=0.1)
    for _ in range(90):  # water
        a = rng.uniform(0, 2 * math.pi); r = LAKE[2] * math.sqrt(rng.random()) * 0.9
        s = fl(0.7, 2.4)
        blob.add((LAKE[0] + r * math.cos(a), WATER_Y, LAKE[1] + r * math.sin(a)), (s, s * fl(0.8, 1.2), s), (0, 0, 0), (0.45, 0.78, 1.0), fl(0.8, 3.2), drift(0.3), spin(0.8), ground=WATER_Y, splash=True)
    machine = Dyn(base_machine())
    machine.add(tuple(MACHINE), (1, 1, 1), (0, 0.4, 0), (1, 1, 1), 2.6, (-0.4, -1.2), (0.25, 0.15, 0.35), group=1)
    hands = Dyn(base_hand()); hands.add(tuple(CLOCK_C + np.array([0, 0, 0.18])), (1, 1.35, 1), (0, 0, 0), (0.12, 0.10, 0.18), 0, floats=False, group=2)
    hands.add(tuple(CLOCK_C + np.array([0, 0, 0.24])), (0.8, 2.0, 1), (0, 0, 0), (0.12, 0.10, 0.18), 0, floats=False, group=2)
    light = Dyn(base_blob(), emit=0.0); light.add(tuple(SIREN), (0.9, 0.9, 0.9), (0, 0, 0), (0.9, 0.08, 0.06), 0, floats=False, group=3)
    for k, d in dict(crate=crate, barrel=barrel, cube=cube, blob=blob, hat=hat, bread=bread, machine=machine, hands=hands, light=light, homework=homework).items():
        d.finalize(); D[k] = d
    return S, lake_mesh(), D, crowd
