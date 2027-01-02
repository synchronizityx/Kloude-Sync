"""Hard-surface kit: panelled hulls, consoles, readouts, crates, a detailed provisional ship and beacon.
Placeholder design work for concept images, not canon."""
import numpy as np
from .scene import nz, rot
from .props import ball


def metals(s, hull=(0.40, 0.41, 0.41), hull2=(0.60, 0.60, 0.57), accent=(0.72, 0.24, 0.05)):
    s.mat("hull", hull, hull2, rough=0.46, f0=0.05, scale=1.1, bump=0.025, contrast=2.6)
    s.mat("hullb", tuple(0.62 * v for v in hull), tuple(0.70 * v for v in hull2), rough=0.42, f0=0.05, scale=1.6, bump=0.03, contrast=2.6)
    s.mat("steel", (0.15, 0.16, 0.17), (0.28, 0.28, 0.28), rough=0.40, f0=0.06, scale=2.2, bump=0.03, contrast=2.4)
    s.mat("dark", (0.030, 0.032, 0.036), (0.07, 0.07, 0.075), rough=0.55, scale=3)
    s.mat("chrome", (0.46, 0.45, 0.43), rough=0.30, metal=1, scale=6, bump=0.04)
    s.mat("copper", (0.52, 0.26, 0.13), rough=0.36, metal=1, scale=6, bump=0.04)
    s.mat("accent", accent, tuple(min(1, 1.25 * v) for v in accent), rough=0.5, scale=2.5, contrast=2.2)
    s.mat("rust", (0.24, 0.10, 0.05), (0.36, 0.19, 0.10), rough=0.75, scale=3, bump=0.06)
    s.mat("glass", (0.012, 0.018, 0.024), rough=0.07, f0=0.07)


def lights(s, amber=(26, 13, 4), cyan=(3.2, 13, 14), engine=(70, 120, 170)):
    s.mat("amber", (0, 0, 0), e=amber)
    s.mat("cyan", (0, 0, 0), e=cyan)
    s.mat("engine", (0, 0, 0), e=engine)
    s.mat("red", (0, 0, 0), e=(26, 2.6, 1.0))
    s.mat("green", (0, 0, 0), e=(3, 15, 5))
    s.mat("white", (0, 0, 0), e=(24, 22, 18))


