"""Surface textures, all computed from noise. No photos, no scans, no downloads.

Each texture is an n x n x 7 array that tiles: red, green, blue, height, roughness factor, tint, metal.
tint = 1 takes the material's own colour; tint = 0 keeps the texture's colour (rust, moss, dirt)."""

import numpy as np, cv2
from numba import njit, prange
from scipy.ndimage import gaussian_filter, distance_transform_edt


@njit(parallel=True, cache=True)
def _tile(n, f, seed, o):
    """Fractal noise that wraps around at the edges."""
    out = np.zeros((n, n), np.float32)
    for j in prange(n):
        for i in range(n):
            s = a = 0.0
            k, w = f, 1.0
            for q in range(o):
                x, y = i * k / n, j * k / n
                X, Y = int(x), int(y)
                u, v = x - X, y - Y
                u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
                h = np.zeros(4)
                for c in range(4):
                    z = ((X + (c & 1)) % k * 374761393 + (Y + (c >> 1)) % k * 668265263 + (seed + q * 17) * 1274126177) & 0xFFFFFFFF
                    z = ((z ^ (z >> 13)) * 1274126177) & 0xFFFFFFFF
                    h[c] = ((z ^ (z >> 16)) & 0xFFFFFF) / 16777215.0
                s += w * ((h[0] * (1 - u) + h[1] * u) * (1 - v) + (h[2] * (1 - u) + h[3] * u) * v)
                a += w
                w *= 0.55
                k *= 2
            out[j, i] = s / a
    return out


class T:
    def __init__(s, n, seed):
        s.n, s.seed, s.k = n, seed, 0
        s.Y, s.X = np.mgrid[0:n, 0:n].astype(np.float32) / n
        s.rg = np.random.default_rng(seed)

    def nz(s, f, o=5):
        s.k += 1
        return _tile(s.n, f, s.seed * 31 + s.k, o)

    def step(s, a, lo, hi):
        t = np.clip((a - lo) / (hi - lo), 0, 1)
        return t * t * (3 - 2 * t)

    def soft(s, a, px):
        return gaussian_filter(a, px * s.n / 512, mode="wrap")

    def out(s, rgb, h, rough=1.0, tint=1.0, metal=0.0):
        o = np.empty((s.n, s.n, 7), np.float32)
        o[..., :3] = rgb if np.ndim(rgb) == 3 else np.broadcast_to(np.asarray(rgb, np.float32)[..., None] if np.ndim(rgb) == 2 else rgb, (s.n, s.n, 3))
        o[..., 3], o[..., 4], o[..., 5], o[..., 6] = h, rough, tint, metal
        return o

    def cells(s, m, jit=0.9):
        """Distance to the nearest and second-nearest random point, wrapping."""
        p = (np.stack(np.meshgrid(np.arange(m), np.arange(m)), -1).reshape(-1, 2) + 0.5 + s.rg.uniform(-0.5, 0.5, (m * m, 2)) * jit) / m
        from scipy.spatial import cKDTree

        d, i = cKDTree(p % 1, boxsize=1).query(np.stack([s.X, s.Y], -1).reshape(-1, 2), k=2)
        return d[:, 0].reshape(s.n, s.n) * m, d[:, 1].reshape(s.n, s.n) * m, i[:, 0].reshape(s.n, s.n)


def lay(a, b, m):
    return a * (1 - m[..., None]) + np.asarray(b, np.float32) * m[..., None]


RUST = np.array([0.235, 0.092, 0.040], np.float32)


def concrete(t):
    a, b, g = t.nz(3), t.nz(9), t.nz(60, 3)
    pit = t.step(t.nz(40, 2), 0.74, 0.80)
    cr = 1 - t.step(np.abs(t.nz(4, 6) - 0.5), 0.0, 0.010)
    cr *= t.step(t.nz(3, 2), 0.50, 0.62)
    stain = t.step(t.nz(2, 6), 0.48, 0.72)
    v = 0.72 + 0.35 * a + 0.22 * (b - 0.5) + 0.16 * (g - 0.5)
    rgb = lay(np.repeat(v[..., None], 3, 2), np.array([0.52, 0.47, 0.40]), stain * 0.45)
    rgb = rgb * (1 - 0.5 * pit - 0.65 * cr)[..., None]
    return t.out(rgb, 0.5 * b + 0.12 * g - 0.5 * pit - 0.8 * cr, 0.9 + 0.25 * b - 0.25 * stain)


