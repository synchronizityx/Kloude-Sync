"""Posable anonymous human figures: IK + smooth-union SDF, meshed by marching cubes."""

import numpy as np
from .noise import fbA
from .scene import nz, rot


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def ik(a, b, l1, l2, pole):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    d = b - a
    L = np.linalg.norm(d)
    M = (l1 + l2) * 0.999
    if L > M:
        b = a + d / L * M
        d = b - a
        L = M
    u = d / L
    p = np.asarray(pole, float)
    p = p - u * np.dot(p, u)
    p = nz(p)
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    y = np.sqrt(max(0, l1 * l1 - x * x))
    return a + u * x + p * y, b


def human(
    s,
    mat,
    pos=(0, 0, 0),
    yaw=0,
    pelvis=(0, 0.95, 0),
    chest=None,
    head=None,
    look=(0, 0, 1),
    lh=(0.25, 0.82, 0.05),
    rh=(-0.25, 0.82, 0.05),
    lf=(0.11, 0, 0),
    rf=(-0.11, 0, 0),
    le=(0.4, -0.2, -1),
    re=(-0.4, -0.2, -1),
    kp=(0, 0, 1),
    suit=False,
    pack=False,
    res=0.011,
    scale=1.0,
    helm=None,
    hood=False,
    toe=(0, 0, 1),
    twist=0,
    lkp=None,
    rkp=None,
    R=None,
    build=1.0,
    outfit=None,
):
    """facing +z in local space; hands/feet are world-ish local targets (feet=ground contact).
    outfit: optional materials for head, hair, top, legs, shins, boots, gloves, pack (missing ones use mat).
    Returns world positions of head, hands (l, r) and chest."""
    P = np.array(pelvis, float)
    C = np.array(chest if chest is not None else P + [0, 0.42, 0], float)
    up = nz(C - P)
    side = nz(rot("y", twist) @ np.array([1.0, 0, 0]))
    side = nz(side - up * np.dot(side, up))
    HD = np.array(head if head is not None else C + up * 0.285 + np.array([0, 0, 0.015]), float)
    b = build
    q = 1.22 if suit else 1.0
    prim = []
    grp = []
    part = ["top"]
    tips = {}

    def cone(a, c, r1, r2, k=0.035):
        prim.append((np.asarray(a, float), np.asarray(c, float), r1, r2, k))
        grp.append(part[0])

    # torso (loose clothing, sloped shoulders)
    for sgn in (-1, 1):
        cone(
            P + side * 0.055 * sgn * b + up * 0.02,
            C + side * 0.085 * sgn * b - up * 0.02,
            0.128 * q * b,
            0.118 * q * b,
            0.05,
        )
        cone(
            C + side * 0.03 * sgn + up * 0.12,
            C + side * 0.155 * sgn * b + up * 0.045,
            0.060 * q,
            0.070 * q,
            0.05,
        )
        part[0] = "legs"
        cone(P + side * 0.05 * sgn, P + side * 0.085 * sgn - up * 0.07, 0.118 * q * b, 0.112 * q * b, 0.05)
        part[0] = "top"
    part[0] = "top" if suit else "head"
    cone(C + up * 0.08, HD - up * 0.05, 0.060 * q, 0.052 * q, 0.04)
    part[0] = "top"
    for sgn, hand, pole in ((1, lh, le), (-1, rh, re)):
        sh = C + side * 0.185 * sgn * b + up * 0.03
        el, ha = ik(sh, hand, 0.29, 0.265, pole)
        cone(sh, el, 0.066 * q * b, 0.055 * q * b, 0.045)
        cone(el, ha, 0.056 * q * b, 0.046 * q * b, 0.03)
        d = nz(ha - el)
        part[0] = "gloves"
        cone(ha, ha + d * 0.075, 0.037 * q, 0.031 * q, 0.012)
        part[0] = "top"
        tips[sgn] = ha + d * 0.05
    for sgn, ft, pp in ((1, lf, lkp), (-1, rf, rkp)):
        hip = P + side * 0.09 * sgn - up * 0.04
        ft = np.asarray(ft, float)
        an = ft + np.array([0, 0.09, 0])
        kn, an = ik(hip, an, 0.44, 0.43, pp if pp is not None else kp)
        part[0] = "legs"
        cone(hip, kn, 0.100 * q * b, 0.076 * q * b, 0.05)
        part[0] = "shins"
        cone(kn, an, 0.076 * q * b, 0.064 * q * b, 0.04)
        t = np.asarray(toe, float)
        g = an - np.array([0, 0.045, 0])
        part[0] = "boots"
        cone(g - t * 0.05, g + t * 0.15, 0.050 * q, 0.042 * q, 0.02)
    A = np.array([[min(p[0][k], p[1][k]) for k in range(3)] for p in prim]).min(0) - 0.3
    B = np.array([[max(p[0][k], p[1][k]) for k in range(3)] for p in prim]).max(0) + 0.32
    L = nz(look)

    def fn(X, Y, Z):
        d = None
        for a, c, r1, r2, k in prim:
            v = c - a
            l = max(1e-9, np.dot(v, v))
            t = np.clip(((X - a[0]) * v[0] + (Y - a[1]) * v[1] + (Z - a[2]) * v[2]) / l, 0, 1)
            e = np.sqrt((X - a[0] - t * v[0]) ** 2 + (Y - a[1] - t * v[1]) ** 2 + (Z - a[2] - t * v[2]) ** 2) - (
                r1 + (r2 - r1) * t
            )
            d = e if d is None else smin(d, e, k)
        # head: ellipsoid with slight forward
        hx, hy, hz = X - HD[0], Y - HD[1], Z - HD[2]
        f = hx * L[0] + hy * L[1] + hz * L[2]
        if suit or helm:
            e = np.sqrt(hx**2 + (hy * 0.95) ** 2 + hz**2) - 0.150
            d = smin(d, e, 0.02)
        else:
            u = np.cross(L, [1, 0, 0]) if abs(L[1]) > 0.9 else np.array([0, 1, 0]) - L * L[1]
            u = nz(u)
            w = hx * u[0] + hy * u[1] + hz * u[2]
            o2 = np.maximum(0, hx**2 + hy**2 + hz**2 - f * f - w * w)
            e = np.sqrt((f / 1.18) ** 2 + (w / 1.38) ** 2 + o2 / 0.98) - 0.082
            d = smin(d, e, 0.025)
            j = (
                np.sqrt(
                    (hx - L[0] * 0.035 + u[0] * 0.06) ** 2
                    + (hy - L[1] * 0.035 + u[1] * 0.06) ** 2
                    + (hz - L[2] * 0.035 + u[2] * 0.06) ** 2
                )
                - 0.058
            )
            d = smin(d, j, 0.03)
        if pack:
            bk = nz(np.cross(side, up))
            o = C - bk * 0.21 - up * 0.10
            x = np.abs((X - o[0]) * side[0] + (Y - o[1]) * side[1] + (Z - o[2]) * side[2]) - 0.14
            y = np.abs((X - o[0]) * up[0] + (Y - o[1]) * up[1] + (Z - o[2]) * up[2]) - 0.21
            z = np.abs((X - o[0]) * bk[0] + (Y - o[1]) * bk[1] + (Z - o[2]) * bk[2]) - 0.07
            e = (
                np.sqrt(np.maximum(x, 0) ** 2 + np.maximum(y, 0) ** 2 + np.maximum(z, 0) ** 2)
                + np.minimum(np.maximum(x, np.maximum(y, z)), 0)
                - 0.03
            )
            d = smin(d, e, 0.02)
        return d - 0.010 * (
            fbA((X * 9).astype(np.float32), (Y * 5).astype(np.float32), (Z * 9).astype(np.float32), 2) - 0.5
        ) * (Y < HD[1] - 0.13)

    RR = rot("y", yaw) if R is None else R
    pick = None
    if outfit:
        names = ["head", "hair", "top", "legs", "boots", "gloves", "pack", "shins"]
        if "skins" in outfit:  # stable per-person choice from where they stand
            w = int(abs(pos[0] * 7.3 + pos[2] * 3.1) * 10) % 4
            outfit = {"head": outfit["skins"][w], "hair": outfit["hairs"][(w * 3 + 1) % 4], **outfit}
        outfit = {"shins": outfit.get("legs", mat), **outfit}

        def pick(c):
            best = np.full(len(c), 9.0)
            lab = np.full(len(c), 2)
            for (a, e, r1, r2, k), g in zip(prim, grp):
                v = e - a
                u = np.clip((c - a) @ v / max(1e-9, v @ v), 0, 1)
                d = np.linalg.norm(c - a - u[:, None] * v, axis=1) - (r1 + (r2 - r1) * u)
                m = d < best
                best[m] = d[m]
                lab[m] = names.index(g)
            h = c - HD
            m = np.linalg.norm(h, axis=1) - (0.150 if suit or helm else 0.098) < best
            lab[m] = 0
            f, w = h @ L, h[:, 1]
            lab[m & (f * 0.9 - w * 0.75 < 0.005) & (not (suit or helm))] = 1
            if pack:
                bk = nz(np.cross(side, up))
                lab[
                    ((c - C) @ bk < -0.135 * q) & (np.abs((c - C) @ side) < 0.19) & (np.abs((c - C) @ up + 0.1) < 0.26)
                ] = 6
            return lab, [outfit.get(n, mat) for n in names]

    s.sdf(fn, A, B, res, mat, R=RR * 1.0, c=pos, sc=scale, pick=pick)
    W = lambda p: np.asarray(pos) + scale * (RR @ np.asarray(p, float))
    return dict(head=W(HD), l=W(tips[1]), r=W(tips[-1]), chest=W(C))