def panels(s, P, rg, mats=("hull", "hull", "hullb"), base="dark", mn=0.5, th=0.05, gap=0.018, detail=0.35, depth=0, flip=False, lift=0.0):
    """Cover a quad (corners p00, p10, p11, p01) with split plates, vents, hatches and small boxes along its normal."""
    P = np.asarray(P, float)
    U, V = np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[3] - P[0])
    U, V = max(U, np.linalg.norm(P[2] - P[3])), max(V, np.linalg.norm(P[2] - P[1]))
    n = nz(np.cross(P[1] - P[0], P[3] - P[0])) * (-1 if flip else 1)
    at = lambda u, v: (P[0] * (1 - u) + P[1] * u) * (1 - v) + (P[3] * (1 - u) + P[2] * u) * v
    if base:
        s.quad(*(P + n * lift), base)
    cells = []

    def split(a, b, c, d, lv):
        w, h = (b - a) * U, (d - c) * V
        if lv > 9 or (w < mn * 1.7 and h < mn * 1.7) or (lv > 2 and rg.random() < 0.13):
            cells.append((a, b, c, d))
        elif w * rg.uniform(0.8, 1.25) > h:
            q = a + (b - a) * rg.uniform(0.32, 0.68)
            split(a, q, c, d, lv + 1), split(q, b, c, d, lv + 1)
        else:
            q = c + (d - c) * rg.uniform(0.32, 0.68)
            split(a, b, c, q, lv + 1), split(a, b, q, d, lv + 1)

    split(0.0, 1.0, 0.0, 1.0, 0)

    def plate(a, b, c, d, z0, z1, mat, inset=0.012):
        gu, gv = gap / U, gap / V
        a, b, c, d = a + gu, b - gu, c + gv, d - gv
        if b <= a or d <= c:
            return
        iu, iv = inset / U, inset / V
        lo = [at(a, c), at(b, c), at(b, d), at(a, d)]
        hi = [at(a + iu, c + iv), at(b - iu, c + iv), at(b - iu, d - iv), at(a + iu, d - iv)]
        v = np.array([p + n * (lift + z0) for p in lo] + [p + n * (lift + z1) for p in hi])
        f = [[4, 5, 6], [4, 6, 7]]
        for i in range(4):
            j = (i + 1) % 4
            f += [[i, j, j + 4], [i, j + 4, i + 4]]
        s.mesh(v, f, mat)

    for a, b, c, d in cells:
        m = mats[rg.integers(len(mats))]
        t = th * rg.uniform(0.55, 1.25)
        plate(a, b, c, d, 0, t, m)
        w, h = (b - a) * U, (d - c) * V
        r = rg.random()
        if r > detail or min(w, h) < 0.16:
            continue
        k = r / detail
        if k < 0.28:  # louvre
            q = max(3, int(h / 0.055)) if h < w else max(3, int(w / 0.055))
            q = min(q, 12)
            for i in range(q):
                x = 0.18 + 0.64 * (i + 0.5) / q
                e = 0.20 / q
                if h < w:
                    plate(a + 0.18 * (b - a), a + 0.82 * (b - a), c + (x - e) * (d - c), c + (x + e) * (d - c), t, t + th * 0.5, "steel", 0.003)
                else:
                    plate(a + (x - e) * (b - a), a + (x + e) * (b - a), c + 0.18 * (d - c), c + 0.82 * (d - c), t, t + th * 0.5, "steel", 0.003)
        elif k < 0.55:  # hatch
            plate(a + 0.16 * (b - a), a + 0.84 * (b - a), c + 0.16 * (d - c), c + 0.84 * (d - c), t, t + th * 0.7, m, 0.02)
        elif k < 0.75:  # equipment box
            x, y = rg.uniform(0.2, 0.5), rg.uniform(0.2, 0.5)
            plate(a + x * (b - a), a + (x + 0.35) * (b - a), c + y * (d - c), c + (y + 0.3) * (d - c), t, t + th * rg.uniform(1.5, 3.5), rg.choice(["steel", "hullb", "steel"]), 0.012)
        elif k < 0.90:  # corner rivets
            for x in (0.1, 0.9):
                for y in (0.1, 0.9):
                    p = at(a + x * (b - a), c + y * (d - c)) + n * (lift + t)
                    s.cyl(p, p + n * 0.012, min(0.022, 0.05 * min(w, h)), "chrome", 6)
        else:  # paint stripe
            plate(a + 0.06 * (b - a), a + 0.94 * (b - a), c + 0.40 * (d - c), c + 0.56 * (d - c), t, t + 0.006, "accent", 0.001)


def loft(s, rings, rg, cap=("steel", "steel"), skip=(), **k):
    """Panelled hull through a list of rings. Each ring: list of (x, y) plus z, same count. skip = {(segment, side)}."""
    R = [np.array([[x, y, z] for x, y in pts]) for z, pts in rings]
    n = len(R[0])
    for i in range(len(R) - 1):
        for j in range(n):
            q = (j + 1) % n
            P = [R[i][j], R[i][q], R[i + 1][q], R[i + 1][j]]
            c = np.mean(P, 0)
            o = np.cross(P[1] - P[0], P[3] - P[0])
            axis = np.array([np.mean(R[i][:, 0]), np.mean(R[i][:, 1]), c[2]])
            if o @ (c - axis) < 0:
                P = [P[1], P[0], P[3], P[2]]
            if (i, j) in skip:
                continue
            panels(s, P, rg, **k)
    for r, m in ((R[0], cap[0]), (R[-1], cap[1])):
        if m:
            c = r.mean(0)
            s.mesh(np.vstack([r, c]), [[j, (j + 1) % n, n] for j in range(n)], m)


def octagon(w, top, bot, cut=0.35, y=0.0):
    c = cut
    return [(w, y - bot * (1 - c)), (w, y + top * (1 - c)), (w * (1 - c), y + top), (-w * (1 - c), y + top), (-w, y + top * (1 - c)), (-w, y - bot * (1 - c)), (-w * (1 - c), y - bot), (w * (1 - c), y - bot)]