def plaster(t):
    a, b, g = t.nz(3), t.nz(8), t.nz(50, 3)
    gone = t.step(t.nz(3, 7), 0.575, 0.595)
    rim = np.clip(t.soft(gone, 2.5) - gone, 0, 1)
    brick = bricks(t)
    v = (0.80 + 0.28 * (a - 0.5) + 0.2 * (b - 0.5) + 0.08 * (g - 0.5))[..., None] * np.ones(3)
    v = lay(v, [0.42, 0.34, 0.24], 0.5 * t.step(t.nz(2, 6), 0.52, 0.75))
    o = t.out(v * (1 - 0.55 * rim)[..., None], 0.9 + 0.12 * b + 0.05 * g)
    m = gone[..., None]
    brick[..., :3] *= np.array([0.42, 0.17, 0.10])
    brick[..., 5] = 0
    brick[..., 3] *= 0.5
    return o * (1 - m) + brick * m


def bricks(t, rows=12, cols=5):
    y = t.Y * rows
    r = np.floor(y)
    x = t.X * cols + 0.5 * (r % 2)
    wob = (t.nz(20, 3) - 0.5) * 0.10
    u, v = np.abs(x % 1 - 0.5), np.abs(y % 1 - 0.5)
    e = np.minimum((0.5 - u) * 2.3, 0.5 - v) + wob
    m = t.step(e, 0.06, 0.13)
    i = (np.floor(x) % cols + r * 37).astype(int)
    tone = np.random.default_rng(t.seed).uniform(0.70, 1.22, 2000)[i % 2000]
    g, b = t.nz(40, 4), t.nz(8)
    face = tone * (0.80 + 0.45 * (b - 0.5) + 0.35 * (g - 0.5))
    rgb = np.repeat(face[..., None], 3, 2) * np.array([1.0, 0.95, 0.92])
    rgb = lay(np.array([0.34, 0.32, 0.29]) * (0.8 + 0.4 * g)[..., None], rgb, m)
    return t.out(rgb, m * (0.8 + 0.25 * b + 0.1 * g), 1.0, m)


