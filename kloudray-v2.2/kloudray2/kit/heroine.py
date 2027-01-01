"""An original anime-style character, adult, built from code: face, layered eyes, sculpted hair, flight jacket.
Materials start with c_ so styles know they belong to a character."""

import numpy as np
from .scene import nz, rot
from .props import ball
from .figures import limbs, ik

A = np.array


def cast(s, hair=(0.060, 0.085, 0.230), hair2=(0.93, 0.36, 0.13), eye=(0.55, 0.22, 0.02), coat=(0.86, 0.80, 0.66), trim=(0.90, 0.66, 0.16), skin=(0.95, 0.70, 0.56)):
    for n, c in dict(c_face=skin, c_skin=skin, c_hair=hair, c_hair2=hair2, c_white=(0.97, 0.97, 0.96), c_iris=eye, c_iris2=tuple(min(1, q * 2.1 + 0.12) for q in eye), c_dark=(0.055, 0.03, 0.06), c_brow=tuple(0.8 * q for q in hair), c_lash=(0.10, 0.045, 0.06), c_mouth=(0.62, 0.18, 0.18), c_coat=coat, c_trim=trim, c_shirt=(0.93, 0.92, 0.88), c_boot=(0.20, 0.11, 0.08), c_pant=(0.28, 0.27, 0.32), c_scarf=(0.80, 0.14, 0.16), c_metal=(0.62, 0.64, 0.68), c_blush=(0.95, 0.52, 0.46), c_glass=(0.24, 0.60, 0.66)).items():
        s.mat(n, c, rough=0.6)


