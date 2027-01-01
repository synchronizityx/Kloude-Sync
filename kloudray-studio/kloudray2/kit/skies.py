"""Storybook clouds and small sky things."""

import numpy as np
from .props import ball


def cumulus(s, c, w, h, mat, seed=0, n=130, depth=0.5):
    """Tower of cloud with a flat base. c = middle of the base."""
    q = np.random.default_rng(seed)
    o = s.sub()
    for i in range(n):
        t = q.random() ** 1.3
        sp = (1 - t) ** 0.8 * (0.55 + 0.45 * np.sin(t * 9 + seed) ** 2) + 0.08
        a = q.uniform(-1, 1) * sp
        r = w * (0.07 + 0.13 * q.random() ** 1.6) * (1.15 - 0.45 * t)
        ball(o, (c[0] + a * w, c[1] + h * t * (1 - 0.35 * a * a / (sp * sp + 1e-3)) + r * 0.25, c[2] + q.uniform(-1, 1) * w * depth * sp), (r * 1.15, r * 0.92, r), mat, 16)
    o.merge()
    s.add(o, whole=True)
