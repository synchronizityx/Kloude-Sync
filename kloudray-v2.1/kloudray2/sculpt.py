"""Hand-made wobble for real geometry: splits big flat faces, then pushes every corner around with smooth noise.
Shared corners always move together, so nothing tears."""

import numpy as np
from .kit.noise import fbA


def split(scene, longest, most=900000):
    """Cut edges longer than `longest` in half until none are left. Neighbours agree on every cut, so no gaps open."""
    t, n, l = (np.concatenate(q).reshape(-1, 3, 3) for q in (scene.t, scene.n, scene.l))
    i, o = np.concatenate(scene.i), np.concatenate(scene.o)
    for _ in range(7):
        e = np.linalg.norm(t - np.roll(t, -1, 1), axis=2) > longest  # edge k runs from corner k to k+1
        c = e.sum(1)
        if not c.any() or len(t) + c.sum() > most:
            break
        P = []
        keep = c == 0
        P.append([a[keep] for a in (t, n, l, i, o)])
        for k in range(3):
            r = (k, (k + 1) % 3, (k + 2) % 3)
            one = (c == 1) & e[:, k]
            two = (c == 2) & ~e[:, k]
            for m, tri in ((one, ((0, 3, 2), (3, 1, 2))), (two, ((1, 4, 3) if 0 else (0, 1, 4), (0, 4, 5), (5, 4, 2)))):
                if not m.any():
                    continue
                V = []
                for a in (t, n, l):
                    b = a[m][:, r]
                    V.append(np.concatenate([b, (b + np.roll(b, -1, 1)) / 2], 1))  # 3: mid 0-1, 4: mid 1-2, 5: mid 2-0
                for f in tri:
                    P.append([v[:, f] for v in V] + [i[m], o[m]])
        m = c == 3
        if m.any():
            V = [np.concatenate([a[m], (a[m] + np.roll(a[m], -1, 1)) / 2], 1) for a in (t, n, l)]
            for f in ((0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)):
                P.append([v[:, f] for v in V] + [i[m], o[m]])
        t, n, l, i, o = (np.concatenate([p[k] for p in P]) for k in range(5))
    scene.t, scene.n, scene.l = ([q.reshape(-1, 9).astype(np.float32)] for q in (t, n, l))
    scene.i, scene.o = [i], [o]


def lumps(scene, amount, size=1.0, skip=()):
    """Push corners by up to about `amount` metres. size: 1 = lumps the width of a hand on a one-metre figure."""
    t = np.concatenate(scene.t).reshape(-1, 3)
    n = np.concatenate(scene.n).reshape(-1, 3)
    f = lambda p, k, w: fbA(*((p * w / size + k * 7.13)[:, j].astype(np.float32) for j in range(3)), 2) - 0.5

    def move(p):
        return np.stack([f(p, k, 1.1) * 1.3 + f(p, k + 3, 4.3) * 0.42 for k in range(3)], 1) * amount

    d = move(t)
    h = 0.02
    J = np.stack([(move(t + h * np.eye(3)[k]) - d) / h for k in range(3)], 2)  # how the push changes across the surface
    m = n - np.einsum("nij,ni->nj", J, n)
    m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-9
    still = np.repeat(np.isin(np.concatenate(scene.i), [scene.names[q] for q in skip if q in scene.names]), 3)
    scene.t = [np.where(still[:, None], t, t + d).reshape(-1, 9).astype(np.float32)]
    scene.n = [np.where(still[:, None], n, m).reshape(-1, 9).astype(np.float32)]