def head(s, look=(0.0, 0.0), blink=0.0, smile=1.0, mouth=0.0, wind=(0.35, 0.05), goggles=True, seed=1, hair_len=1.0):
    """Head centred on 0, about 0.24 wide, facing +z. look: where the eyes point. wind: which way the hair blows."""
    o = s.sub()
    o.smooth = True
    q = np.random.default_rng(seed)

    def skull(X, Y, Z):
        d = np.sqrt((X / 0.108) ** 2 + ((Y - 0.035) / 0.120) ** 2 + ((Z + 0.008) / 0.118) ** 2) - 1
        t = np.clip((0.02 - Y) / 0.135, 0, 1)
        w = 0.100 * (1 - 0.76 * t**1.9) + 0.003
        j = np.maximum(np.sqrt((X / w) ** 2 + ((Z - 0.022 - 0.02 * t) / (0.083 * (1 - 0.52 * t**1.5))) ** 2) - 1, (-Y - 0.110) / 0.08)
        j = np.maximum(j, (Y - 0.05) / 0.1)
        h = np.clip(0.5 + 0.5 * (j - d) / 0.30, 0, 1)
        return ((j + (d - j) * h - 0.30 * h * (1 - h)) * 0.085).astype(np.float32)

    o.sdf(skull, (-0.13, -0.15, -0.15), (0.13, 0.18, 0.15), 0.0052, "c_face")
    surf = lambda x, y: 0.0
    ys = np.linspace(-0.13, 0.12, 120)
    # front surface height found once on a grid, so features sit on the face
    gx, gy = np.linspace(-0.10, 0.10, 81), np.linspace(-0.12, 0.12, 97)
    zz = np.linspace(0.15, 0.0, 160)
    XX, YY = np.meshgrid(gx, gy)
    front = np.zeros_like(XX)
    hit = np.zeros(XX.shape, bool)
    for z in zz:
        v = skull(XX, YY, np.full_like(XX, z)) < 0
        front[v & ~hit] = z
        hit |= v
    from scipy.interpolate import RegularGridInterpolator as RG

    F = RG((gy, gx), front, bounds_error=False, fill_value=0.02)
    at = lambda p, lift: A([[x, y, float(F((y, x))) + lift] for x, y in p])

    def patch(p, mat, lift):
        p = at(p, lift)
        c = p.mean(0)
        o.mesh(np.vstack([p, c]), [[i, (i + 1) % len(p), len(p)] for i in range(len(p))], mat, np.tile([0, 0.1, 1.0], (len(p) + 1, 1)))

    def line(p, r, mat, lift):
        o.tube(at(p, lift), r, mat, 6)

    for e in (-1, 1):  # eyes: white, iris in two shades, pupil, two glints, lash line, lid crease, brow
        cx, cy = e * 0.0455, -0.004
        W, H = 0.0250, 0.0255 * (1 - 0.86 * blink)
        t = np.linspace(0, 2 * np.pi, 40)
        up = lambda a: np.where(np.sin(a) > 0, 1.0, 0.92)
        shape = np.stack([cx + W * np.cos(t) * (1 - 0.10 * (np.sin(t) < 0) * np.abs(np.sin(t))), cy + H * np.sin(t) * up(t) + 0.0030 * e * np.cos(t)], 1)
        patch(shape, "c_white", 0.0012)
        ix, iy = cx + 0.007 * look[0] - e * 0.0010, cy + 0.005 * look[1] + 0.0012
        clip = lambda p: A([[x, np.clip(y, cy - H * 0.90, cy + H * 0.96)] for x, y in p])
        circ = lambda rx, ry, dx=0, dy=0: clip(np.stack([ix + dx + rx * np.cos(t), iy + dy + ry * np.sin(t)], 1))
        if blink < 0.7:
            patch(circ(0.0172, 0.0225), "c_dark", 0.0020)
            patch(circ(0.0157, 0.0210), "c_iris", 0.0026)
            patch(circ(0.0120, 0.0095, 0, -0.0095), "c_iris2", 0.0032)
            patch(circ(0.0072, 0.0105, 0, 0.0015), "c_dark", 0.0038)
            patch(circ(0.0058, 0.0066, -0.0062, 0.0095), "c_white", 0.0046)
            patch(circ(0.0026, 0.0030, 0.0068, -0.0085), "c_white", 0.0046)
        a = np.linspace(np.pi * 0.98, 0.02, 15) if e > 0 else np.linspace(0.02, np.pi * 0.98, 15)
        lash = np.stack([cx + W * 1.06 * np.cos(a), cy + H * 1.05 * np.sin(a) + 0.0030 * e * np.cos(a)], 1)
        th = 0.0011 + 0.0030 * np.linspace(0.15, 1, 15) ** 1.2
        line(np.vstack([lash, lash[-1] + [e * 0.0055, 0.0030]]), np.append(th, 0.0006), "c_lash", 0.0042)
        a = np.linspace(-0.25, -0.95, 7) if e > 0 else np.linspace(np.pi + 0.25, np.pi + 0.95, 7)
        line(np.stack([cx + W * np.cos(a), cy + H * 0.96 * np.sin(a)], 1), np.linspace(0.0014, 0.0004, 7), "c_lash", 0.0026)
        a = np.linspace(0.5, 2.5, 9)
        line(np.stack([cx + W * 1.02 * np.cos(a), cy + 0.0060 + H * 1.12 * np.sin(a)], 1), 0.0006, "c_lash", 0.0010)
        x = np.linspace(-0.021, 0.024, 9)
        line(np.stack([cx + e * x, cy + 0.0465 + 0.0055 * np.sin(np.linspace(0.3, 2.9, 9)) - 0.06 * np.maximum(x - 0.012, 0)], 1), 0.0022 * np.sin(np.linspace(0.5, 2.9, 9)) + 0.0004, "c_brow", 0.0022)
        patch(np.stack([e * 0.060 + 0.0120 * np.cos(t), -0.0415 + 0.0052 * np.sin(t)], 1), "c_blush", 0.0009)
    o.tube(at([(0.0010, -0.0305), (0.0035, -0.0405), (0.0004, -0.0425)], 0.0035), [0.0004, 0.0013, 0.0005], "c_blush", 6)
    x = np.linspace(-1, 1, 13)
    my = -0.0685
    line(np.stack([0.0165 * x, my + 0.0042 * smile * (x * x) - 0.0018 * smile], 1), 0.0011 * (1 - 0.55 * x * x) + 0.0003, "c_mouth", 0.0018)
    if mouth > 0:
        t = np.linspace(0, 2 * np.pi, 28)
        patch(np.stack([0.0125 * np.cos(t), my - 0.0030 - (0.0080 * mouth) * (0.5 - 0.5 * np.sin(t)) + 0.0012 * np.cos(t) ** 2], 1), "c_mouth", 0.0014)
    for e in (-1, 1):
        limbs(o, [((e * 0.104, -0.018, -0.012), (e * 0.114, 0.022, -0.022), 0.011, 0.014, 0.01)], "c_skin", res=0.005, wob=0)

    # hair: a cap plus tapering locks, each bending with the wind
    def cap(X, Y, Z):
        d = np.sqrt((X / 0.121) ** 2 + ((Y - 0.045) / 0.124) ** 2 + ((Z + 0.018) / 0.130) ** 2) - 1
        cut = np.minimum(Z - 0.050 + 0.55 * np.maximum(0, 0.075 - Y) * 0 - 0.35 * (Y - 0.075), 1)
        return np.maximum(d * 0.11, np.minimum(Z + 0.012 - 0.9 * (Y - 0.085), 0.2) * 0.8).astype(np.float32)

    o.sdf(cap, (-0.15, -0.12, -0.18), (0.15, 0.19, 0.14), 0.0062, "c_hair")

    def lock(a, b, c, d, r, mat="c_hair", flat=0.42, n=15):
        """Bezier lock with an almond cross-section."""
        t = np.linspace(0, 1, n)[:, None]
        P = (1 - t) ** 3 * A(a) + 3 * (1 - t) ** 2 * t * A(b) + 3 * (1 - t) * t * t * A(c) + t**3 * A(d)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        out = P - A([0, 0.03, -0.015])
        out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-9
        U = np.cross(T, out)
        U /= np.linalg.norm(U, axis=1, keepdims=True) + 1e-9
        N = np.cross(U, T)
        w = r * np.clip(np.sin(np.pi * np.clip(0.16 + 0.84 * t[:, 0], 0, 1)) ** 0.75, 0.0, 1)
        w[-1] = 0.0004
        m = 10
        an = np.linspace(0, 2 * np.pi, m, endpoint=False)
        V = np.concatenate([P[i] + np.outer(np.cos(an) * w[i], U[i]) + np.outer(np.sin(an) * w[i] * flat, N[i]) for i in range(n)])
        NN = np.concatenate([np.outer(np.cos(an) * flat, U[i]) + np.outer(np.sin(an), N[i]) for i in range(n)])
        F_ = [f for i in range(n - 1) for j in range(m) for f in ([i * m + j, i * m + (j + 1) % m, (i + 1) * m + j], [i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j])]
        o.mesh(V, F_, mat, NN / (np.linalg.norm(NN, axis=1, keepdims=True) + 1e-9))

    wx, wy = wind
    top = A([0.012, 0.158, 0.030])
    for i, (x, y, r) in enumerate(((-0.094, -0.010, 0.019), (-0.070, 0.020, 0.021), (-0.044, 0.036, 0.021), (-0.016, 0.026, 0.021), (0.014, 0.040, 0.020), (0.040, 0.030, 0.021), (0.066, 0.016, 0.021), (0.092, -0.016, 0.019))):
        z = float(F((min(y + 0.03, 0.11), np.clip(x, -0.095, 0.095)))) + 0.020
        e = A([x + wx * 0.030, y - 0.012 + wy * 0.02, z + 0.002])
        lock(top + [x * 0.28, 0, 0], top + [x * 0.75, -0.010, 0.082], [x * 1.02, y + 0.062, z + 0.019], e, r, "c_hair2" if i == 5 else "c_hair")
    for e in (-1, 1):  # long side locks in front of the ears
        L = 0.17 * hair_len
        lock([e * 0.050, 0.140, 0.035], [e * 0.122, 0.115, 0.066], [e * 0.120, -0.01, 0.060], [e * 0.104 + wx * 0.10, -L, 0.056], 0.020)
        lock([e * 0.060, 0.135, 0.015], [e * 0.138, 0.100, 0.030], [e * 0.136, -0.02, 0.018], [e * 0.124 + wx * 0.15, -L * 1.25, 0.010], 0.021, "c_hair2" if e > 0 else "c_hair")
    for i in range(26):  # the back, in two layers
        a = np.pi * (-0.06 + 1.12 * i / 25)
        b = A([0.123 * np.cos(a), 0.0, -0.018 - 0.128 * np.sin(a)])
        L = (0.24 + 0.16 * (i % 3) / 2) * hair_len
        k = 0.6 + 0.8 * (i % 2)
        tip = A([b[0] * 1.15 + wx * 0.34 * k + q.normal(0, 0.014), -L + wy * 0.34 * k + 0.16 * abs(wx) * k, b[2] * 1.08 - 0.03 + q.normal(0, 0.012)])
        lock([b[0] * 0.35, 0.155, b[2] * 0.35], [b[0] * 1.12, 0.120, b[2] * 1.15], [b[0] * 1.22 + wx * 0.05, -0.08 * hair_len, b[2] * 1.18], tip, 0.027 + 0.005 * (i % 2), "c_hair2" if i in (2, 3) else "c_hair", 0.5, 17)
    if goggles:
        for e in (-1, 1):
            c = A([e * 0.040, 0.112, 0.116])
            d = nz((e * 0.30, 0.50, 1))
            o.lathe([(0.030, -0.014), (0.036, -0.010), (0.036, 0.008), (0.029, 0.012)], c, "c_metal", 26, axis=d)
            o.lathe([(0.029, 0.007), (0, 0.010)], c, "c_glass", 26, axis=d)
        o.tube([(-0.012, 0.115, 0.130), (0.012, 0.115, 0.130)], 0.006, "c_boot", 8)
        a = np.linspace(0.25, np.pi - 0.25, 24)
        o.tube([(0.134 * np.cos(t), 0.098 - 0.028 * np.sin(t), -0.014 - 0.140 * np.sin(t)) for t in a], 0.0105, "c_boot", 8)
        for e in (-1, 1):
            o.tube([(e * 0.068, 0.110, 0.105), (e * 0.110, 0.104, 0.060), (e * 0.130, 0.098, -0.02)], 0.0095, "c_boot", 8)
    return o.merge()