def nozzle(s, c, r, L=1.0, glow="engine", d=(0, 0, -1)):
    d = nz(d)
    c = np.asarray(c, float)
    s.lathe([(r * 0.70, -0.55 * L), (r * 0.80, -0.30 * L), (r * 0.92, 0.0), (r * 1.02, 0.35 * L), (r * 1.0, 0.38 * L), (r * 0.86, 0.05 * L), (r * 0.62, -0.25 * L), (0, -0.28 * L)], c, "steel", 36, d)
    s.lathe([(0, 0), (r * 0.66, 0), (r * 0.70, 0.05 * L)], c - d * 0.20 * L, glow, 32, d)
    for z in (-0.38, -0.12, 0.14):
        s.lathe([(r * (0.86 + 0.14 * (z + 0.4)), -0.03 * L), (r * (0.96 + 0.14 * (z + 0.4)), 0), (r * (0.86 + 0.14 * (z + 0.4)), 0.03 * L)], c + d * z * L, "chrome", 36, d)
    u = nz(np.cross(d, [0.1, 1, 0.2]))
    v = np.cross(d, u)
    for k in range(12):
        a = k * np.pi / 6
        e = np.cos(a) * u + np.sin(a) * v
        s.cyl(c + e * r * 0.86 - d * 0.42 * L, c + e * r * 1.03 + d * 0.24 * L, 0.035 * r, "steel", 5)


ENGINES = [(2.55, 0.10, -7.55, 0.92), (-2.55, 0.10, -7.55, 0.92), (2.55, -1.22, -6.7, 0.46), (-2.55, -1.22, -6.7, 0.46)]