def paint(t):
    """Painted metal: chips and rust where water sits, runs below them."""
    a, b, g = t.nz(4), t.nz(10), t.nz(70, 3)
    q = t.nz(5, 7)
    chip = t.step(q, 0.625, 0.640)
    edge = np.clip(t.soft(chip, 3) * 1.6 - chip * 0.2, 0, 1)
    run = chip.copy()
    k = max(1, t.n // 512)
    for _ in range(70):
        run = np.maximum(run, np.roll(run, k, 0) * 0.965)
    run = t.soft(run, 1.5) * t.step(t.nz(24, 2), 0.30, 0.6)
    rust = RUST * (0.45 + 1.3 * t.nz(30, 4))[..., None]
    v = (0.90 + 0.28 * (a - 0.5) + 0.08 * (g - 0.5))[..., None] * np.ones(3)
    rgb = lay(lay(v, RUST * 1.2, 0.55 * run), rust, chip)
    rgb *= (1 - 0.30 * edge * (1 - chip))[..., None]
    return t.out(rgb, 0.6 - 0.35 * chip + 0.10 * chip * g + 0.03 * b, 1 + 1.3 * chip + 0.3 * run + 0.35 * (b - 0.5), (1 - chip) * (1 - 0.55 * run))


def rust(t):
    a, b, g = t.nz(4, 6), t.nz(16), t.nz(80, 3)
    rgb = lay(np.array([0.20, 0.072, 0.030]) * np.ones((t.n, t.n, 1)), [0.33, 0.145, 0.060], t.step(a, 0.38, 0.66)) * (0.65 + 0.7 * g)[..., None]
    bare = t.step(t.nz(6, 6), 0.66, 0.72)
    return t.out(lay(rgb, [0.22, 0.215, 0.21], bare * 0.8), 0.4 * a + 0.35 * b + 0.2 * g - 0.3 * bare, 1.1 - 0.5 * bare, 0.0, 0.5 * bare)


def metal(t):
    """Worn bare metal: fine brushed lines, scratches, grime."""
    a, g = t.nz(5, 6), t.nz(90, 2)
    br = gaussian_filter(t.rg.normal(0, 1, (t.n, t.n)), (0.5, t.n / 24), mode="wrap")
    br /= br.std()
    sc = np.zeros((t.n, t.n), np.uint8)
    for _ in range(60):
        p, w = t.rg.integers(0, t.n, 2), t.rg.normal(0, t.n / 9, 2)
        cv2.line(sc, tuple(int(c) for c in p), tuple(int(c) for c in p + w), int(t.rg.integers(60, 255)), 1, cv2.LINE_AA)
    sc = sc / 255.0
    dirt = t.step(a, 0.50, 0.75)
    v = (0.88 + 0.06 * br + 0.2 * sc)[..., None] * np.ones(3)
    return t.out(lay(v, [0.30, 0.22, 0.15], 0.7 * dirt), 0.04 * br - 0.3 * sc + 0.1 * dirt, 0.85 + 1.0 * dirt + 0.15 * (g - 0.5), 1 - 0.3 * dirt)


def wood(t, boards=5):
    y = t.Y * boards
    i = np.floor(y).astype(int)
    off = t.rg.uniform(0, 1, boards)[i]
    warp = t.nz(4, 4)
    grain = gaussian_filter(t.rg.normal(0, 1, (t.n, t.n)), (0.8 * t.n / 512, 26 * t.n / 512), mode="wrap")
    grain /= grain.std()
    ring = 0.5 + 0.5 * np.sin((y * 5 + 3.5 * warp + off * 9) * 6.28 + 0.4 * np.sin(t.X * 6.28 * 2))
    e = np.minimum(y % 1, 1 - y % 1)
    gap = 1 - t.step(e, 0.012, 0.040)
    joint = np.abs((t.X + off) % 1 - 0.5) < 1.6 / t.n
    gap = np.maximum(gap, joint * 1.0)
    tone = t.rg.uniform(0.72, 1.18, boards)[i]
    nail = np.hypot(((t.X + off) % 1 - 0.52) * boards, (y % 1 - 0.5)) < 0.035
    v = tone * (0.84 + 0.13 * grain * 0.6 + 0.16 * (ring - 0.5) + 0.3 * (warp - 0.5))
    grey = t.step(t.nz(3, 5), 0.45, 0.75)[..., None] * 0.45
    rgb = v[..., None] * np.array([1.0, 0.96, 0.92])
    rgb = rgb * (1 - grey) + rgb.mean(-1, keepdims=True) * np.array([0.92, 0.95, 1.0]) * grey
    return t.out(rgb * (1 - 0.85 * gap - 0.6 * nail * (1 - gap))[..., None], 0.7 + 0.05 * grain + 0.06 * ring - 0.7 * gap, 1 + 0.12 * grain)


def asphalt(t):
    d1, d2, i = t.cells(64)
    st = np.clip(1 - d1 * 1.5, 0, 1)
    tone = np.random.default_rng(t.seed).uniform(0.5, 1.5, 64 * 64)[i]
    a = t.nz(3, 6)
    cr = (1 - t.step(np.abs(t.nz(3, 6) - 0.5), 0.0, 0.012)) * t.step(t.nz(2, 2), 0.45, 0.6)
    wet = t.step(a, 0.52, 0.66)
    v = (0.60 + 0.5 * st * tone + 0.35 * (a - 0.5)) * (1 - 0.55 * cr) * (1 - 0.45 * wet)
    return t.out(v[..., None] * np.array([1.0, 0.99, 0.97]), 0.55 * st * (1 - wet) - 0.7 * cr, 1.0 - 0.88 * wet)


def flagstone(t):
    d1, d2, i = t.cells(5, 0.75)
    g = t.nz(40, 4)
    b = t.nz(7)
    m = t.step(d2 - d1 + (t.nz(26, 3) - 0.5) * 0.10, 0.05, 0.14)
    tone = np.random.default_rng(t.seed).uniform(0.72, 1.18, 25)[i]
    v = tone * (0.86 + 0.5 * (b - 0.5) + 0.25 * (g - 0.5))
    rgb = lay(np.array([0.10, 0.11, 0.055]) * (0.5 + g)[..., None], v[..., None] * np.ones(3), m)
    return t.out(rgb, m * (0.8 + 0.3 * b) + 0.10 * g, 1.0 - 0.15 * m, m)


def dirt(t):
    a, b, g = t.nz(4, 6), t.nz(18, 5), t.nz(90, 2)
    d1, _, i = t.cells(22)
    keep = np.random.default_rng(t.seed).random(22 * 22)[i] < 0.30
    st = np.clip(1 - (d1 * 2.3) ** 2, 0, 1) * keep
    v = 0.62 + 0.6 * (a - 0.5) + 0.5 * (b - 0.5) + 0.2 * g
    rgb = v[..., None] * np.array([1.05, 1.0, 0.93])
    rgb = lay(rgb, np.array([0.95, 0.95, 0.98]), t.step(st, 0.05, 0.3) * 0.5)
    return t.out(rgb, 0.5 * b + 0.15 * g + 0.5 * st, 1.0 - 0.2 * t.step(a, 0.55, 0.7))


def grass(t):
    """Short turf: thousands of blade strokes over soil."""
    im = np.zeros((t.n, t.n, 3), np.float32) + np.array([0.20, 0.17, 0.10])
    h = np.zeros((t.n, t.n), np.float32)
    patch = t.nz(4, 5)
    k = t.n / 512
    for q in range(int(15000)):
        x, y = t.rg.uniform(0, t.n, 2)
        L, a = t.rg.uniform(6, 15) * k, t.rg.normal(-np.pi / 2, 0.7)
        z = patch[int(y), int(x)]
        c = np.array([0.75, 1.0, 0.55]) * t.rg.uniform(0.45, 1.35) * (0.7 + 0.6 * z)
        if t.rg.random() < 0.18 + 0.3 * (z < 0.42):
            c = np.array([1.35, 1.1, 0.62]) * t.rg.uniform(0.6, 1.2)
        for dx in (0, -t.n) if x > t.n - 20 * k else (0, t.n) if x < 20 * k else (0,):
            for dy in (0, t.n) if y < 20 * k else (0,):
                p0, p1 = (int((x + dx) * 8), int((y + dy) * 8)), (int((x + dx + np.cos(a) * L) * 8), int((y + dy + np.sin(a) * L) * 8))
                w = max(1, int(round(1.4 * k)))
                cv2.line(im, p0, p1, tuple(float(u) for u in c), w, cv2.LINE_AA, 3)
                cv2.line(h, p0, p1, float(0.3 + 0.7 * q / 15000), w, cv2.LINE_AA, 3)
    return t.out(im, h * 0.8, 1.0)


def rock(t):
    a, b, g = t.nz(3, 7), t.nz(10, 6), t.nz(60, 3)
    rid = 1 - np.abs(t.nz(5, 7) * 2 - 1)
    lay_ = 0.5 + 0.5 * np.sin((t.Y * 9 + 1.6 * a) * 6.28)
    v = 0.60 + 0.5 * (a - 0.5) + 0.4 * (b - 0.5) + 0.12 * lay_ + 0.3 * rid * 0.5 + 0.15 * (g - 0.5)
    rgb = lay(v[..., None] * np.ones(3), np.array([0.78, 0.68, 0.48]), 0.45 * t.step(t.nz(3, 5), 0.52, 0.70))
    return t.out(rgb * (0.72 + 0.28 * t.step(rid, 0.3, 0.9))[..., None], 0.9 * rid + 0.5 * b + 0.12 * lay_ + 0.1 * g, 1.0)


def tiles(t, m=6):
    """Glazed wall tiles: grout, slight tilt, chips, grime in the joints."""
    x, y = t.X * m, t.Y * m
    e = np.minimum(0.5 - np.abs(x % 1 - 0.5), 0.5 - np.abs(y % 1 - 0.5))
    q = t.step(e, 0.025, 0.050)
    i = (np.floor(x) + np.floor(y) * m).astype(int)
    r = np.random.default_rng(t.seed)
    tone, lost = r.uniform(0.88, 1.06, m * m)[i], (r.random(m * m) < 0.05)[i]
    tilt = (r.normal(0, 1, m * m)[i] * (x % 1) + r.normal(0, 1, m * m)[i] * (y % 1)) * 0.10
    g = t.nz(30, 4)
    grime = t.step(t.nz(3, 6), 0.48, 0.78)
    near = 1 - t.step(e, 0.03, 0.16)
    rgb = tone[..., None] * np.ones(3) * (1 - 0.18 * near * grime)[..., None]
    rgb = lay(rgb, [0.34, 0.27, 0.16], 0.55 * grime * (0.35 + 0.65 * near))
    on = q * ~lost
    rgb = lay(np.array([0.30, 0.28, 0.25]) * (0.7 + 0.6 * g)[..., None], rgb, on)
    return t.out(rgb, on * (0.8 + tilt) + 0.08 * (1 - on) * g, np.where(on > 0.5, 1 + 1.6 * grime, 3.0), on)


def cloth(t):
    f = 64
    w = 0.5 + 0.25 * np.sin(t.X * f * 6.283) * np.sign(np.sin(t.Y * f * 3.1416)) + 0.25 * np.sin(t.Y * f * 6.283) * np.sign(np.sin(t.X * f * 3.1416))
    a = t.nz(4, 6)
    return t.out((0.72 + 0.25 * w + 0.35 * (a - 0.5))[..., None] * np.ones(3), 0.25 * w + 0.5 * a, 1.0)


def bark(t):
    w = t.nz(6, 5)
    d1, d2, i = t.cells(9)
    r = 1 - np.abs(np.sin((t.X * 11 + 1.8 * w + 0.5 * np.sin(t.Y * 6.283 * 3)) * 3.1416))
    c = 1 - np.abs(t.nz(8, 5) * 2 - 1)
    h = (1 - r**2) * 0.8 + 0.35 * c
    v = 0.35 + 0.75 * h + 0.25 * (t.nz(40, 3) - 0.5)
    m = t.step(t.nz(3, 6), 0.55, 0.68)[..., None] * 0.55
    rgb = v[..., None] * np.array([1.0, 0.95, 0.9])
    return t.out(rgb * (1 - m) + np.array([0.55, 0.80, 0.30]) * v[..., None] * m, h, 1.0)


def wear(t):
    """Light use: faint mottling and dust. Given to materials that name no texture of their own."""
    a, b, g = t.nz(4, 6), t.nz(14, 5), t.nz(80, 2)
    v = 0.90 + 0.30 * (a - 0.5) + 0.14 * (b - 0.5) + 0.05 * (g - 0.5)
    return t.out(v[..., None] * np.ones(3), 0.10 * b + 0.05 * g, 0.9 + 0.5 * t.step(a, 0.4, 0.75))


ALL = dict(concrete=concrete, plaster=plaster, brick=bricks, paint=paint, rust=rust, metal=metal, wood=wood, asphalt=asphalt, flagstone=flagstone, dirt=dirt, grass=grass, rock=rock, tiles=tiles, cloth=cloth, bark=bark, wear=wear)
NAMES = list(ALL)


def make(name, n=512, seed=1):
    """One texture at n x n. Small sizes are made large and shrunk, the way old games did it."""
    if name not in ALL:
        raise SystemExit(f"no texture '{name}'. There is: {', '.join(NAMES)}")
    big = max(n, 512)
    a = np.asarray(ALL[name](T(big, seed + NAMES.index(name) * 7)), np.float32)
    a[..., :3] = np.maximum(a[..., :3], 0.01)
    return a if big == n else np.dstack([cv2.resize(a[..., k], (n, n), interpolation=cv2.INTER_AREA) for k in range(7)])


def pixel_tile(name, n, seed=1, steps=7):
    """A texture redrawn as pixel art: n pixels square, a few flat steps of light and dark, crisp bumps."""
    from ..look import to_lab, to_rgb

    b = make(name, 512, seed)
    m = max(8, n)
    a = np.dstack([cv2.resize(b[..., k], (m, m), interpolation=cv2.INTER_AREA) for k in range(7)])
    c = np.clip(a[..., :3], 0, 1)
    lab = to_lab(np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - 0.055))
    L = lab[..., 0]
    lo, hi = np.percentile(L, (2, 98))
    t = np.clip((L - lo) / max(1e-3, hi - lo), 0, 1)
    t = np.round(t * (steps - 1)) / (steps - 1)
    span = max(hi - lo, 0.16)
    lab[..., 0] = np.clip((lo + hi) / 2 + (t - 0.5) * span * 1.15, 0.03, 1)
    lab[..., 2] += (t - 0.5) * 0.022
    c = to_rgb(lab)
    a[..., :3] = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    for k in (5, 6):
        a[..., k] = (a[..., k] > 0.5) * 1.0
    a[..., 3] = np.round(a[..., 3] * 5) / 5
    return a.astype(np.float32)


