"""PHOTOREALISTIC PRO. Closer to a film still than a game: a real lens, edges that catch the light, dirt that gathers in
corners, paint worn off where hands and weather reach, textures that never visibly repeat, and a film-style finish.

Max and Ultra should be new plugins that inherit from this one."""

import numpy as np, cv2
from .photoreal import Photoreal
from ..look import tone, glow, to_lab, to_rgb
from ..plugin import Lever


class PhotorealPro(Photoreal):
    name = "photoreal-pro"
    title = "Photorealistic Pro"
    about = "Film-still realism: real lens blur, light-catching edges, built-up dirt and wear, non-repeating detail and a film finish."
    levers = {
        "texture": Lever("2048", help="Texture detail", choices=["512", "1024", "2048"]),
        "bumps": Lever(1.0, 0, 3, "Depth of surface detail"),
        "detail": Lever(0.9, 0, 2, "Extra fine grain when you look close"),
        "edges": Lever(1.0, 0, 4, "How rounded hard edges are, so they catch the light"),
        "wear": Lever(0.55, 0, 1, "Paint and finish rubbed off on edges"),
        "dirt": Lever(0.7, 0, 1, "Grime in corners and on ledges"),
        "variety": Lever(0.10, 0, 0.5, "Every part slightly different in colour"),
        "shine": Lever(1.0, 0.3, 2, "Higher = glossier, wetter surfaces"),
        "sun_soft": Lever(1.0, 0, 6, "Shadow edges: 0 is razor sharp"),
        "lens": Lever(0.35, 0, 2, "Real lens blur. 0 = everything sharp"),
        "air": Lever(1.0, 0, 4, "Haze and light beams in scenes that have them"),
        "glow": Lever(0.10, 0, 0.6, "Bloom around bright light"),
        "bright": Lever(1.0, 0.2, 4, "Exposure, on top of the automatic exposure"),
        "auto": Lever(0.55, 0, 1, "How much the exposure adapts to the scene"),
        "contrast": Lever(1.25, 0.5, 2, "Difference between light and dark"),
        "color": Lever(1.0, 0, 2, "Colour strength"),
        "clarity": Lever(0.35, 0, 1, "Local contrast: brings out texture without harsh edges"),
        "grade": Lever("film", help="Overall colour mood", choices=["film", "neutral", "golden", "cold", "green"]),
        "lens_flaws": Lever(0.35, 0, 1, "Tiny colour fringes, darker corners and grain, like a real camera"),
    }
    presets = {
        "cinema": {},
        "golden": dict(grade="golden", glow=0.18, contrast=1.08),
        "overcast": dict(grade="cold", color=0.85, contrast=1.05, sun_soft=3, glow=0.05),
        "spotless": dict(wear=0, dirt=0.1, lens_flaws=0.1, variety=0.02),
        # V2.22: the looks behind the showcase pictures in scenes/showcase
        "frontline": dict(grade="cold", auto=0.2, contrast=1.28, glow=0.15, lens=0.05, color=1.05, bumps=0.9, detail=0.7),
        "portrait": dict(grade="film", auto=0.15, contrast=1.28, glow=0.16, lens=0.62, bumps=0.9, detail=0.8),
        "breach": dict(grade="cold", auto=0.25, bright=0.85, contrast=1.3, glow=0.15, lens=0.10, color=1.05, bumps=0.9, detail=0.7),
        "kingdom": dict(wear=0, dirt=0.1, lens_flaws=0.1, variety=0.02, grade="neutral", lens=0.035, auto=0.25, bright=0.9, color=1.28, contrast=1.18, glow=0.08, detail=0.25, bumps=0.5, clarity=0.25),
        "speedway": dict(lens=0.16, auto=0.25, bright=0.78, color=1.18, contrast=1.3, glow=0.14),
        "tomb": dict(grade="film", lens=0.22, auto=0.30, bright=0.70, color=1.10, contrast=1.36, glow=0.18),
        "arena": dict(bright=0.85, contrast=1.25),
    }
    default = "cinema"

    def size(self, v, quality):
        return {"draft": (960, 540, 24), "good": (1920, 1080, 80), "best": (2560, 1440, 170)}[quality]

    def prepare(self, scene, shot, v):
        shot = super().prepare(scene, shot, {**v, "blocky": False})
        for name, i in scene.names.items():
            if scene.tex.get(name, ("",))[0] in ("brick", "tiles", "flagstone", "wood"):
                scene.m[i][18] = -abs(scene.m[i][18])  # laid patterns stay straight
        for m in scene.m:
            if max(m[6:9]) == 0 and m[23] == 0 and m[16] <= 0:
                m[21] = m[21] or 0.012 * v["edges"]
                m[19] *= (int(v["texture"]) / 512) ** 0.5
        shot.update(wear=v["wear"], grime=v["dirt"], vary=v["variety"], detile=1, micro=v["detail"])
        cam, tgt = (np.array(shot[k], float) for k in ("cam", "tgt"))
        at = shot.get("focus_on") or np.linalg.norm(tgt - cam)
        if v["lens"] > 0 and not shot.get("ortho"):
            shot["lens"], shot["focus"] = 0.0075 * v["lens"] * at**0.5 * 2.2, at
        if shot.get("fog"):
            shot["fog"] = shot["fog"] * v["air"]
        shot["depth"] = max(7, shot.get("depth", 5))
        return shot

    def develop(self, f, v):
        k = f.w / 2560
        c = f.color
        L = np.maximum(c @ np.array([0.2126, 0.7152, 0.0722], np.float32), 1e-4)
        e = v["bright"] * (0.19 / np.exp(np.mean(np.log(np.clip(L, 2e-3, 12))))) ** v["auto"]
        x = glow(c * e, v["glow"] * 0.5, 1.2)
        x = x + glow(np.minimum(np.maximum(x - 1.2, 0), 20), 1.0, 2.0) * v["glow"]
        q = np.log1p(x @ np.array([0.3, 0.6, 0.1], np.float32))
        if v["clarity"] > 0:  # edge-aware: compare each spot with its surroundings, not across outlines
            b = cv2.ximgproc.guidedFilter(q, q, int(40 * k) + 2, 0.02) if hasattr(cv2, "ximgproc") else self.guided(q, int(40 * k) + 2, 0.02)
            x = x * np.exp((q - b) * v["clarity"])[..., None]
        im = tone(x)
        lab = to_lab(np.clip(im, 0, 1))
        l = lab[..., 0]
        p = v["contrast"]
        lab[..., 0] = np.clip(0.5 + np.tanh((l - 0.5) * p * 1.15) / np.tanh(0.5 * 1.15) * 0.5, 0, 1)
        lab[..., 1:] *= v["color"]
        lo, hi = np.clip(0.55 - l, 0, 1)[..., None], np.clip(l - 0.45, 0, 1)[..., None]
        sh, li = dict(film=((-0.020, -0.030), (0.010, 0.045)), neutral=((0, 0), (0, 0)), golden=((0.006, 0.0), (0.030, 0.090)), cold=((-0.012, -0.042), (-0.006, -0.008)), green=((-0.030, 0.004), (-0.010, 0.040)))[v["grade"]]
        lab[..., 1:] += lo * np.array(sh, np.float32) + hi * np.array(li, np.float32)
        im = to_rgb(lab).astype(np.float32)
        im = im + (im - cv2.GaussianBlur(im, (0, 0), 0.9 * k + 0.35)) * 0.45
        a = v["lens_flaws"]
        if a > 0:
            h, w = f.h, f.w
            for ch, s in ((0, 1 + 0.0012 * a), (2, 1 - 0.0012 * a)):
                im[..., ch] = cv2.warpAffine(im[..., ch], np.float32([[s, 0, w / 2 * (1 - s)], [0, s, h / 2 * (1 - s)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            y, x_ = np.mgrid[-1 : 1 : h * 1j, -1 : 1 : w * 1j]
            im = im * (1 - 0.30 * a * np.clip((x_**2 + y**2) * 0.75 - 0.25, 0, 2))[..., None].astype(np.float32)
            g = cv2.GaussianBlur(np.random.default_rng(f.seed).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 0.7 * k + 0.25)
            im = im + (g / g.std() * 0.016 * a)[..., None] * (0.5 + 0.5 * (1 - im))
        return np.clip(im, 0, 1).astype(np.float32)

    @staticmethod
    def guided(p, r, eps):
        b = lambda a: cv2.blur(a, (2 * r + 1, 2 * r + 1))
        m = b(p)
        v = b(p * p) - m * m
        a = v / (v + eps)
        return b(a) * p + b(m - a * m)
