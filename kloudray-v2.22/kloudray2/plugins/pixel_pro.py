"""PIXEL ART PRO. The expensive look: pixel-art surfaces inside a real 3D scene. Every wall and floor carries a pixel
texture, while shadows, reflections, light shafts, glow and a tabletop depth blur run at full resolution on top."""

import numpy as np, cv2
from .pixel import BAYER
from .pixel_enhanced import PixelEnhanced
from ..fx import autofocus, focus_blur, screen_pos, shafts
from ..kit import textures
from ..look import tone, to_lab, to_rgb
from ..plugin import Lever


class PixelPro(PixelEnhanced):
    name = "pixel-pro"
    title = "Pixel Art Pro"
    about = "Pixel-art surfaces in a real 3D scene: textured pixels, reflections, soft shadows, light shafts and a miniature-set depth blur."
    levers = {
        "grid": Lever("640", help="Pixels across", choices=["640", "853", "1280"]),
        "texels": Lever(15, 6, 64, "Texture pixels per metre on every surface"),
        "tex_steps": Lever(6, 2, 16, "Light steps inside each texture"),
        "steps": Lever(22, 0, 64, "Light steps over the whole picture, with fine dithering. Keeps it reading as pixel art. 0 = smooth"),
        "bumps": Lever(1.2, 0, 3, "How much the light catches the texture"),
        "shine": Lever(1.25, 0.3, 3, "Higher = wetter, more reflective"),
        "outline": Lever(0.75, 0, 1, "Dark outline in each shape's own colour"),
        "rim": Lever(0.55, 0, 1, "Light edge where the light hits"),
        "hue_shift": Lever(0.6, 0, 1, "Shadows lean cool and lights lean warm"),
        "contrast": Lever(1.16, 0.5, 2, "Difference between light and dark"),
        "color": Lever(1.18, 0, 2, "Colour strength"),
        "bright": Lever(1.0, 0.3, 3, "Overall brightness"),
        "glow": Lever(0.7, 0, 1.5, "Smooth light around lamps and bright areas"),
        "shafts": Lever(0.4, 0, 1, "Light beams from the sun or the brightest lamp"),
        "tilt": Lever(0.28, 0, 1, "Miniature-set blur in front of and behind the subject"),
        "haze": Lever(0.25, 0, 1, "Far layers fade toward the sky"),
        "motes": Lever(0.5, 0, 1, "Drifting specks of light"),
    }
    presets = {
        "showcase": {},
        "night": dict(contrast=1.25, glow=1.0, shafts=0.25, shine=1.6, motes=0.6, hue_shift=0.8),
        "crisp": dict(tilt=0, glow=0.3, shafts=0.15, motes=0.1),
        "hd": dict(grid="853", texels=22, steps=0, outline=0.35, tilt=0.5),
        # V2.22: the looks behind the showcase pictures in scenes/showcase
        "skycourt": dict(bright=0.86, contrast=1.32, color=1.22, steps=28, haze=0.15, tilt=0.35, glow=0.5),
        "nightcourt": dict(contrast=1.2, color=1.15, steps=28, glow=0.5, bright=0.85, tilt=0.10, shafts=0.25, shine=1.6, motes=0.6, hue_shift=0.8),
        "drowned": dict(bright=0.88, contrast=1.38, color=1.3, steps=28, haze=0, glow=0.45, tilt=0.35),
    }
    default = "showcase"

    def size(self, v, quality):
        g = {"640": 640, "853": 853, "1280": 1280}[v["grid"]]
        h = {640: 360, 853: 480, 1280: 720}[g]
        self.ss = 2 if g == 1280 else 3
        return g * self.ss, h * self.ss, {"draft": 10, "good": 48, "best": 96}[quality]

    def prepare(self, scene, shot, v):
        maps, used = [], {}
        for name, i in scene.names.items():
            m = scene.m[i]
            if max(m[6:9]) > 0 or m[16] != 0 or m[15] >= 2 or m[23] > 0:
                continue
            tex, _ = scene.tex.get(name, ("wear", None))
            n = int(np.clip(round(m[18] * v["texels"]), 12, 256))
            if (tex, n) not in used:
                maps.append(textures.pixel_tile(tex, n, steps=v["tex_steps"]))
                used[tex, n] = len(maps)
            m[17], m[19] = used[tex, n], m[19] * v["bumps"] * (64 / n) ** 0.5
            m[9] = float(np.clip(m[9] / v["shine"], 0.03, 1))
        shot["textures"], shot["texnear"] = maps, 1
        return shot

    def develop(self, f, v):
        hdr = f.color
        if v["haze"] > 0 and (f.obj < 0).any():
            row = np.median(hdr[f.obj < 0], axis=0)
            far = np.percentile(f.depth[f.obj >= 0], 96)
            a = ((1 - np.exp(-((f.depth / far) ** 1.5) * 1.5)) * v["haze"] * (f.obj >= 0))[..., None]
            hdr = (hdr * (1 - a) + row * a).astype(np.float32)
        art, depth, obj, lamp = self.art(f, v, hdr, ramp=False)
        if v["steps"] > 1:
            lab = to_lab(art)
            hh, ww = art.shape[:2]
            b = np.tile(BAYER - 0.5, (hh // 4 + 1, ww // 4 + 1))[:hh, :ww]
            q = v["steps"]
            lab[..., 0] = np.where(lamp, lab[..., 0], np.round(lab[..., 0] * q + b * 0.55) / q)
            lab[..., 1:] = np.round(lab[..., 1:] * 90) / 90
            art = to_rgb(lab).astype(np.float32)
        h, w = art.shape[:2]
        k = 3 if w == 853 else 2560 // w
        up = lambda a: np.repeat(np.repeat(a, k, 0), k, 1)
        big, D = up(art), up(depth).astype(np.float32)
        if big.shape[1] < 2560:
            big, D = (cv2.copyMakeBorder(q, 0, 0, 0, 2560 - q.shape[1], cv2.BORDER_REPLICATE) for q in (big, D))
        if v["tilt"] > 0:
            fo = autofocus(f)
            glowy = 1 + 2.2 * up(lamp)[..., None] if big.shape[1] == w * k else 1 + 2.2 * cv2.copyMakeBorder(up(lamp).astype(np.uint8), 0, 0, 0, 2560 - w * k, cv2.BORDER_REPLICATE)[..., None]
            big = focus_blur((big**2.2 * glowy).astype(np.float32), D, fo, 30 * v["tilt"], 2560, keep=0.10)
            big = np.clip(big, 0, 1) ** (1 / 2.2)
        if v["shafts"] > 0:
            p = screen_pos(f.shot, f.w, f.h, f.shot.get("sun", (0, 1, 0))) if np.sum(f.shot.get("sunc", 0)) > 0.5 else None
            L = np.minimum(hdr.max(-1) * v["bright"], 6)
            m = np.where(f.obj < 0, np.minimum(L, 2.5), 0) + np.where(f.glow, L * 0.8, 0)
            if p is None or not (-1.5 * f.w < p[0] < 2.5 * f.w and -2 * f.h < p[1] < 2 * f.h):
                q = cv2.GaussianBlur(np.where(f.glow, L, 0).astype(np.float32), (0, 0), f.w / 20)
                yy, xx = np.unravel_index(q.argmax(), q.shape)
                p = (xx, yy)
            s = shafts(None, m.astype(np.float32), p, 0.75)
            s = cv2.resize(s, (2560, 1440), interpolation=cv2.INTER_CUBIC)[..., None]
            tint = np.median(hdr[f.obj < 0], axis=0) if (f.obj < 0).sum() > 100 else np.array([1, 0.8, 0.5])
            tint = tint / max(tint.max(), 1e-3)
            big = 1 - (1 - np.clip(big, 0, 1)) * (1 - np.clip(s * v["shafts"] * 0.30 * tint, 0, 0.85))
        v = {**v, "grid": "640"}
        return np.clip(self.light(f, v, big, hdr), 0, 1).astype(np.float32)
