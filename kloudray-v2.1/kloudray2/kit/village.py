"""Small buildings and street furniture, built from parameters: houses, towers, trees, lamp posts, fences, garlands.
Front faces +z. Everything takes material names, so the same house can be brick, porcelain or clay."""

import numpy as np
from .scene import nz, rot
from .props import ball

A = np.array


def window(o, c, w, h, glass, trim, R=None, cross=(1, 1), arch=False, sill=True, depth=0.05, shutters=None):
    """Lit window with frame and bars. c = centre on the wall surface, facing +z before R."""
    R = np.eye(3) if R is None else R
    P = lambda x, y, z: A(c, float) + R @ A([x, y, z], float)
    o.box(P(0, 0, 0), (w, h, depth * 0.35), glass, R)
    if arch:
        n = 10
        a = np.linspace(0, np.pi, n)
        v = [P(w * np.cos(q), h + w * np.sin(q), depth * 0.3) for q in a]
        o.mesh(v + [P(0, h, depth * 0.3)], [[i, i + 1, n] for i in range(n - 1)], glass)
        o.tube([P((w + 0.02) * np.cos(q), h + (w + 0.02) * np.sin(q), depth * 0.6) for q in a], depth * 0.55, trim, 6)
    else:
        o.box(P(0, h + depth * 0.5, depth * 0.4), (w + depth, depth * 0.6, depth * 0.8), trim, R)
    for e in (-1, 1):
        o.box(P(e * (w + depth * 0.4), 0, depth * 0.4), (depth * 0.5, h + depth * 0.4, depth * 0.7), trim, R)
    for i in range(cross[0]):
        o.box(P(-w + 2 * w * (i + 1) / (cross[0] + 1), 0, depth * 0.4), (depth * 0.28, h, depth * 0.45), trim, R)
    for i in range(cross[1]):
        o.box(P(0, -h + 2 * h * (i + 1) / (cross[1] + 1), depth * 0.4), (w, depth * 0.28, depth * 0.45), trim, R)
    if sill:
        o.box(P(0, -h - depth * 0.6, depth), (w + depth * 1.8, depth * 0.6, depth * 1.7), trim, R)
    if shutters:
        for e in (-1, 1):
            o.box(P(e * (w * 1.5 + depth * 1.3), 0, depth * 0.3), (w * 0.48, h, depth * 0.4), shutters, R)


def door(o, c, w, h, mat, trim, knob=None, R=None, arch=True, step=None):
    R = np.eye(3) if R is None else R
    P = lambda x, y, z: A(c, float) + R @ A([x, y, z], float)
    o.box(P(0, h / 2, 0), (w, h / 2, 0.03), mat, R)
    if arch:
        a = np.linspace(0, np.pi, 10)
        o.mesh([P(w * np.cos(q), h + w * 0.8 * np.sin(q), 0.03) for q in a] + [P(0, h, 0.03)], [[i, i + 1, 10] for i in range(9)], mat)
        o.tube([P(w + 0.02, 0, 0.03), P(w + 0.02, h, 0.03)] + [P((w + 0.02) * np.cos(q), h + (w * 0.8 + 0.02) * np.sin(q), 0.03) for q in a[1:-1]] + [P(-w - 0.02, h, 0.03), P(-w - 0.02, 0, 0.03)], 0.04, trim, 6)
    else:
        for e in (-1, 1):
            o.box(P(e * (w + 0.03), h / 2, 0.02), (0.04, h / 2 + 0.04, 0.05), trim, R)
        o.box(P(0, h + 0.04, 0.02), (w + 0.09, 0.05, 0.06), trim, R)
    for e in (-0.5, 0.5):
        o.box(P(e * w, h * 0.3, 0.035), (w * 0.34, h * 0.2, 0.01), trim if knob is None else mat, R)
    if knob:
        ball(o, P(w * 0.75, h * 0.48, 0.06), 0.035, knob, 10)
    if step:
        for i in range(2):
            o.box(P(0, 0.05 - 0.07 * i, 0.16 + 0.14 * i), (w + 0.14 + 0.08 * i, 0.05, 0.16), step, R, bev=0.015)