def hauler(s, pos=(0, 0, 0), R=None, scale=1.0, seed=3, lod=1.0, gear=False, ramp=False, res_detail=0.62):
    """Detailed provisional utility ship, about 19 m long, nose toward +z. Needs metals() and lights().
    lod > 1 gives bigger, fewer plates for distant shots."""
    rg = np.random.default_rng(seed)
    o = s.sub()
    k = dict(mn=0.92 * lod, th=0.034, gap=0.009, detail=res_detail)
    # main body
    loft(o, [(-7.0, octagon(1.45, 1.10, 1.20)), (-5.6, octagon(1.75, 1.40, 1.35)), (-1.6, octagon(1.80, 1.45, 1.40)), (1.8, octagon(1.62, 1.30, 1.35)), (4.4, octagon(1.40, 1.05, 1.20, y=-0.05))], rg, **k)
    # forward section and blunt nose
    loft(o, [(4.4, octagon(1.40, 1.05, 1.20, y=-0.05)), (6.0, octagon(1.22, 0.80, 1.02, y=-0.12)), (7.6, octagon(0.92, 0.42, 0.72, y=-0.24)), (8.5, octagon(0.55, 0.20, 0.38, y=-0.32))], rg, mats=("hull", "hull", "hullb", "hull"), **k)
    # canopy: a raised, offset greenhouse with framed panes
    C = [(4.0, 0.98, 1.02, 0.95), (4.9, 0.86, 1.72, 0.62), (6.0, 0.80, 1.60, 0.56), (7.05, 0.66, 0.62, 0.50)]
    x0 = 0.18
    ring = lambda z, w, y, t: [np.array([x0 + w, 0.52, z]), np.array([x0 + t, y, z]), np.array([x0 - t, y, z]), np.array([x0 - w, 0.52, z])]
    G = [ring(*c) for c in C]
    for i in range(3):
        for j in range(3):
            P = np.array([G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]])
            c = P.mean(0)
            nn = np.cross(P[1] - P[0], P[3] - P[0])
            nn = nz(nn if nn @ (c - np.array([x0, 0.3, c[2]])) > 0 else -nn)
            o.quad(*P, "glass" if i else "hullb")
            for a in range(4):
                o.cyl(P[a] + nn * 0.01, P[(a + 1) % 4] + nn * 0.01, 0.045, "steel", 7)
            if i:
                q = c - nn * 0.0
                o.cyl(P[0] * 0.5 + P[1] * 0.5 + nn * 0.01, P[2] * 0.5 + P[3] * 0.5 + nn * 0.01, 0.022, "steel", 6)
    for z in (5.35, 5.9):
        o.box((x0 + 0.80, 0.98, z), (0.02, 0.05, 0.14), "amber")
        o.box((x0 - 0.80, 0.98, z), (0.02, 0.05, 0.14), "amber")
    # engine nacelles, pylons
    for g in (-1, 1):
        r = lambda q, y=0.10: [(g * 2.55 + q * np.cos(a), y + q * np.sin(a)) for a in np.radians(np.arange(22.5, 382, 45))]
        loft(o, [(-6.9, r(0.78)), (-5.9, r(1.02)), (-2.2, r(1.05)), (-0.6, r(0.86)), (0.1, r(0.55))], rg, mats=("hull", "hullb", "steel"), cap=("dark", "dark"), **{**k, "detail": 0.75, "mn": 0.62 * lod})
        o.lathe([(0.0, 0.0), (0.42, 0.0), (0.56, 0.20), (0.50, 0.24), (0.30, 0.08)], (g * 2.55, 0.10, 0.12), "chrome", 28, (0, 0, 1))
        for z in (-5.2, -2.4):
            o.lathe([(1.04, -0.10), (1.13, -0.08), (1.13, 0.08), (1.04, 0.10)], (g * 2.55, 0.10, z), "steel", 32, (0, 0, 1))
        o.box((g * 1.80, 0.15, -3.8), (0.35, 0.42, 1.5), "steel", bev=0.08)
        # manoeuvre pod under the nacelle
        o.lathe([(0, -1.6), (0.34, -1.5), (0.44, -1.1), (0.44, 0.7), (0.30, 1.1), (0, 1.2)], (g * 2.55, -1.22, -5.2), "hullb", 24, (0, 0, 1))
        for z in (-6.1, -5.2, -4.5):
            o.lathe([(0.45, -0.04), (0.485, 0), (0.45, 0.04)], (g * 2.55, -1.22, z), "chrome", 24, (0, 0, 1))
        o.box((g * 2.55, -0.80, -5.2), (0.12, 0.30, 0.7), "steel", bev=0.03)
        # stub wing: short, thick, drooping radiator panel
        A = [(g * 3.45, 0.30, -5.7), (g * 3.45, 0.30, -2.3), (g * 5.55, -0.55, -3.3), (g * 5.75, -0.62, -5.5)]
        A = np.array(A)
        panels(o, A if g < 0 else A[[1, 0, 3, 2]], rg, mats=("hull", "hullb"), mn=0.85 * lod, th=0.03, gap=0.009, detail=0.6, lift=0.08)
        panels(o, A if g > 0 else A[[1, 0, 3, 2]], rg, mats=("hullb", "steel"), mn=0.9 * lod, th=0.03, gap=0.009, detail=0.3, lift=0.08)
        for a in range(4):
            o.cyl(A[a], A[(a + 1) % 4], 0.12, "steel", 9)
        o.box((g * 5.72, -0.62, -4.4), (0.10, 0.30, 1.25), "accent", R=rot("z", g * -22), bev=0.04)
        ball(o, (g * 5.80, -0.52, -5.75), 0.07, "red" if g > 0 else "green", 10)
    for x, y, z, r in ENGINES:
        nozzle(o, (x, y, z + 0.28), r, 1.0 if r > 0.6 else 0.62)
    # dorsal gear: sensor dome, spine conduits, cargo tie-downs, mast
    o.lathe([(0, 0.62), (0.22, 0.58), (0.42, 0.40), (0.52, 0.12), (0.52, 0.0), (0.66, 0.0), (0.66, -0.12)], (-0.55, 1.50, 0.4), "hullb", 32)
    o.lathe([(0.525, 0.16), (0.545, 0.20), (0.525, 0.24)], (-0.55, 1.50, 0.4), "cyan", 32)
    for x, r, m in ((0.62, 0.085, "copper"), (0.84, 0.06, "chrome"), (0.44, 0.05, "steel")):
        o.tube([(x, 1.50, 2.0), (x, 1.62, 1.6), (x, 1.62, -4.6), (x, 1.45, -5.3)], r, m, 12)
        for z in np.arange(-4.4, 1.6, 0.95):
            o.cyl((x, 1.62, z), (x, 1.62, z + 0.10), r * 1.4, "steel", 12)
    for z, h, m in ((-1.3, 0.30, "accent"), (-2.6, 0.36, "hullb"), (-3.9, 0.28, "steel")):
        o.box((-0.62, 1.50 + h, z), (0.55, h, 0.52), m, bev=0.05)
        o.box((-0.62, 1.50 + h, z + 0.25), (0.57, h + 0.01, 0.03), "dark")
        o.box((-0.62, 1.50 + h, z - 0.25), (0.57, h + 0.01, 0.03), "dark")
    o.tube([(-1.2, 1.3, -5.6), (-1.3, 2.6, -5.9), (-1.3, 3.5, -6.0)], [0.05, 0.035, 0.02], "chrome", 8)
    o.tube([(-1.0, 1.3, -5.6), (-1.05, 2.3, -5.85)], [0.04, 0.02], "chrome", 8)
    ball(o, (-1.3, 3.53, -6.0), 0.05, "red", 8)
    # asymmetrical survey boom and dish on the port side
    o.tube([(1.3, -0.9, 5.2), (2.1, -1.0, 5.9), (2.2, -1.0, 7.2)], 0.075, "steel", 10)
    o.lathe([(0, 0), (0.18, 0.02), (0.42, 0.13), (0.55, 0.27), (0.53, 0.28), (0.40, 0.15), (0, 0.05)], (2.2, -1.0, 7.2), "hull", 32, (0.1, 0.1, 1))
    o.cyl((2.2, -1.0, 7.2), (2.24, -0.96, 7.72), 0.022, "chrome", 6)
    # belly: keel rack and landing lights
    o.box((0, -1.48, -1.4), (0.75, 0.16, 3.0), "steel", bev=0.05)
    for z in (-3.6, -2.0, -0.4, 1.0):
        o.box((0, -1.62, z), (0.85, 0.07, 0.10), "dark")
    for g in (-1, 1):
        o.box((g * 0.55, -1.10, 6.4), (0.13, 0.07, 0.05), "white", R=rot("x", 20))
        for z in (-0.4, 0.8, 2.0, 3.2):
            o.box((g * (1.86 - 0.055 * max(0, z)), 0.42, z), (0.05, 0.12, 0.17), "amber")
    if gear:
        for x, z in ((1.2, 4.2), (-1.2, 4.2), (2.5, -3.6), (-2.5, -3.6)):
            o.cyl((x, -1.0, z), (x * 1.12, -2.25, z + 0.1), 0.13, "steel", 12)
            o.cyl((x * 1.05, -1.6, z), (x * 1.18, -2.72, z + 0.15), 0.085, "chrome", 12)
            o.cyl((x * 0.7, -1.2, z - 0.8), (x * 1.12, -2.2, z), 0.055, "chrome", 8)
            o.box((x * 1.18, -2.78, z + 0.15), (0.34, 0.07, 0.42), "steel", bev=0.04)
    if ramp:
        o.box((1.72, -0.35, 2.9), (0.12, 0.92, 0.62), "dark")
        o.box((1.62, 0.52, 2.9), (0.10, 0.04, 0.5), "white")
        Rr = rot("z", -34)
        o.box((2.95, -2.02, 2.9), (1.55, 0.05, 0.60), "steel", R=Rr, bev=0.01)
        for i in range(9):
            q = np.array([2.95, -2.02, 2.9]) + Rr @ np.array([-1.35 + i * 0.33, 0.06, 0])
            o.box(q, (0.03, 0.02, 0.55), "chrome", R=Rr)
    s.add(o, pos, R=np.eye(3) if R is None else R, scale=scale)


