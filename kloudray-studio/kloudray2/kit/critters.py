"""Simple original creatures for clay, toy and storybook scenes: bodies from soft lumps, big eyes, hats, mouths."""

import numpy as np
from .scene import nz, rot
from .props import ball
from .figures import limbs

A = np.array


def lump(o, prims, mat, res=0.03, wob=0.006):
    """Soft blob from capsules: (start, end, radius1, radius2, blend)."""
    limbs(o, prims, mat, res=res, wob=wob)


def eyes(o, c, gap, r, look=(0, 0, 1), white="eyew", pupil="eyeb", lid=None, lids=0.35, k=0.52, one=False):
    """A pair of eyes at c, facing +z. lids: 0 wide open, 1 shut."""
    d = nz(look)
    for e in ((0,) if one else (-1, 1)):
        p = A(c, float) + [e * gap, 0, 0]
        ball(o, p, r, white, 22)
        ball(o, p + d * r * 0.62, r * k, pupil, 16)
        ball(o, p + d * r * 1.02 + A([-0.22, 0.30, 0]) * r, r * 0.13, white, 8)
        if lid and lids > 0:
            a = np.linspace(0.02, np.pi * 0.5, 7)
            R = rot("x", -62 + 118 * lids)
            v = [p + R @ A([r * 1.13 * np.cos(t) * np.sin(q), r * 1.13 * np.sin(t), r * 1.13 * np.cos(t) * np.cos(q)]) for t in np.linspace(0, np.pi / 2, 7) for q in np.linspace(-np.pi / 2, np.pi / 2, 13)]
            o.mesh(v, [f for i in range(6) for j in range(12) for f in ([i * 13 + j, i * 13 + j + 1, i * 13 + j + 13], [i * 13 + j + 1, i * 13 + j + 14, i * 13 + j + 13])], lid, [nz(q - p) for q in v])


def smile(o, c, w, mat, curve=0.35, r=0.022, tilt=0.0, depth=0.1):
    t = np.linspace(-1, 1, 11)
    o.tube([A(c) + [w * q, -curve * w * (1 - q * q) + tilt * q * w, -depth * w * q * q] for q in t], r * (1 - 0.45 * np.abs(t) ** 3), mat, 8)