def gable(o, w, d, h, rise, roof, wall, over=0.22, thick=0.09, along="z", sag=0.0, rows=0, lip=None):
    """Pitched roof and its two end walls. along = direction of the ridge."""
    W, D = (w, d) if along == "z" else (d, w)
    R = np.eye(3) if along == "z" else rot("y", 90)
    P = lambda x, y, z: R @ A([x, y, z], float)
    for e in (-1, 1):
        o.mesh([P(-W, h, e * D), P(W, h, e * D), P(0, h + rise, e * D)], [[0, 1, 2]], wall)
    k = over / W
    n = max(2, rows + 1)
    for e in (-1, 1):
        t = np.linspace(0, 1, n)
        for a, b in zip(t, t[1:]):
            y = lambda q: h + rise * (1 - q) - sag * 4 * q * (1 - q) - rise * k * q
            x0, x1 = a * (W + over), b * (W + over)
            lift = thick * 0.55 if rows else 0
            o.hull(A([P(e * x, yy + dy, z) for x, yy in ((x0, y(a)), (x1 + (0.02 if rows else 0), y(b) + lift)) for dy in (0.01, thick) for z in (-D - over, D + over)]), roof)
    o.tube([P(0, h + rise + thick * 0.9, -D - over), P(0, h + rise + thick * 0.9, D + over)], thick * 0.75, lip or roof, 8)
    return h + rise


def house(s, w=1.2, d=1.0, h=2.0, wall="wall", roof="roof", trim="trim", glass="win", door_mat="door", knob=None, rise=1.1, along="x", floors=2, cols=2, arch=False, timber=None, chimney=None, smoke=None,
          step=None, shutters=None, bay=False, awning=None, sign=None, rows=5, over=0.2, dormer=False, seed=0, plinth=None, dark=None, lit=1.0, wsize=(0.17, 0.24)):
    """One house as its own group, standing on y = 0, front at +z. w, d are half sizes."""
    q = np.random.default_rng(seed)
    o = s.sub()
    o.box((0, h / 2, 0), (w, h / 2, d), wall)
    top = gable(o, w, d, h, rise, roof, wall, along=along, over=over, rows=rows, lip=trim)
    if plinth:
        o.box((0, 0.10, 0), (w + 0.05, 0.11, d + 0.05), plinth, bev=0.02)
    o.box((0, h - 0.03, 0), (w + 0.05, 0.05, d + 0.05), trim)
    fh = h / floors
    dx = q.choice([-1, 0, 1]) * w * 0.5 if cols > 1 else 0
    door(o, (dx, 0, d + 0.01), 0.24, min(0.72, fh * 0.62), door_mat, trim, knob, arch=arch or q.random() < 0.5, step=step)
    g = lambda: glass if dark is None or q.random() < lit else dark
    for f in range(floors):
        y = f * fh + fh * 0.58
        xs = np.linspace(-w, w, cols + 2)[1:-1]
        for x in xs:
            if f == 0 and abs(x - dx) < 0.48:
                continue
            window(o, (x, y, d + 0.01), *wsize, g(), trim, arch=arch and f > 0, shutters=shutters if cols < 3 else None)
        for e in (-1, 1):
            zs = np.linspace(-d, d, 2 + max(1, int(d / 0.6)))[1:-1]
            for z in zs:
                window(o, (e * (w + 0.01), y, z), *wsize, g(), trim, R=rot("y", 90 * e), arch=arch and f > 0)
        if timber:
            o.box((0, f * fh, d + 0.015), (w, 0.045, 0.03), timber) if f else None
            for e in (-1, 1):
                o.box((e * (w + 0.015), f * fh, 0), (0.03, 0.045, d), timber) if f else None
    if timber:
        for x in np.linspace(-w, w, cols + 3):
            o.box((x, h / 2, d + 0.015), (0.04, h / 2, 0.03), timber)
        for x in (-1, 1):
            o.box((x * w * 0.72, h * 0.75, d + 0.02), (0.035, fh * 0.42, 0.025), timber, rot("z", 32 * x))
    if along == "z":  # gable faces the street
        window(o, (0, h + rise * 0.34, d + 0.01), wsize[0], wsize[1] * 0.8, g(), trim, arch=True)
    if dormer and along == "x":
        for x in ([-0.45 * w, 0.45 * w] if w > 0.9 else [0]):
            z = d * 0.62
            y = h + rise * 0.20
            o.box((x, y + 0.18, z - 0.12), (0.24, 0.26, 0.3), wall)
            o.hull(A([(x + e * 0.32, y + 0.42, z + g_) for e in (-1, 1) for g_ in (-0.5, 0.26)] + [(x, y + 0.72, z + g_) for g_ in (-0.5, 0.26)]), roof)
            window(o, (x, y + 0.18, z + 0.19), 0.12, 0.16, g(), trim, sill=False)
    if chimney:
        cx, cz = w * 0.55 * q.choice([-1, 1]), -d * 0.2
        o.box((cx, h + rise * 0.75, cz), (0.15, rise * 0.62, 0.15), chimney)
        o.box((cx, h + rise * 1.38, cz), (0.19, 0.05, 0.19), trim)
        if smoke:
            for i in range(9):
                ball(o, (cx + 0.10 * i * q.uniform(0.3, 1), h + rise * 1.5 + i * 0.19, cz + 0.05 * i), 0.07 + 0.022 * i, smoke, 10)
    if bay:
        bx = -dx if dx else w * 0.5
        o.lathe([(0.36, 0.12), (0.36, 0.85), (0.44, 0.88), (0.05, 1.15)], (bx, 0, d), trim, 6)
        for a in (-60, 0, 60):
            R = rot("y", a)
            window(o, A([bx, 0.5, d]) + R @ A([0, 0, 0.325]), 0.12, 0.24, g(), trim, R=R, cross=(1, 1), sill=False)
    if awning:
        y0, n = fh * 0.95, 9
        for i in range(n):
            x0, x1 = -w * 0.9 + i * 1.8 * w / n, -w * 0.9 + (i + 1) * 1.8 * w / n
            o.hull(A([(x, y, z) for x in (x0, x1) for y, z in ((y0, d + 0.02), (y0 + 0.03, d + 0.02), (y0 - 0.26, d + 0.5), (y0 - 0.23, d + 0.5), (y0 - 0.36, d + 0.5))]), awning[i % 2])
    if sign:
        o.box((w * 0.8, fh * 1.05, d + 0.32), (0.03, 0.025, 0.3), trim)
        o.lathe([(0, -0.02), (0.18, -0.02), (0.18, 0.02), (0, 0.02)], (w * 0.8, fh * 1.05 - 0.26, d + 0.42), sign, 18, axis=(1, 0, 0))
    return o.merge()