def screen(s, c, w, h, R, kind, rg, col="amber", back="glass"):
    """Small display: dark glass with drawn emissive lines. No letters."""
    c = np.asarray(c, float)
    s.box(c, (w * 1.08, h * 1.10, 0.03), "steel", R=R, bev=0.012)
    f = R @ np.array([0, 0, 1.0])
    s.box(c + f * 0.028, (w, h, 0.006), back, R=R)
    B = lambda x, y, a, b, m=col: s.box(c + R @ np.array([x * w, y * h, 0.037]), (max(a * w, 0.0012), max(b * h, 0.0012), 0.0015), m, R=R)

    def L(p, m=col, r=0.0016):
        p = np.asarray(p, float)
        s.tube(np.array([c + R @ np.array([x * w, y * h, 0.038]) for x, y in p]), r * max(1, w / 0.2), m, 4, cap=False)

    if kind == "radar":
        k = h / w
        for r in (0.35, 0.65, 0.92):
            a = np.linspace(0, 2 * np.pi, 40)
            L(np.stack([np.cos(a) * r * k, np.sin(a) * r], 1))
        L([(-0.92 * k, 0), (0.92 * k, 0)]), L([(0, -0.92), (0, 0.92)])
        for _ in range(4):
            a, r = rg.uniform(0, 6.28), rg.uniform(0.2, 0.85)
            B(np.cos(a) * r * k, np.sin(a) * r, 0.03, 0.03 / k, "red")
    elif kind == "bars":
        for i in range(7):
            v = rg.uniform(0.2, 0.9)
            B(-0.78 + i * 0.26, -0.8 + v * 0.8, 0.08, v * 0.8, "red" if v < 0.3 else col)
    elif kind == "wave":
        x = np.linspace(-0.9, 0.9, 60)
        for i, m in enumerate((col, "cyan")):
            L(np.stack([x, 0.35 - 0.7 * i + 0.28 * np.sin(x * 9 + i * 2) * np.exp(-((x * 1.4 - 0.2 * i) ** 2) * 2)], 1), m)
        for y in (-0.8, 0.0, 0.8):
            L([(-0.92, y), (0.92, y)], col, 0.0007)
    elif kind == "map":
        for v in np.linspace(-0.85, 0.85, 6):
            L([(-0.92, v), (0.92, v)], col, 0.0006), L([(v, -0.92), (v, 0.92)], col, 0.0006)
        p = np.stack([np.linspace(-0.75, 0.75, 7), np.cumsum(rg.normal(0, 0.22, 7)).clip(-0.7, 0.7)], 1)
        L(p, "cyan", 0.0022)
        for q in p[::2]:
            B(q[0], q[1], 0.045, 0.045 * w / h, "white")
    else:
        for i in range(7):
            B(-0.88 + (k := rg.uniform(0.25, 0.8)), 0.8 - i * 0.26, k, 0.045)


