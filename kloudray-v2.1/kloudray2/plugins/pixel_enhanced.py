"""PIXEL ART ENHANCED. Modern pixel art with the old rules switched off: no palette or tile limits, fine pixels, hand-made
looking colour ramps, coloured outlines, smooth glow, depth haze and drifting light specks."""

import numpy as np, cv2
from .pixel import Pixel, cells
from ..fx import motes, focus_blur
from ..look import tone, glow, to_lab, to_rgb
from ..plugin import Lever


class PixelEnhanced(Pixel):
    name = "pixel-enhanced"
    title = "Pixel Art Enhanced"
    about = "Modern pixel art with no palette or tile limits: fine pixels, colour ramps, coloured outlines and real glow."
    ss = 3
    levers = {
        "grid": Lever("640", help="Pixels across. 640 is fine, 512 is chunkier", choices=["320", "512", "640"]),
        "ramp": Lever(10, 3, 32, "Light steps per material. Fewer looks more hand-drawn"),
        "outline": Lever(0.55, 0, 1, "Dark outline in each shape's own colour"),
        "rim": Lever(0.45, 0, 1, "Light edge where the light hits"),
        "hue_shift": Lever(0.7, 0, 1, "Shadows lean cool and lights lean warm"),
        "contrast": Lever(1.12, 0.5, 2, "Difference between light and dark"),
        "color": Lever(1.22, 0, 2, "Colour strength"),
        "bright": Lever(1.0, 0.3, 3, "Overall brightness"),
        "glow": Lever(0.5, 0, 1.5, "Smooth light around lamps and bright areas"),
        "haze": Lever(0.35, 0, 1, "Far layers fade toward the sky, like parallax backgrounds"),
        "far_blur": Lever(0.25, 0, 1, "Far layers slightly out of focus"),
        "motes": Lever(0.35, 0, 1, "Drifting specks of light"),
    }
    presets = {
        "vivid": {},
        "moody": dict(contrast=1.25, color=1.05, glow=0.9, haze=0.5, motes=0.7, outline=0.4, hue_shift=0.9),
        "clean": dict(glow=0.2, motes=0, far_blur=0, haze=0.15, ramp=7, outline=0.75),
    }
    default = "vivid"
    pixels = False

    def size(self, v, quality):
        g = int(v["grid"])
        return g * self.ss, g * 9 // 16 * self.ss, {"draft": 8, "good": 40, "best": 90}[quality]

    def art(self, f, v, hdr, ramp=True):
        """The picture on its pixel grid, plus what each pixel belongs to."""
        h, w = f.h // self.ss, f.w // self.ss
        c, rep = cells(tone(hdr, v["bright"]), f.mat.astype(np.int64), f.glow, h, w, self.ss)
        at = lambda a: a.reshape(-1)[rep]
        depth, obj, mat, lamp, sun = (at(a) for a in (f.depth, f.obj, f.mat, f.glow, f.sun))
        depth = np.where(obj < 0, 1e6, depth)
        lab = to_lab(c)
        if ramp:  # snap each material to a short ramp of light, so shading falls into clean clusters
            for m in np.unique(mat):
                k = mat == m
                z = lab[..., 0][k]
                if z.size < 12 or m < 0:
                    continue
                lo, hi = np.percentile(z, (1, 99))
                n = min(v["ramp"], max(2, int((hi - lo) / 0.018)))
                e = np.clip((z - lo) / max(hi - lo, 1e-4), 0, 1)
                i = np.round(e * (n - 1)).astype(int)
                for ch in range(3):
                    s = np.bincount(i, lab[..., ch][k], n) / np.maximum(np.bincount(i, minlength=n), 1)
                    a = lab[..., ch][k]
                    lab[..., ch][k] = s[i] if ch == 0 else s[i] * 0.55 + a * 0.45
        L = lab[..., 0]
        lab[..., 0] = np.clip(0.52 + (L - 0.52) * v["contrast"], 0, 1)
        lab[..., 1:] *= v["color"]
        q = v["hue_shift"] * 0.05
        lab[..., 1] += q * (np.clip(0.45 - L, 0, 1) * 0.55 + np.clip(L - 0.6, 0, 1) * 0.5) * ~lamp
        lab[..., 2] += q * (np.clip(L - 0.58, 0, 1) * 1.5 - np.clip(0.52 - L, 0, 1) * 2.3) * ~lamp
        edge = np.zeros((4, h, w), bool)
        for n, (dy, dx) in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))):
            e = (np.roll(depth, (-dy, -dx), (0, 1)) > depth * 1.012 + 0.10) & (np.roll(obj, (-dy, -dx), (0, 1)) != obj)
            e[0 if dy < 0 else -1 if dy > 0 else slice(None), 0 if dx < 0 else -1 if dx > 0 else slice(None)] = False
            edge[n] = e
        thin = (edge[0] & edge[1]) | (edge[2] & edge[3])
        sd = np.array(f.shot.get("sun", (0, 1, 0)), float)
        cam, tgt = np.array(f.shot["cam"], float), np.array(f.shot["tgt"], float)
        r = np.cross(tgt - cam, (0, 1, 0))
        side = 3 if sd @ r > 0 else 2  # which side the light comes from on screen
        lit = (edge[0] | edge[side]) & (sun > 0.12) & ~lamp & ~thin
        ink = edge.any(0) & ~thin & ~lamp & ~lit
        far = np.clip(1 - np.log10(np.maximum(depth, 1) / 8) * 0.55, 0.15, 1)
        lab[ink, 0] *= (1 - 0.55 * v["outline"] * far)[ink]
        lab[ink, 1:] *= 1.05
        lab[lit, 0] += (0.17 * v["rim"] * far)[lit]
        lab[lit, 2] += 0.02 * v["rim"]
        # one in-between pixel where outlines turn a corner takes the jaggies off
        lab[..., 0] = np.clip(lab[..., 0], 0, 1)
        return to_rgb(lab).astype(np.float32), depth, obj, lamp

    def develop(self, f, v):
        hdr = f.color
        if v["haze"] > 0 and (f.obj < 0).any():
            sky = np.where(f.obj[..., None] < 0, hdr, np.nan)
            row = np.nanmedian(np.where(np.isfinite(sky), sky, np.nan), axis=(0, 1))
            far = np.percentile(f.depth[f.obj >= 0], 96)
            a = ((1 - np.exp(-((f.depth / far) ** 1.5) * 1.5)) * v["haze"] * (f.obj >= 0))[..., None]
            hdr = (hdr * (1 - a) + row * a).astype(np.float32)
        art, depth, obj, lamp = self.art(f, v, hdr)
        h, w = art.shape[:2]
        k = 2560 // w
        big = np.repeat(np.repeat(art, k, 0), k, 1)
        D = np.repeat(np.repeat(depth, k, 0), k, 1).astype(np.float32)
        if v["far_blur"] > 0:
            near = np.percentile(depth[obj >= 0], 30) if (obj >= 0).any() else 10
            big = focus_blur(big, D, near * 1.5, 9 * v["far_blur"], 2560, near=0)
        big = self.light(f, v, big, hdr)
        return np.clip(big, 0, 1).astype(np.float32)

    def light(self, f, v, big, hdr):
        """Smooth glow and specks laid over the pixels. This is the modern part."""
        H, W = big.shape[:2]
        rg = np.random.default_rng(f.seed)
        e = cv2.resize(np.maximum(hdr * v["bright"] - 0.9, 0), (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        e = np.minimum(e, 12)
        g = sum(a * cv2.GaussianBlur(e, (0, 0), s) for s, a in ((4, 0.5), (14, 0.35), (44, 0.3)))
        g = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC) * v["glow"]
        if v["motes"] > 0:
            s = 2560 // int(v["grid"])
            m = motes(W // s, H // s, int(170 * v["motes"]), rg, 0.45)
            m = np.repeat(np.repeat(np.minimum(m, 1), s, 0), s, 1)[:H, :W]
            tint = cv2.GaussianBlur(big, (0, 0), 60) * 0.6 + np.array([0.5, 0.42, 0.28], np.float32)
            big = big + (m[..., None] * tint * 0.55)
        g = 1 - np.exp(-g)
        return 1 - (1 - np.clip(big, 0, 1)) * (1 - np.clip(g, 0, 1))