def tower(s, r=0.6, h=3.4, wall="wall", roof="roof", trim="trim", glass="win", rise=1.7, seg=8, clock=None, hands=None, ball_top=None, floors=3, flare=0.15):
    o = s.sub()
    o.lathe([(r * 1.08, 0), (r * 1.08, 0.2), (r, 0.24), (r, h - 0.2), (r * 1.14, h - 0.08), (r * 1.14, h)], (0, 0, 0), wall, seg)
    o.lathe([(r * 1.3, h), (r * 1.28, h + 0.06), (r * (0.72 + flare), h + rise * 0.28), (r * 0.25, h + rise * 0.72), (0.02, h + rise)], (0, 0, 0), roof, seg)
    ap = r * np.cos(np.pi / seg)
    for f in range(floors):
        for k in range(seg):
            if (k + f) % 2 == 0:
                R = rot("y", 360 / seg * (k + 0.5) + 90)
                window(o, R @ A([0, 0, ap + 0.01]) + [0, h * 0.28 + f * (h - 1.2) / max(1, floors - 1) * 0.72, 0], r * 0.17, r * 0.34, glass, trim, R=R, cross=(0, 1), arch=True, sill=False, depth=min(0.05, r * 0.07))
    if clock:
        for k in range(seg):
            R = rot("y", 360 / seg * (k + 0.5) + 90)
            c = R @ A([0, 0, ap + 0.005]) + [0, h - r * 0.75, 0]
            o.lathe([(0, 0.02), (r * 0.34, 0.02), (r * 0.34, 0)], c, clock, 20, axis=R @ A([0, 0, 1.0]))
            for a, l in ((40, 0.16), (160, 0.22)):
                o.tube([c + R @ A([0, 0, 0.028]), c + R @ A([np.sin(np.radians(a)) * r * l * 1.3, np.cos(np.radians(a)) * r * l * 1.3, 0.028])], r * 0.022, hands or trim, 5)
    if ball_top:
        ball(o, (0, h + rise + 0.05, 0), 0.09, ball_top, 12)
    return o.merge()