def console(s, c, yaw, w=1.0, rg=None, big="map", col="amber", h=0.86):
    """Sloped desk with displays, keys, dials and a lever; faces local -z."""
    rg = rg or np.random.default_rng(0)
    o = s.sub()
    o.box((0, h * 0.42, 0.05), (w * 0.5, h * 0.42, 0.26), "steel", bev=0.03)
    panels(o, [(w * 0.47, 0.06, -0.215), (-w * 0.47, 0.06, -0.215), (-w * 0.47, h * 0.8, -0.215), (w * 0.47, h * 0.8, -0.215)], rg, mats=("hullb", "steel"), mn=0.22, th=0.015, gap=0.006, detail=0.5)
    o.box((0, h, -0.10), (w * 0.52, 0.035, 0.26), "hullb", R=rot("x", 0), bev=0.012)
    Rk = rot("y", 180) @ rot("x", -28)
    o.box((0, h + 0.27, 0.22), (w * 0.5, 0.29, 0.06), "hullb", R=Rk, bev=0.02)
    f = Rk @ np.array([0, 0, 1.0])
    b = np.array([0, h + 0.27, 0.22]) + f * 0.045
    screen(o, b + Rk @ np.array([0, 0.02, 0.0]), w * 0.20, 0.17, Rk, big, rg, col)
    for g in (-1, 1):
        screen(o, b + Rk @ np.array([g * w * 0.355, 0.09, 0.0]), w * 0.095, 0.085, Rk, rg.choice(["bars", "wave", "text", "radar"]), rg, "cyan" if rg.random() < 0.4 else col)
        for i in range(3):
            for j in range(4):
                o.box(b + Rk @ np.array([g * w * 0.355 + (j - 1.5) * w * 0.045, -0.09 - 0.045 * i, 0.02]), (w * 0.015, 0.013, 0.012), rg.choice(["dark", "dark", "amber", "steel", "cyan", "red"], p=[0.35, 0.2, 0.2, 0.15, 0.05, 0.05]), R=Rk, bev=0.003)
    for i in range(4):
        for j in range(11):
            o.box((-w * 0.19 + j * w * 0.038, h + 0.043, -0.27 + i * 0.045), (w * 0.015, 0.008, 0.016), "dark" if rg.random() < 0.9 else "amber")
    for g in (-1, 1):
        o.cyl((g * w * 0.34, h + 0.03, -0.20), (g * w * 0.34, h + 0.07, -0.20), 0.035, "dark", 14)
        o.cyl((g * w * 0.34, h + 0.06, -0.20), (g * w * 0.36, h + 0.18, -0.17), 0.011, "chrome", 8)
        ball(o, (g * w * 0.36, h + 0.19, -0.17), 0.022, "accent", 10)
        for z in (-0.06, 0.0):
            o.cyl((g * w * 0.42, h + 0.03, z), (g * w * 0.42, h + 0.055, z), 0.018, "chrome", 10)
    s.add(o, c, yaw)