def clay(t, fine=1.0):
    """Modelling clay: thumbprints with real ridges, soft dents, nail nicks and tool drags."""
    n = t.n
    a, b = t.nz(3, 4), t.nz(9, 4)
    h = 0.55 * a + 0.22 * b
    ridge, cover = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    for k in range(26):
        cx, cy, r, q = *t.rg.uniform(0, 1, 2), t.rg.uniform(0.055, 0.095), t.rg.uniform(0, np.pi)
        X, Y = (t.X - cx + 0.5) % 1 - 0.5, (t.Y - cy + 0.5) % 1 - 0.5
        u, v = (X * np.cos(q) + Y * np.sin(q)) / r, (-X * np.sin(q) + Y * np.cos(q)) / (r * 1.45)
        d = np.hypot(u, v)
        m = np.clip((1 - d) * 3, 0, 1)
        # loops: rings low down that open into arches near the tip
        z = np.hypot(u * 1.05, v * 0.8 + 0.25 * np.cos(u * 2)) + 0.10 * np.sin(3 * v + k) + 0.05 * np.sin(5 * u)
        w = 0.5 + 0.5 * np.sin(z * t.rg.uniform(40, 48))
        new = m > cover
        ridge = np.where(new, w * m, ridge * (1 - m))
        cover = np.maximum(cover, m)
        h = h - 0.20 * m * (1 - d**2) * (0.6 + 0.4 * t.rg.random())
    h = h + 0.085 * ridge * t.step(t.nz(5, 3), 0.30, 0.60) * fine
    nick = np.zeros((n, n), np.float32)
    for k in range(16):
        x, y = t.rg.integers(0, n, 2)
        cv2.ellipse(nick, (int(x), int(y)), (int(n * 0.020), int(n * 0.006)), t.rg.uniform(0, 180), 200, 340, 1.0, max(1, n // 340), cv2.LINE_AA)
    drag = gaussian_filter(t.rg.normal(0, 1, (n, n)), (0.8 * n / 512, n / 14), mode="wrap")
    drag = drag / drag.std() * t.step(t.nz(3, 3), 0.56, 0.72)
    h = h - 0.16 * t.soft(nick, 0.8) + 0.018 * drag
    speck = t.step(t.nz(120, 1), 0.93, 0.97)
    v = 0.95 + 0.14 * (a - 0.5) + 0.12 * (b - 0.5) + 0.20 * (ridge - 0.4) * cover * fine - 0.30 * nick
    return t.out(lay(v[..., None] * np.ones(3), np.array([0.75, 0.72, 0.68]), speck * 0.35), h, 1.05 - 0.28 * cover + 0.25 * (b - 0.5), 1.0)


def clay_pro(t):
    """Clay that has been handled for weeks: the same prints plus marbled colour, trapped fluff and a greasy sheen."""
    o = clay(t, 1.15)
    w1, w2 = t.nz(3, 5), t.nz(4, 5)
    m = 0.5 + 0.5 * np.sin((t.X * 2 + 2.6 * w1 + 1.2 * w2) * 6.283 * 2)
    streak = t.step(m, 0.72, 0.98) * t.step(t.nz(2, 4), 0.45, 0.62)
    o[..., :3] *= (1 + 0.24 * (w2 - 0.5) - 0.34 * streak)[..., None] * np.array([1.0, 0.99, 0.97])
    pale = t.step(1 - m, 0.80, 0.99) * t.step(t.nz(2, 4), 0.42, 0.60)
    o[..., :3] = lay(o[..., :3], [1.10, 1.06, 1.0], pale * 0.32)
    o[..., 5] = 1 - 0.11 * pale
    fl = np.zeros((t.n, t.n), np.float32)
    for k in range(26):
        p = t.rg.uniform(0, t.n, 2)
        q = np.cumsum(t.rg.normal(0, 1, (9, 2)) * t.n * 0.0035 + t.rg.normal(0, 1, 2) * t.n * 0.003, 0) + p
        cv2.polylines(fl, [np.round(q * 8).astype(np.int32)], False, float(t.rg.uniform(0.3, 0.9)), 1, cv2.LINE_AA, 3)
    o[..., :3] = lay(o[..., :3], [0.9, 0.88, 0.85], fl * 0.45)
    o[..., 3] += 0.05 * fl
    o[..., 4] *= 0.80 + 0.55 * t.nz(6, 4)
    return o


ALL.update(clay=clay, clay_pro=clay_pro)
NAMES += ["clay", "clay_pro"]