def brush_tree(s, h=1.6, r=0.5, mat="pine", trunk="trunk", layers=7, seed=0, tips=None, n=34, droop=0.35):
    """Conifer made of needle-like cones. tips: material for ornament balls."""
    q = np.random.default_rng(seed)
    o = s.sub()
    o.cyl((0, 0, 0), (0, h * 0.25, 0), r * 0.13, trunk, 8)
    for l in range(layers):
        t = l / layers
        y, R = h * (0.14 + 0.80 * t), r * (1 - t) ** 0.9 + 0.03
        k = max(9, int(n * (1 - t * 0.7)))
        for i in range(k):
            a = 6.283 * (i + q.random()) / k
            d = A([np.cos(a), -droop + 0.15 * q.normal(), np.sin(a)])
            b = A([0, y + h * 0.10, 0])
            L = R * q.uniform(0.85, 1.12)
            o.tube([b, b + d * L * 0.55 + [0, 0.03 * h, 0], b + d * L], [0.055 * h * (1 - t * 0.5), 0.045 * h * (1 - t * 0.5), 0.004], mat, 5, cap=False)
            if tips and q.random() < 0.16:
                ball(o, b + d * L * 0.95, 0.035 * h ** 0.5, tips[q.integers(len(tips))], 8)
    o.lathe([(0.10 * h, h * 0.86), (0.05 * h, h * 0.93), (0.0, h * 1.04)], (0, 0, 0), mat, 7)
    return o.merge()


def lamp_post(s, h=1.7, post="iron", light="lamp", cap=None):
    o = s.sub()
    o.lathe([(0.11, 0), (0.11, 0.08), (0.05, 0.16), (0.03, 0.3), (0.025, h - 0.3), (0.05, h - 0.28), (0.03, h - 0.24)], (0, 0, 0), post, 10)
    o.lathe([(0.03, h - 0.24), (0.075, h - 0.20), (0.10, h), (0, h + 0.01)], (0, 0, 0), light, 6)
    o.lathe([(0.13, h), (0.05, h + 0.09), (0.0, h + 0.17)], (0, 0, 0), cap or post, 6)
    return o.merge()


def swag(s, a, b, sag, wire, bulbs, n=14, r=0.012, size=0.045, drop=0.05):
    """String of lights between two points."""
    t = np.linspace(0, 1, 24)[:, None]
    f = lambda t: A(a, float) * (1 - t) + A(b, float) * t - A([0, 1, 0]) * sag * 4 * t * (1 - t)
    s.tube(f(t), r, wire, 5)
    for i in range(n):
        p = f(np.array([(i + 0.5) / n]))
        ball(s, p - [0, drop, 0], (size * 0.8, size * 1.15, size * 0.8), bulbs[i % len(bulbs)], 9)


def fence(s, pts, mat, h=0.32, gap=0.13):
    for a, b in zip(pts, pts[1:]):
        a, b = A(a, float), A(b, float)
        L = np.linalg.norm(b - a)
        R = rot("y", -np.degrees(np.arctan2(b[2] - a[2], b[0] - a[0])))
        for y in (0.3, 0.75):
            s.box((a + b) / 2 + [0, h * y, 0], (L / 2, 0.014, 0.01), mat, R)
        for i in range(int(L / gap)):
            p = a + (b - a) * (i + 0.5) / int(L / gap)
            s.hull(A([p + R @ A([x, y, z]) for x, y in ((-0.025, 0), (0.025, 0), (-0.025, h * 0.9), (0.025, h * 0.9), (0, h * 1.05)) for z in (-0.012, 0.012)]), mat)