def seat(s, c, yaw):
    o = s.sub()
    o.cyl((0, 0, 0), (0, 0.38, 0), 0.07, "chrome", 14)
    o.box((0, 0.03, 0), (0.26, 0.03, 0.26), "steel", bev=0.02)
    o.box((0, 0.46, 0), (0.25, 0.07, 0.25), "dark", bev=0.05)
    o.box((0, 0.88, -0.25), (0.23, 0.36, 0.055), "dark", R=rot("x", -8), bev=0.05)
    o.box((0, 0.88, -0.315), (0.20, 0.31, 0.02), "hullb", R=rot("x", -8), bev=0.015)
    o.box((0, 1.34, -0.31), (0.13, 0.10, 0.05), "dark", R=rot("x", -8), bev=0.04)
    for g in (-1, 1):
        o.box((g * 0.29, 0.68, 0.0), (0.035, 0.025, 0.19), "steel", bev=0.01)
        o.box((g * 0.29, 0.58, -0.10), (0.02, 0.10, 0.03), "steel")
    s.add(o, c, yaw)


def crate(s, c, h, yaw=0, mat="hullb", rg=None, trim="steel"):
    h = np.asarray(h, float)
    o = s.sub()
    o.box((0, 0, 0), h * 0.97, mat, bev=0.02)
    for x in (-1, 1):
        for z in (-1, 1):
            o.box((x * h[0] * 0.93, 0, z * h[2] * 0.93), (h[0] * 0.08, h[1], h[2] * 0.08), trim, bev=0.008)
    for y in (-1, 1):
        o.box((0, y * h[1] * 0.92, 0), (h[0], h[1] * 0.08, h[2]), trim, bev=0.008)
    for z in (-1, 1):
        o.box((0, h[1] * 0.35, z * h[2] * 1.0), (h[0] * 0.22, h[1] * 0.09, 0.02), "chrome", bev=0.004)
    s.add(o, c, yaw)


def beacon(s, c, H=3.4, ground=None, glow="amber", rg=None):
    """Provisional navigation beacon: four-legged mast, battery box, lamp cage, antenna vanes."""
    rg = rg or np.random.default_rng(5)
    c = np.asarray(c, float)
    k = H / 3.4
    g = ground or (lambda x, z: c[1])
    o = s.sub()
    for a in (35, 125, 215, 305):
        d = np.array([np.cos(np.radians(a)), 0, np.sin(np.radians(a))])
        f = d * 1.15 * k
        fy = g(c[0] + f[0], c[2] + f[2]) - c[1]
        q, e = d * 0.14 * k + [0, 1.75 * k, 0], f + [0, fy + 0.05, 0]
        m = q * 0.45 + e * 0.55
        o.cyl(q, m, 0.045 * k, "steel", 12), o.cyl(m, e, 0.030 * k, "chrome", 12)
        o.cyl(m - (e - m) * 0.06, m + (e - m) * 0.06, 0.062 * k, "accent", 12)
        o.cyl(d * 0.10 * k + [0, 0.85 * k, 0], q * 0.3 + e * 0.7, 0.018 * k, "chrome", 8)
        o.lathe([(0, 0.05), (0.07, 0.05), (0.16, 0.0), (0.16, -0.04), (0, -0.04)], e, "steel", 20)
    o.cyl((0, 0.55 * k, 0), (0, 1.9 * k, 0), 0.06 * k, "chrome", 16)
    o.box((0, 0.95 * k, 0), (0.17 * k, 0.24 * k, 0.15 * k), "hullb", bev=0.03)
    screen(o, (0, 1.00 * k, -0.155 * k), 0.10 * k, 0.07 * k, rot("y", 180), "wave", rg, "cyan")
    for i in range(4):
        o.box(((-0.09 + 0.06 * i) * k, 0.82 * k, -0.155 * k), (0.018 * k, 0.018 * k, 0.012), ["green", "green", "amber", "dark"][i])
    o.lathe([(0.10, 1.72), (0.22, 1.76), (0.22, 1.86), (0.15, 1.90), (0.15, 1.96)], (0, 0, 0), "steel", 32) if k == 1 else o.lathe([(r * k, y * k) for r, y in ((0.10, 1.72), (0.22, 1.76), (0.22, 1.86), (0.15, 1.90), (0.15, 1.96))], (0, 0, 0), "steel", 32)
    o.lathe([(r * k, y * k) for r, y in ((0, 1.97), (0.075, 1.98), (0.085, 2.10), (0.075, 2.27), (0, 2.28))], (0, 0, 0), glow, 24)
    for a in range(0, 360, 45):
        d = np.array([np.cos(np.radians(a)), 0, np.sin(np.radians(a))]) * 0.145 * k
        o.cyl(d + [0, 1.95 * k, 0], d + [0, 2.31 * k, 0], 0.010 * k, "chrome", 6)
    o.lathe([(r * k, y * k) for r, y in ((0, 2.30), (0.16, 2.30), (0.18, 2.34), (0.12, 2.40), (0.12, 2.86), (0.08, 2.92), (0, 2.92))], (0, 0, 0), "hullb", 32)
    o.lathe([(r * k, y * k) for r, y in ((0.122, 2.60), (0.126, 2.63), (0.122, 2.66))], (0, 0, 0), "cyan", 32)
    for a in (0, 120, 240):
        d = np.array([np.cos(np.radians(a)), 0, np.sin(np.radians(a))])
        o.box(d * 0.27 * k + [0, 2.66 * k, 0], (0.02 * k, 0.34 * k, 0.085 * k), "steel", R=rot("y", -a), bev=0.006)
        for y in (2.48, 2.82):
            o.cyl(d * 0.11 * k + [0, y * k, 0], d * 0.27 * k + [0, y * k, 0], 0.012 * k, "chrome", 6)
    o.cyl((0, 2.9 * k, 0), (0, 3.4 * k, 0), 0.012 * k, "chrome", 8)
    o.cyl((0.05 * k, 2.9 * k, 0), (0.05 * k, 3.18 * k, 0), 0.008 * k, "chrome", 8)
    ball(o, (0, 3.41 * k, 0), 0.022 * k, "red", 8)
    s.add(o, c)