def body(s, pose, scarf_wind=(0.8, 0.15), seed=2):
    """Flight jacket, scarf, gloves, trousers and boots. pose: dict of pelvis, chest, lh, rh, lf, rf (metres, facing +z)."""
    o = s.sub()
    o.smooth = True
    P, C = A(pose["pelvis"], float), A(pose["chest"], float)
    up = nz(C - P)
    side = nz(np.cross(up, pose.get("face", (0, 0, 1))))
    fwd = np.cross(side, up) * -1
    if fwd[2] < 0:
        fwd, side = -fwd, side
    R = np.stack([np.cross(up, fwd), up, fwd], 1)
    at = lambda x, y, z: C + R @ A([x, y, z])
    limbs(o, [(P + [0, 0.02, 0], P + up * 0.10, 0.098, 0.092, 0.05), (P + up * 0.12, C - up * 0.03, 0.090, 0.108, 0.06), (at(-0.055, 0.0, 0), at(0.055, 0.0, 0), 0.100, 0.100, 0.06), (at(-0.105, 0.078, -0.01), at(0.105, 0.078, -0.01), 0.056, 0.056, 0.05)], "c_coat", res=0.012, wob=0)
    o.lathe([(0.112, -0.020), (0.120, 0.0), (0.112, 0.022)], P + up * 0.045, "c_boot", 30, axis=up)
    hem = [(0.108, 0.03), (0.126, -0.02), (0.146, -0.085), (0.150, -0.10), (0.140, -0.102)]
    o.lathe(hem, P, "c_coat", 40, axis=nz(up * 0.8 + A([0, 0.2, 0])))
    o.lathe([(0.149, -0.088), (0.1535, -0.095), (0.150, -0.102)], P, "c_trim", 40, axis=nz(up * 0.8 + A([0, 0.2, 0])))
    o.box(P + up * 0.045 + fwd * 0.118, (0.022, 0.017, 0.006), "c_trim", R, bev=0.004)
    o.tube([at(0, 0.115, 0.075), at(0, 0.02, 0.118), at(0, -0.10, 0.112), P + up * 0.08 + fwd * 0.108], 0.0055, "c_trim", 7)
    for e in (-1, 1):
        o.hull(A([at(e * x, y, z) for x, y, z in ((0.018, 0.118, 0.072), (0.070, 0.120, 0.040), (0.066, 0.050, 0.104), (0.014, 0.028, 0.122), (0.020, 0.112, 0.082), (0.060, 0.054, 0.110))]), "c_shirt")
        o.box(at(e * 0.060, -0.030, 0.106), (0.026, 0.020, 0.006), "c_coat", R @ rot("y", 14 * e), bev=0.004)
        o.box(at(e * 0.060, -0.014, 0.110), (0.027, 0.006, 0.006), "c_trim", R @ rot("y", 14 * e), bev=0.002)
    limbs(o, [(at(0, 0.10, 0.0), at(0, 0.175, 0.012), 0.043, 0.040, 0.02)], "c_skin", res=0.008, wob=0)
    for e, h in ((1, pose["lh"]), (-1, pose["rh"])):
        sh = at(e * 0.138, 0.062, -0.008)
        h = A(h, float)
        el, h = ik(sh, h, 0.235, 0.225, pose.get("le" if e > 0 else "re", (e * 0.6, -0.6, -0.5)))
        limbs(o, [(sh, el, 0.053, 0.043, 0.03), (el, el + (h - el) * 0.80, 0.044, 0.040, 0.03)], "c_coat", res=0.009, wob=0)
        d = nz(h - el)
        o.lathe([(0.040, -0.016), (0.047, -0.010), (0.047, 0.012), (0.038, 0.016)], el + (h - el) * 0.80, "c_trim", 20, axis=d)
        u = nz(np.cross(d, pose.get("palm", (0, 0.2, 1))))
        v = np.cross(d, u)
        f = 0.55 if pose.get("fist") else 0
        limbs(o, [(el + (h - el) * 0.84, h + d * 0.025, 0.028, 0.030, 0.02), (h + d * 0.02 - u * 0.018, h + d * 0.055 - u * 0.046 + v * 0.012, 0.013, 0.010, 0.012)] + [(h + d * 0.040 + u * (j - 1.2) * 0.0165, h + d * (0.098 - 0.006 * abs(j - 1) - 0.035 * f) + u * (j - 1.2) * 0.021 + v * (0.012 + 0.05 * f), 0.0115, 0.0085, 0.007) for j in range(4)], "c_boot", res=0.0065, wob=0)
    for e, ft in ((1, pose["lf"]), (-1, pose["rf"])):
        hip = P + R @ A([e * 0.058, -0.03, 0])
        an = A(ft, float) + [0, 0.085, 0]
        kn, an = ik(hip, an, 0.41, 0.40, pose.get("lk" if e > 0 else "rk", (e * 0.12, 0, 1)))
        limbs(o, [(hip, kn, 0.082, 0.058, 0.04), (kn, kn + (an - kn) * 0.55, 0.058, 0.054, 0.03)], "c_pant", res=0.012, wob=0)
        limbs(o, [(kn + (an - kn) * 0.34, an, 0.063, 0.050, 0.03), (an + [0, -0.03, -0.02], an + A([e * 0.01, -0.045, 0.115]), 0.046, 0.040, 0.04)], "c_boot", res=0.011, wob=0)
        o.lathe([(0.062, -0.014), (0.071, 0.0), (0.062, 0.014)], kn + (an - kn) * 0.33, "c_trim", 22, axis=nz(kn - an))
    o.lathe([(0.052, 0.098), (0.080, 0.110), (0.084, 0.140), (0.060, 0.158), (0.046, 0.150)], C, "c_scarf", 26, axis=up)
    w = A([scarf_wind[0], scarf_wind[1], -0.45])
    for j in (0, 1):  # two scarf tails
        n, t = 40, np.linspace(0, 1, 40)
        c = at(0.03 - 0.02 * j, 0.125, -0.06) + np.outer(t, w * (0.78 - 0.18 * j)) + np.stack([t * 0, 0.055 * np.sin(t * 8 + j * 1.3) * t - 0.10 * t * t * (1 - scarf_wind[1]), 0.045 * np.sin(t * 7 + 1 + j)], 1)
        b = 0.040 * (0.75 + 0.5 * t)
        V = np.concatenate([c + np.stack([0 * t, b, 0.3 * b * np.sin(t * 9 + j)], 1), c - np.stack([0 * t, b, 0.3 * b * np.sin(t * 9 + j)], 1)])
        N = np.tile([0.1, 0.2, 1.0], (2 * n, 1))
        T = np.gradient(c, axis=0)
        N = np.cross(T, np.tile([0, 1.0, 0], (n, 1)))
        N = np.vstack([N, N]) / (np.linalg.norm(np.vstack([N, N]), axis=1, keepdims=True) + 1e-9)
        o.mesh(V, [f for i in range(n - 1) for f in ([i, i + n, i + 1], [i + 1, i + n, i + n + 1])], "c_scarf", N)
    return o.merge(), at(0, 0.305, 0.022), R
