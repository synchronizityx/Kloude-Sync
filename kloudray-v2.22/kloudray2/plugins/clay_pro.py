"""CLAYMATION PRO. A feature-film stop-motion set: light glows through thin clay, colours marble, fluff sticks to it,
a coloured rim light separates figures from the set, and the camera is a macro lens."""

import numpy as np, cv2
from .clay_enhanced import ClayEnhanced
from ..look import tone, glow, to_lab, to_rgb
from ..plugin import Lever


class ClayPro(ClayEnhanced):
    name = "clay-pro"
    title = "Claymation Pro"
    about = "Feature-film stop motion: glowing translucent clay, marbled colour, macro lens, rim light and film finish."
    texture, wax, relief, fill = "clay_pro", 0.055, 5.2, 0.42
    levers = {
        **ClayEnhanced.levers,
        "wax": Lever(1.0, 0, 3, "Light soaking into the clay and glowing out of thin parts"),
        "prints": Lever(1.0, 0, 3, "Depth of fingerprints and dents"),
        "print_size": Lever(0.75, 0.3, 4, "Bigger prints make the set feel smaller"),
        "contrast": Lever(1.2, 0.5, 2, "Difference between light and dark"),
        "focus": Lever(0.7, 0, 1, "Macro-lens blur in front of and behind the subject"),
        "grease": Lever(0.4, 0, 1, "Thin oily sheen on top of the clay"),
        "rim": Lever(1.0, 0, 2, "Coloured light from behind that outlines every figure"),
        "rim_hue": Lever("cool", help="Colour of the rim light", choices=["cool", "warm", "pink", "green"]),
        "film": Lever(0.5, 0, 1, "Film finish: lifted blacks, gentle halo around highlights, grain"),
    }
    presets = {"feature": {}, "midnight": dict(rim=1.1, contrast=1.22, glow=0.22, film=0.7), "daylight": dict(rim=0.5, film=0.3, focus=0.4, soft_light=1.6), "deep_focus": dict(focus=0), "longnight": dict(focus=0, bright=0.76, contrast=1.25)}
    default = "feature"

    def size(self, v, quality):
        return {"draft": (960, 540, 24), "good": (1920, 1080, 90), "best": (2560, 1440, 160)}[quality]

    def prepare(self, scene, shot, v):
        shot = super().prepare(scene, shot, v)
        for m in scene.m:
            if m[17] == 1 and m[16] <= 0:
                m[24] = v["grease"]
        shot["vary"] = 0.11
        shot["depth"] = max(6, shot.get("depth", 5))
        return shot

    def develop(self, f, v):
        c = f.color
        if v["rim"] > 0:
            cam, tgt = (np.array(f.shot[k], float) for k in ("cam", "tgt"))
            d = (tgt - cam) / np.linalg.norm(tgt - cam)
            n = f.normal
            view = np.clip(-(n @ d.astype(np.float32)), 0, 1)
            r = np.cross(d, (0, 1, 0))
            s = np.array(f.shot.get("sun", (0, 1, 0)), float)
            side = -np.sign(s @ r) or 1.0
            back = np.clip(n @ (r / np.linalg.norm(r) * side + np.array([0, 0.45, 0]) + d * 0.35).astype(np.float32), 0, 1)
            col = dict(cool=(0.35, 0.62, 1.0), warm=(1.0, 0.60, 0.28), pink=(1.0, 0.35, 0.70), green=(0.40, 1.0, 0.55))[v["rim_hue"]]
            lum = np.median(c[f.obj >= 0].mean(-1)) if (f.obj >= 0).any() else 0.2
            k = (1 - view) ** 2.6 * back * f.open * (f.obj >= 0) * ~f.glow
            # roads and floors seen at a low angle are not edges: only curved or upright things get the outline
            ids = (f.mat.astype(np.int64) + 1).ravel()
            facing_up = np.bincount(ids, n[..., 1].ravel()) / np.maximum(np.bincount(ids), 1)
            k = k * (1 - np.clip((facing_up[ids].reshape(k.shape) - 0.55) / 0.2, 0, 1) * np.clip((n[..., 1] - 0.5) / 0.3, 0, 1))
            k = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.2 * f.w / 2560 + 0.2)
            c = c + k[..., None] * np.array(col, np.float32) * (0.30 + f.base * 1.3) * lum * 9 * v["rim"]
        c = self.lens(f, v, c)
        x = glow(c, v["glow"], 1.5)
        if v["film"] > 0:  # halation: highlights scatter red-orange inside the film
            hot = np.minimum(np.maximum(x * v["bright"] - 1.0, 0), 6).mean(-1)
            x = x + cv2.GaussianBlur(hot, (0, 0), 16 * f.w / 2560)[..., None] * np.array([0.55, 0.20, 0.07], np.float32) * v["film"]
        im = tone(x, v["bright"] * 0.95)
        im = im + (im - cv2.GaussianBlur(im, (0, 0), 1.1 * f.w / 2560 + 0.3)) * 0.4
        lab = to_lab(np.clip(im, 0, 1))
        L = lab[..., 0]
        lab[..., 0] = np.clip(0.5 + (L - 0.5) * v["contrast"], 0, 1) * (1 - 0.035 * v["film"]) + 0.035 * v["film"]
        lab[..., 1:] *= v["color"]
        lo, hi = np.clip(0.5 - L, 0, 1), np.clip(L - 0.5, 0, 1)
        lab[..., 1] += -0.018 * lo + 0.012 * hi
        lab[..., 2] += -0.030 * lo + 0.034 * hi
        y, x_ = np.mgrid[-1 : 1 : f.h * 1j, -1 : 1 : f.w * 1j]
        lab[..., 0] *= 1 - 0.10 * np.clip(x_**2 + y**2 - 0.5, 0, 2)
        g = cv2.GaussianBlur(np.random.default_rng(f.seed).normal(0, 1, (f.h, f.w)).astype(np.float32), (0, 0), 0.8 * f.w / 2560 + 0.2)
        lab[..., 0] += g / g.std() * 0.011 * v["film"]
        return to_rgb(lab).astype(np.float32)