def projector(cam, tgt, up, fov, W, H, shift=(0, 0)):
    """World point -> pixel, matching the path tracer's camera. Returns (x, y, distance)."""
    o, w = np.asarray(cam, float), nz(np.asarray(tgt, float) - np.asarray(cam, float))
    u = nz(np.cross(w, up))
    v = np.cross(u, w)
    t = np.tan(np.radians(fov) / 2)

    def f(p):
        d = np.asarray(p, float) - o
        z = d @ w
        return ((d @ u / z - shift[0]) / (t * W / H) + 1) * W / 2, (1 - (d @ v / z - shift[1]) / t) * H / 2, z

    return f


def plumes(c, d, k, proj, items, col=(0.45, 0.75, 1.0), gain=1.0):
    """Additive engine exhaust in screen space. items: (nozzle point, exhaust end point, radius in metres)."""
    import cv2

    H, W = c.shape[:2]
    out = np.zeros_like(c)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    for a, b, r in items:
        (x0, y0, z0), (x1, y1, z1) = proj(a), proj(b)
        px = r * abs(proj(np.asarray(a) + [0, 1, 0])[1] - y0)
        dx, dy = x1 - x0, y1 - y0
        L = max(1e-3, np.hypot(dx, dy))
        t = ((X - x0) * dx + (Y - y0) * dy) / L
        q = np.abs((X - x0) * -dy + (Y - y0) * dx) / L
        u = np.clip(t / L, 0, 1)
        w = px * (0.95 - 0.55 * u)
        g = np.exp(-((q / np.maximum(w, 0.5)) ** 2) * 2.2) * np.clip(t / (px * 0.4) + 1, 0, 1) * (1 - u) ** 1.7
        core = np.exp(-((q / np.maximum(w * 0.42, 0.4)) ** 2) * 2.5) * np.clip(t / (px * 0.3) + 1, 0, 1) * (1 - u) ** 3
        vis = ((d <= 0) | (d > min(z0, z1) - r * 1.5)).astype(np.float32)
        out += (g[..., None] * np.array(col) * 1.6 + core[..., None] * np.array([1.0, 1.0, 1.0]) * 3.2) * vis[..., None] * gain
    return c + cv2.GaussianBlur(out, (0, 0), 0.8 * k + 0.2)
