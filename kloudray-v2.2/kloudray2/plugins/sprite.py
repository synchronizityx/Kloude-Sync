"""SPRITE. Clean cut-out game art with a transparent background: crisp, painted or true pixel art.

It never uses random light, so the same character has exactly the same colours in every frame. The asset factory
(factory.py) uses this style for characters, objects and items. It also works on any normal scene."""

import numpy as np, cv2
from ..plugin import Plugin, Lever

lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
blur = lambda a, r: cv2.GaussianBlur(a, (0, 0), max(r, 0.01), borderType=cv2.BORDER_REPLICATE)


def shrink(rgba, k):
    """Area-average with colour weighted by how solid it is, so edges never pick up a dark or light fringe."""
    h, w = rgba.shape[0] // k, rgba.shape[1] // k
    p = np.dstack([rgba[..., :3] * rgba[..., 3:], rgba[..., 3]])[: h * k, : w * k].reshape(h, k, w, k, 4).mean((1, 3))
    return np.dstack([p[..., :3] / np.maximum(p[..., 3:], 1e-4), p[..., 3]]).astype(np.float32)


class Sprite(Plugin):
    name = "sprite"
    title = "Sprite"
    about = "Cut-out game art with a transparent background, painted or true pixel art, identical colours in every frame."
    levers = {
        "look": Lever("painted", help="painted = smooth HD game art, pixel = real pixel art with a fixed palette", choices=["painted", "pixel"]),
        "bands": Lever(0.55, 0, 1, "0 = soft shading, 1 = flat cartoon steps"),
        "outline": Lever(0.7, 0, 2, "Dark outline in the colour of each part"),
        "inner": Lever(0.55, 0, 1, "Lines between parts inside the shape"),
        "rim": Lever(0.5, 0, 1.5, "Light edge from behind"),
        "shine": Lever(0.6, 0, 2, "Highlights on glossy parts"),
        "shade": Lever(0.55, 0, 1, "How dark the shadow side is"),
        "bright": Lever(1.0, 0.3, 3, "Overall brightness"),
        "contrast": Lever(1.05, 0.5, 2, "Difference between light and dark"),
        "color": Lever(1.12, 0, 2, "Colour strength"),
        "glow": Lever(0.6, 0, 2, "Halo around things that give light"),
    }
    presets = {"storybook": {}, "ink": dict(bands=0.95, outline=1.3, inner=0.9, shine=0.4), "soft": dict(bands=0.15, outline=0.0, inner=0.2, rim=0.7), "pixel16": dict(look="pixel", bands=0.9, outline=1.0, inner=0.5, contrast=1.12)}
    default = "storybook"

    def size(self, v, quality):
        return {"draft": (960, 540, 1), "good": (2560, 1440, 1), "best": (2560, 1440, 1)}[quality]

    def light(self, f, v):
        """Shaded colour from the noise-free guide layers."""
        base = np.asarray(f.base, np.float32)
        if getattr(f, "shot", {}).get("paint") != "linear":
            base = lin(srgb(np.clip(base, 0, 1)))
        n, sun, open_ = f.normal, f.sun, blur(f.open.astype(np.float32), 1.5)
        b = v["bands"]
        s = sun * (1 - b) + b * (0.62 * step(sun, 0.02, 0.12) + 0.38 * step(sun, 0.42, 0.56))
        sky, ground, warm = np.float32([0.52, 0.60, 0.80]), np.float32([0.44, 0.34, 0.30]), np.float32([1.08, 1.0, 0.88])
        up = n[..., 1:2] * 0.5 + 0.5
        amb = (sky * up + ground * (1 - up)) * (0.30 + 0.70 * open_[..., None] ** 1.3) * (1.35 - 0.95 * v["shade"])
        c = base * (amb + warm * s[..., None] * 0.74)
        # skin and cloth keep some colour in the shadow instead of going grey
        c = c + base * base * (1 - s[..., None]) * 0.16
        h = np.float32([-0.34, 0.66, 0.67])
        rough = np.ones(64 + len(f.scene.m), np.float32)
        rough[: len(f.scene.m)] = [m[9] for m in f.scene.m]
        r = rough[np.clip(f.mat.astype(int), 0, None)]
        sp = np.clip(n @ h, 0, 1) ** (6 + 90 * (1 - r) ** 2) * (1 - r) ** 1.5
        c = c + (sp * (0.35 + 0.65 * step(s, 0, 0.5)) * 1.5 * v["shine"])[..., None] * (0.5 + 0.5 * base)
        e = np.clip(1 - n[..., 2], 0, 1) ** 2.6 * np.clip(0.35 + n[..., 1] * 0.5 + n[..., 0] * 0.5, 0, 1) * (f.open**1.5)
        c = c + (e * 0.75 * v["rim"])[..., None] * (0.35 * base + np.float32([0.16, 0.20, 0.26]))
        g = f.glow & (f.obj >= 0)
        em = np.zeros((len(rough), 3), np.float32)
        em[: len(f.scene.m)] = [m[6:9] for m in f.scene.m]
        c[g] = np.minimum(em[f.mat.astype(int)[g]], 2.5)
        c = c * v["bright"]
        over = np.maximum(c - 0.62, 0)  # bright colours ease off instead of turning neon
        c = np.where(g[..., None], c, np.minimum(c, 0.62) + over / (1 + 1.5 * over))
        return c, g

    def cutout(self, f, v, k=1, palette=None, alpha=None):
        """RGBA, k times smaller than the frame. palette: fixed colours (N x 3, 0 to 1) for pixel art."""
        c, g = self.light(f, v)
        mask = (f.obj >= 0) & (f.normal[..., 2] > -2)
        m = mask.astype(np.float32)
        lab_dark = np.float32([0.20, 0.13, 0.20])
        ink = lin(np.clip(srgb(np.clip(np.asarray(f.base, np.float32), 0, 1)) * 0.34 + 0.012, 0, 1)) * (0.6 + 0.4 * lab_dark / lab_dark.max())
        w = v["outline"] * k * (1.0 if v["look"] == "pixel" else 1.15)
        if v["inner"] > 0:
            z = np.where(mask, f.depth, 0).astype(np.float32)
            line = np.zeros_like(m)
            for ax in (0, 1):
                for d in range(1, max(1, int(round(k * 0.55))) + 1):
                    a, b = np.roll(z, d, ax), np.roll(f.obj, d, ax)
                    far = (z - a > 0.018 + 0.006 * d) & (f.obj != b) & (a > 0) & mask
                    a2, b2 = np.roll(z, -d, ax), np.roll(f.obj, -d, ax)
                    far |= (z - a2 > 0.018 + 0.006 * d) & (f.obj != b2) & (a2 > 0) & mask
                    line = np.maximum(line, far)
            line = (line * v["inner"] * ~g)[..., None]
            c = c * (1 - line) + ink * line
        if w > 0.2:  # outside line, in the colour of the part it borders
            r = int(np.ceil(w)) + 1
            d, near = cv2.distanceTransformWithLabels((~mask).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
            ys, xs = np.nonzero(mask)
            if len(ys):
                idx = np.zeros(near.max() + 1, int)
                idx[near[ys, xs]] = np.arange(len(ys))
                col = ink[ys, xs][idx[near]]
                edge = np.clip(w - d + 0.5, 0, 1) * ~mask * (d < r + 1)
                edge = np.where(g[ys, xs][idx[near]], 0, edge)
                c = np.where(mask[..., None], c, col)
                m = np.maximum(m, edge)
        out = np.dstack([c, m]).astype(np.float32)
        if g.any() and v["glow"] > 0:
            unit = f.h / 12
            halo = sum(blur((c * g[..., None]).astype(np.float32), unit * q) * p for q, p in ((0.25, 0.5), (0.7, 0.5))) * v["glow"]
            a = np.clip(halo.max(-1), 0, 0.85) * (1 - m)
            col = halo / np.maximum(halo.max(-1, keepdims=True), 1e-4)
            t = m + a
            out = np.dstack([(c * m[..., None] + halo * m[..., None] * 0.35 + col * a[..., None]) / np.maximum(t[..., None], 1e-4), t]).astype(np.float32)
        out = shrink(out, k) if k > 1 else out
        rgb = np.clip(srgb(out[..., :3]), 0, 1)
        y = rgb @ np.float32([0.3, 0.59, 0.11])
        rgb = np.clip(0.5 + (rgb - 0.5) * v["contrast"], 0, 1)
        rgb = np.clip(y[..., None] + (rgb - y[..., None]) * v["color"] * (1 + 0.15 * (1 - y[..., None])), 0, 1)
        a = np.clip(out[..., 3], 0, 1)
        if v["look"] == "pixel":
            a = (a > 0.5).astype(np.float32)
            if palette is not None:
                lab = lambda q: cv2.cvtColor(q.reshape(1, -1, 3).astype(np.float32), cv2.COLOR_RGB2LAB)[0]
                P, q = lab(np.asarray(palette)), lab(rgb)
                best = np.concatenate([((q[i : i + 20000, None] - P[None]) ** 2).sum(-1).argmin(1) for i in range(0, len(q), 20000)])
                rgb = np.asarray(palette, np.float32)[best].reshape(rgb.shape)
        return np.dstack([rgb, a]).astype(np.float32)

    def develop(self, f, v):
        q = self.cutout(f, {**v, "look": "painted"})
        y = np.linspace(0, 1, f.h)[:, None, None]
        back = np.float32([0.80, 0.84, 0.88]) * (1 - y) + np.float32([0.93, 0.92, 0.88]) * y
        return (q[..., :3] * q[..., 3:] + back * (1 - q[..., 3:])).astype(np.float32)
