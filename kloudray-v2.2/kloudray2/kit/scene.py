"""Scene container: materials, meshes, primitives, SDF->mesh, binary scene writer.

Same building calls as Kloudray V1, plus: mat(tex=...) names a surface texture, and every part gets an object number
and keeps its own un-moved coordinates so the style plugins can outline and texture it."""

import struct
import numpy as np
from skimage import measure

nz = lambda v: np.asarray(v, float) / max(1e-9, np.linalg.norm(v))


class Scene:
    def __init__(s):
        s.m = []
        s.t = []
        s.n = []
        s.i = []
        s.o = []  # object number per triangle
        s.l = []  # object-space corners per triangle
        s.names = {}
        s.tex = {}  # material name -> texture request
        s.count = 0
        s.smooth = False  # True: round parts made with lathe() shade smoothly

    def mat(
        s, name, a, b=None, e=(0, 0, 0), rough=0.6, f0=0.04, metal=0, scale=0, bump=0, contrast=1.5, strat=0, trans=0,
        tex=None, tscale=2.0, tbump=1.0, tint=None, round=0, sss=0, ior=0, coat=0,
    ):
        """tex: surface texture used only by styles that ask for textures (see textures.py). tscale: metres per repeat.
        round: edge radius in metres. sss: how far light travels inside (clay, skin, porcelain), in metres. coat: glossy
        layer, 0 to 1. ior: above 1 makes it glass (1.5) or ice (1.31), a = tint, coat = how strongly it tints."""
        b = a if b is None else b
        s.names[name] = len(s.m)
        s.m.append([*a, *b, *e, rough, f0, metal, scale, bump, contrast, strat, trans, 0, tscale, tbump, len(s.m) % 17, round, sss, ior, coat])
        if tex:
            s.tex[name] = (tex, tint)
        return name

    def mesh(s, v, f, mat, normals=None, local=None):
        v = np.asarray(v, np.float32)
        f = np.asarray(f)
        t = v[f]
        if normals is None:
            n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
            n = np.repeat(n[:, None], 3, 1)
        else:
            n = np.asarray(normals, np.float32)[f]
        s.t.append(t.reshape(-1, 9).astype(np.float32))
        s.n.append(n.reshape(-1, 9).astype(np.float32))
        s.i.append(np.full(len(f), s.names[mat], np.int32))
        s.l.append((v if local is None else np.asarray(local, np.float32))[f].reshape(-1, 9).astype(np.float32))
        s.count += 1
        s.o.append(np.full(len(f), s.count, np.int32))

    def sub(s):
        """Empty scene sharing this one's materials; build a prop in it, then place copies with add()."""
        o = Scene()
        o.m, o.names, o.tex, o.smooth = s.m, s.names, s.tex, s.smooth
        return o

    def add(s, o, pos=(0, 0, 0), yaw=0, scale=1.0, R=None, remap=None, whole=False):
        """whole=True: count everything in o as one part, so styles do not outline its pieces (smoke, clouds, bushes)."""
        R = rot("y", yaw) if R is None else R
        sc = np.broadcast_to(np.asarray(scale, float), (3,))
        base = s.count
        s.count += o.count
        s.o += [np.full(len(q), base + 1, np.int32) if whole else q + base for q in o.o]
        s.l += [(q.reshape(-1, 3) * sc).reshape(-1, 9).astype(np.float32) for q in o.l]
        for t, n, i in zip(o.t, o.n, o.i):
            s.t.append((((t.reshape(-1, 3) * sc) @ R.T) + np.asarray(pos)).reshape(-1, 9).astype(np.float32))
            s.n.append(((n.reshape(-1, 3) / sc) @ R.T).reshape(-1, 9).astype(np.float32))
            if remap:
                i = i.copy()
                for a, b in remap.items():
                    i = np.where(i == s.names[a], s.names[b], i)
            s.i.append(i.astype(np.int32))

    def merge(s):
        """Join parts into one array each (faster when a prop is placed many times)."""
        s.t, s.n, s.i, s.o, s.l = [[np.concatenate(q)] for q in (s.t, s.n, s.i, s.o, s.l)]
        return s

    def quad(s, a, b, c, d, mat):
        s.mesh([a, b, c, d], [[0, 1, 2], [0, 2, 3]], mat)

    def box(s, c, h, mat, R=None, bev=0.0):
        """centre, half sizes; bevelled via chamfer"""
        h = np.asarray(h, float)
        b = min(bev, h.min() * 0.9)
        pts = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    q = np.array([sx, sy, sz])
                    if b <= 0:
                        pts.append(q * h)
                    else:
                        for a in range(3):
                            k = h - b
                            k = k.copy()
                            k[a] = h[a]
                            pts.append(q * k)
        from scipy.spatial import ConvexHull

        s.hull(np.array(pts), mat, R, c)

    def hull(s, p, mat, R=None, c=(0, 0, 0)):
        from scipy.spatial import ConvexHull

        p = np.asarray(p, float)
        H = ConvexHull(p, qhull_options="QJ")
        f = H.simplices.copy()
        cen = p.mean(0)
        for k, (a, b, d) in enumerate(f):
            if np.dot(np.cross(p[b] - p[a], p[d] - p[a]), p[a] - cen) < 0:
                f[k] = [a, d, b]
        q = p + np.abs(p).max(0) if R is not None else p + np.asarray(c)
        if R is not None:
            p = p @ np.asarray(R).T
        s.mesh(p + np.asarray(c), f, mat, local=q)

    def tube(s, pts, r, mat, seg=14, cap=True):
        pts = np.asarray(pts, float)
        n = len(pts)
        r = np.broadcast_to(r, (n,)).astype(float)
        T = np.gradient(pts, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
        u = np.cross(T[0], [0, 1, 0])
        u = np.cross(T[0], [1, 0, 0]) if np.linalg.norm(u) < 0.1 else u
        u /= np.linalg.norm(u)
        V = []
        NN = []
        a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        for k in range(n):
            u = u - T[k] * np.dot(u, T[k])
            u /= np.linalg.norm(u)
            w = np.cross(T[k], u)
            d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w
            V.append(pts[k] + d * r[k])
            NN.append(d)
        V = np.concatenate(V)
        NN = np.concatenate(NN)
        F = []
        for k in range(n - 1):
            for j in range(seg):
                a0 = k * seg + j
                a1 = k * seg + (j + 1) % seg
                F += [[a0, a1, a0 + seg], [a1, a1 + seg, a0 + seg]]
        s.mesh(V, F, mat, NN)
        if cap:
            for k in (0, n - 1):
                r0 = V[k * seg : (k + 1) * seg]
                s.mesh(np.vstack([r0, pts[k]]), [[j, (j + 1) % seg, seg] for j in range(seg)], mat)

    def cyl(s, a, b, r, mat, seg=24):
        s.tube([a, b], r, mat, seg)

    def lathe(s, prof, c, mat, seg=40, axis=(0, 1, 0)):
        ax = nz(axis)
        u = np.cross(ax, [1, 0, 0]) if abs(ax[0]) < 0.9 else np.cross(ax, [0, 0, 1])
        u = nz(u)
        w = np.cross(ax, u)
        prof = np.asarray(prof, float)
        a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        V = np.concatenate(
            [np.asarray(c) + ax * h + r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w) for r, h in prof]
        )
        F = []
        for k in range(len(prof) - 1):
            for j in range(seg):
                a0 = k * seg + j
                a1 = k * seg + (j + 1) % seg
                F += [[a0, a1, a0 + seg], [a1, a1 + seg, a0 + seg]]
        if not s.smooth:
            s.mesh(V, F, mat)
            return
        # one ring of corners per side of each step, so hard steps stay crisp and round ones shade smoothly
        d = np.diff(prof, axis=0)
        d = np.stack([d[:, 1], -d[:, 0]], 1)
        d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12
        V2, N2, F2 = [], [], []
        rad = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w
        for k in range(len(d)):
            for e, q in ((k, k - 1), (k + 1, k + 1)):
                n = d[k] + (d[q] if 0 <= q < len(d) and d[q] @ d[k] > 0.75 else 0)
                V2.append(V[e * seg : (e + 1) * seg])
                N2.append(nz(n)[0] * rad + nz(n)[1] * ax)
            for j in range(seg):
                a0, a1 = 2 * k * seg + j, 2 * k * seg + (j + 1) % seg
                F2 += [[a0, a1, a0 + seg], [a1, a1 + seg, a0 + seg]]
        s.mesh(np.concatenate(V2), F2, mat, np.concatenate(N2))

    def sdf(s, fn, lo, hi, res, mat, R=None, c=(0, 0, 0), sc=1.0, pick=None):
        lo = np.asarray(lo, float)
        hi = np.asarray(hi, float)
        g = [np.arange(lo[k], hi[k] + res, res, dtype=np.float32) for k in range(3)]
        X, Y, Z = np.meshgrid(*g, indexing="ij")
        d = fn(X, Y, Z).astype(np.float32)
        d[0] = d[-1] = 1e-3 + np.abs(d[0]).max() * 0 + res
        d[:, 0] = res
        d[:, -1] = res
        d[:, :, 0] = res
        d[:, :, -1] = res
        v, f, n, _ = measure.marching_cubes(d, 0, spacing=(res,) * 3)
        v = v + lo
        n = n
        if R is not None:
            v = v @ np.asarray(R).T
            n = n @ np.asarray(R).T
        W = v * sc + np.asarray(c)
        if pick is None:
            s.mesh(W, f, mat, n)
            return
        v0 = v @ np.asarray(R) if R is not None else v
        lab, names = pick(v0[f].mean(1))
        for k, m in enumerate(names):
            if (lab == k).any():
                s.mesh(W, f[lab == k], m, n)

    def write(
        s,
        path,
        W=2560,
        H=1440,
        spp=64,
        depth=5,
        cam=(0, 0, 0),
        tgt=(0, 0, 1),
        up=(0, 1, 0),
        fov=40,
        lens=0,
        focus=5,
        sun=(0, 1, 0),
        sunc=(0, 0, 0),
        sunr=0.01,
        fog=0,
        fogh=0,
        fogy=0,
        fogc=(0.95, 0.95, 0.95),
        fogg=0.3,
        portal=None,
        env=None,
        clamp=8,
        shift=(0, 0),
        seed=1,
        fogbox=None,
        envcam=1.0,
        ortho=0,
        aosz=1.0,
        textures=(),
        texnear=0,
        snow=0,
        vary=0,
        grime=0,
        wear=0,
        detile=0,
        micro=0,
    ):
        t = np.concatenate(s.t)
        n = np.concatenate(s.n)
        i = np.concatenate(s.i)
        eH, eW = (0, 0) if env is None else env.shape[:2]
        p = [0] * 12 if portal is None else [*np.ravel(portal)] + [0, 0, 0]
        with open(path, "wb") as f:
            f.write(struct.pack("<8i", W, H, spp, depth, len(t), len(s.m), eW, eH))
            f.write(struct.pack("<12f", *cam, *tgt, *up, fov, lens, focus))
            f.write(struct.pack("<7f", *sun, *sunc, sunr))
            f.write(struct.pack("<7f", fog, fogh, fogy, *fogc, fogg))
            f.write(struct.pack("<12f", *p))
            f.write(struct.pack("<i3fi", int(portal is not None), clamp, *shift, seed))
            f.write(struct.pack("<6fi", *(fogbox or [0] * 6), int(fogbox is not None)))
            f.write(struct.pack("<ffiif6f", envcam, ortho, len(textures), texnear, aosz, snow, vary, grime, wear, detile, micro))
            f.write(np.array(s.m, np.float32).tobytes())
            f.write(np.hstack([t, n, np.concatenate(s.l)]).tobytes())
            f.write(i.tobytes())
            f.write(np.concatenate(s.o).tobytes())
            if env is not None:
                f.write(env.astype(np.float32).tobytes())
            for q in textures:
                f.write(struct.pack("<i", len(q)))
                f.write(q.astype(np.float32).tobytes())


def rot(ax, deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array(
        {
            "x": [[1, 0, 0], [0, c, -s], [0, s, c]],
            "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
            "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]],
        }[ax]
    )
