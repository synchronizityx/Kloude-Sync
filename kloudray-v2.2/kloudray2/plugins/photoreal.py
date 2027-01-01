"""PHOTOREALISTIC, BASIC. The look of a good-looking 3D game from the PS2 and PS3 years up to a modern indie: textured
surfaces with bumps and wear, real light and shadow, glow, and a colour grade.

Textures are computed in kit/textures.py; no photos are used. Basic is on purpose: Plus, Max and Ultra versions should be
new plugins that inherit from this one."""

import numpy as np, cv2
from ..kit import textures
from ..look import tone, glow, to_lab, to_rgb
from ..plugin import Plugin, Lever

BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + 0.5) / 16 - 0.5


class Photoreal(Plugin):
    name = "photoreal"
    title = "Photorealistic, Basic"
    about = "Realistic 3D game look with worn surfaces, from old console to modern indie."
    levers = {
        "resolution": Lever("2560", help="Width it is rendered at. Lower looks older", choices=["640", "960", "1280", "1920", "2560"]),
        "texture": Lever("1024", help="Texture detail. 128 is very old-school", choices=["64", "128", "256", "512", "1024"]),
        "blocky": Lever(False, help="Square texture pixels, the oldest 3D look"),
        "bumps": Lever(1.0, 0, 3, "Depth of scratches, bricks and dents"),
        "shine": Lever(1.0, 0.3, 2, "Higher = glossier, wetter surfaces"),
        "sun_soft": Lever(1.0, 0, 6, "Shadow edges: 0 is razor sharp, higher is softer"),
        "corners": Lever(0.35, 0, 1, "Extra darkness where things touch"),
        "glow": Lever(0.10, 0, 0.6, "Bloom around bright light"),
        "haze": Lever(0.0, 0, 1, "Distance fades into the sky colour"),
        "bright": Lever(1.0, 0.2, 4, "Exposure, on top of the automatic exposure"),
        "auto": Lever(0.6, 0, 1, "How much the exposure adapts to the scene, like a camera"),
        "contrast": Lever(1.08, 0.5, 2, "Difference between light and dark"),
        "color": Lever(1.0, 0, 2, "Colour strength"),
        "grade": Lever("neutral", help="Overall colour mood", choices=["neutral", "brown", "teal", "green", "warm"]),
        "sharpen": Lever(0.35, 0, 1.5, "Crispness"),
        "color_steps": Lever(0, 0, 64, "Colour levels per channel with dithering. 32 is old-console, 0 = smooth"),
    }
    presets = {
        "indie": {},
        "ps3": dict(resolution="1280", texture="512", bumps=1.3, shine=1.15, glow=0.20, grade="brown", color=0.85, contrast=1.16, sharpen=0.7, corners=0.5),
        "ps2": dict(bright=1.2, resolution="960", texture="128", bumps=0.25, shine=0.8, sun_soft=0.4, glow=0.20, haze=0.15, grade="green", color=1.0, contrast=1.1, sharpen=0.25, corners=0.2, color_steps=32),
    }
    default = "indie"

    def size(self, v, quality):
        w = int(v["resolution"])
        most = {"draft": 960, "good": 1920, "best": 2560}[quality]
        w = min(w, most)
        spp = {"draft": 20, "good": 90, "best": 150}[quality]
        return w, w * 9 // 16, int(spp * min(4, (most / w) ** 1.2))

    def prepare(self, scene, shot, v):
        n, used, maps = int(v["texture"]), {}, []
        for name, i in scene.names.items():
            m = scene.m[i]
            if max(m[6:9]) > 0 or m[16] != 0 or m[15] >= 2:  # lights, leaves, water and banded rock keep their own surface
                continue
            tex, tint = scene.tex.get(name, ("wear", None))
            if tex not in used:
                maps.append(textures.make(tex, n))
                used[tex] = len(maps)
            m[17] = used[tex]
            m[19] = m[19] * v["bumps"] * (512 / n) ** 0.5 * (0.5 if tex == "wear" else 1)
        for m in scene.m:
            m[9] = float(np.clip(m[9] / v["shine"], 0.02, 1))
        shot["textures"], shot["texnear"] = maps, int(v["blocky"])
        shot["sunr"] = shot.get("sunr", 0.01) * v["sun_soft"]
        return shot

    def develop(self, f, v):
        k = f.w / 2560
        c = f.color
        if v["corners"] > 0:
            o = cv2.bilateralFilter(f.open, 9, 0.4, 3)
            c = c * (1 - v["corners"] * np.clip(1 - o * 1.15, 0, 1) * ~f.glow)[..., None]
        if v["haze"] > 0 and (f.obj < 0).any():
            far = np.percentile(f.depth[f.obj >= 0], 97) if (f.obj >= 0).any() else 1
            row = np.percentile(c[f.obj < 0], 40, axis=0)
            a = (1 - np.exp(-((f.depth / far) ** 1.4) * 1.6)) * v["haze"] * (f.obj >= 0)
            c = c * (1 - a[..., None]) + row * a[..., None]
        L = np.maximum(c @ np.array([0.2126, 0.7152, 0.0722], np.float32), 1e-4)
        key = 0.20 / np.exp(np.mean(np.log(np.clip(L, 1e-3, 20))))
        e = v["bright"] * key ** v["auto"]
        x = glow(c * e, v["glow"] * 0.55, 1.4)
        x = x + (glow(np.maximum(x - 1.1, 0), 1.0, 1.6)) * v["glow"]
        im = tone(x)
        lab = to_lab(im)
        l = lab[..., 0]
        lab[..., 0] = np.clip(0.5 + (l - 0.5) * v["contrast"], 0, 1)
        lab[..., 1:] *= v["color"]
        lo, hi = (np.clip(0.55 - l, 0, 1) * 2)[..., None], (np.clip(l - 0.45, 0, 1) * 2)[..., None]
        sh, li = {  # (green-red, blue-yellow) push for shadows and lights
            "neutral": ((0, 0), (0, 0)), "brown": ((0.002, 0.010), (0.006, 0.030)), "teal": ((-0.016, -0.018), (0.012, 0.028)),
            "green": ((-0.014, 0.006), (-0.004, 0.022)), "warm": ((0.008, 0.002), (0.012, 0.030)),
        }[v["grade"]]
        lab[..., 1:] += lo * np.array(sh, np.float32) + hi * np.array(li, np.float32)
        im = to_rgb(lab)
        if v["sharpen"] > 0:
            im = im + (im - cv2.GaussianBlur(im.astype(np.float32), (0, 0), 0.8 + 0.8 * k)) * v["sharpen"]
        if v["color_steps"] >= 2:
            q = v["color_steps"] - 1
            b = np.tile(BAYER, (f.h // 4 + 1, f.w // 4 + 1))[: f.h, : f.w, None]
            im = np.round(np.clip(im, 0, 1) * q + b * 0.8) / q
        return np.clip(im, 0, 1).astype(np.float32)