def limbs(s, prims, mat, pos=(0, 0, 0), yaw=0, res=0.012, scale=1.0, R=None, wob=0.01):
    """Any creature or object from tapered limbs: prims = (a, b, r1, r2, blend). Metres, +z forward."""
    pr = [(np.asarray(a, float), np.asarray(b, float), r1, r2, k) for a, b, r1, r2, k in prims]
    m = max(max(p[2], p[3]) for p in pr) + 0.08
    A = np.array([np.minimum(p[0], p[1]) for p in pr]).min(0) - m
    B = np.array([np.maximum(p[0], p[1]) for p in pr]).max(0) + m

    def fn(X, Y, Z):
        d = None
        for a, c, r1, r2, k in pr:
            v = c - a
            t = np.clip(((X - a[0]) * v[0] + (Y - a[1]) * v[1] + (Z - a[2]) * v[2]) / max(1e-9, v @ v), 0, 1)
            e = np.sqrt((X - a[0] - t * v[0]) ** 2 + (Y - a[1] - t * v[1]) ** 2 + (Z - a[2] - t * v[2]) ** 2)
            e = e - (r1 + (r2 - r1) * t)
            d = e if d is None else smin(d, e, k)
        if wob:
            f = lambda q, g: (q * g).astype(np.float32)
            d = d - wob * (fbA(f(X, 9), f(Y, 5), f(Z, 9), 2) - 0.5)
        return d

    s.sdf(fn, A, B, res, mat, R=rot("y", yaw) if R is None else R, c=pos, sc=scale)
