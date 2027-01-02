"""ANIME ULTRA, a preview. Everything Anime Basic does, drawn at twice the resolution, with light that wraps: soft gradients
inside the flat tones, warm edges where skin thins, lit hair, a painted distance, layered bloom and a film finish."""

import copy
import numpy as np, cv2
from .anime_basic import AnimeBasic
from ..look import tone, to_lab, to_rgb
from ..fx import focus_blur
from ..plugin import Lever


class AnimeUltra(AnimeBasic):
    name = "anime-ultra"
    title = "Anime Ultra (preview)"
    about = "Feature-film anime: fine lines, wrapped light, painted distance, deep glow."
    levers = {**AnimeBasic.levers, "wrap": Lever(0.55, 0, 1, "How much real light flows through the flat tones"), "warm_edge": Lever(0.5, 0, 1, "Warm glow where light meets shadow on skin"), "dream": Lever(0.5, 0, 1, "Soft second layer of light over everything"), "lens": Lever(0.0, 0, 1, "Lens blur behind and in front of the subject"), "film": Lever(0.35, 0, 1, "Grain and soft corners"), "pastel": Lever(0.0, 0, 1, "Lift and sweeten every colour")}
    presets = {
        "film": dict(tones=3, shade=0.50, line=0.50, line_color=0.78, detail=0.45, backdrop=0.32, glow=0.35, color=1.18, motes=0.2, sky_wash=0.2),
        "dusk": dict(tones=3, shade=0.60, shade_hue="violet", line=0.48, line_color=0.82, detail=0.40, backdrop=0.30, glow=0.38, beams=0.35, rim=0.9, color=1.28, motes=0.35, sky_wash=0.22, dream=0.35, lens=0.14, contrast=1.1, bright=0.88),
        "sweet": dict(tones=2, shade=0.42, shade_hue="violet", line=0.62, line_color=0.74, detail=0.40, backdrop=0.30, glow=0.30, beams=0.2, color=1.35, motes=0.55, sky_wash=0.15, pastel=0.22, dream=0.35, bright=0.92),
    }
    default = "film"

    def size(self, v, quality):
        return {"draft": (1280, 720, 10), "good": (3200, 1800, 10), "best": (3840, 2160, 20)}[quality]

    def develop(self, f, v):
        f = copy.copy(f)
        cast = tuple(f.shot.get("cast", ()))  # a scene can name more materials that should be drawn like characters
        f.names = {i: "c_blush" if n.startswith("c_feat") else "c_" + n if cast and n.startswith(cast) else n for i, n in f.names.items()}
        face = np.isin(f.mat, [i for i, n in f.names.items() if n.startswith("c_face")])
        if face.any():  # faces are shaded as one calm curve, the way they are drawn
            s_ = 15 * f.w / 2560
            m = face.astype(np.float32)
            n = cv2.GaussianBlur(f.normal * m[..., None], (0, 0), s_) / (cv2.GaussianBlur(m, (0, 0), s_)[..., None] + 1e-4)
            n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6)
            f.normal = np.where(face[..., None], n, f.normal).astype(np.float32)
        im = super().develop(f, {**v, "glow": v["glow"] * 0.6, "contrast": 1.0})
        h, w = f.h, f.w
        k = w / 2560
        solid = f.obj >= 0
        top = max(f.names) + 2
        pickm = lambda *q: np.array([f.names.get(i, "").startswith(q) for i in range(top)] + [False])[np.clip(f.mat, -1, top - 1)] & solid
        who = pickm("c_")
        skin = pickm("c_face", "c_skin")
        raw = np.minimum(f.color, 12).astype(np.float32)
        if v["wrap"] > 0:  # real light over the cel: brightness only, kept inside each shape
            alb = np.maximum(f.base.mean(-1), 0.02)
            E = np.clip(raw.mean(-1) / alb, 0, 20)
            ref = np.median(E[who]) if who.sum() > 500 else np.median(E[solid])
            g = np.log2(np.clip(E / max(ref, 1e-4), 0.12, 5)).astype(np.float32)
            g = cv2.bilateralFilter(g, 0, 0.5, 5 * k)
            lab = to_lab(np.clip(im, 0, 1))
            m = np.where(who, 1.0, 0.35).astype(np.float32) * v["wrap"]
            lab[..., 0] = np.clip(lab[..., 0] + np.tanh(g * 0.7) * 0.085 * m, 0, 1)
            lab[..., 2] += np.clip(g, -1, 1) * 0.012 * m
            im = to_rgb(lab).astype(np.float32)
        if v["warm_edge"] > 0 and skin.any():
            sun = np.array(f.shot.get("sun", (0, 1, 0)), np.float32)
            nl = cv2.GaussianBlur(np.clip(f.normal @ (sun / np.linalg.norm(sun)), -1, 1).astype(np.float32), (0, 0), 3 * k)
            t = np.exp(-(((nl - 0.14) / 0.13) ** 2)) * skin
            t = cv2.GaussianBlur(t.astype(np.float32), (0, 0), 2.2 * k)[..., None] * v["warm_edge"] * 0.30
            im = im * (1 - t) + np.clip(im * np.array([1.18, 0.80, 0.70], np.float32) + np.array([0.08, 0, 0], np.float32), 0, 1) * t
        if v["lens"] > 0:
            at = f.shot.get("focus_on") or float(np.median(f.depth[who])) if who.any() else 5.0
            im = np.clip(focus_blur((np.clip(im, 0, 1) ** 2.2).astype(np.float32), np.where(solid, f.depth, 1e4).astype(np.float32), at, 26 * v["lens"], w, keep=0.0), 0, 1) ** (1 / 2.2)
        if v["dream"] > 0:
            b = cv2.GaussianBlur(np.clip(im, 0, 1).astype(np.float32), (0, 0), 26 * k)
            s = 1 - (1 - np.clip(im, 0, 1)) * (1 - b * 0.55)
            l = np.clip(im.mean(-1, keepdims=True), 0, 1)
            im = im * (1 - 0.45 * v["dream"]) + (s * (0.6 + 0.4 * l)) * 0.45 * v["dream"]
            hot = np.maximum(im - 0.78, 0)
            hot = cv2.GaussianBlur(hot.astype(np.float32), (0, 0), 9 * k) * 0.6 + cv2.GaussianBlur(hot.astype(np.float32), (0, 0), 90 * k) * 1.1
            im = 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip(hot * v["dream"] * np.array([1.0, 0.86, 0.74], np.float32), 0, 1))
        lab = to_lab(np.clip(im, 0, 1))
        if v["pastel"] > 0:
            lab[..., 0] = lab[..., 0] * (1 - 0.16 * v["pastel"]) + 0.16 * v["pastel"]
            lab[..., 1] += 0.008 * v["pastel"]
        L = lab[..., 0]
        lab[..., 0] = np.clip(0.55 + (L - 0.55) * v["contrast"] * 1.04, 0, 1)
        im = to_rgb(lab).astype(np.float32)
        if v["film"] > 0:
            y, x = np.mgrid[-1 : 1 : h * 1j, -1 : 1 : w * 1j]
            im = im * (1 - 0.16 * v["film"] * np.clip(x * x + y * y - 0.55, 0, 2))[..., None].astype(np.float32)
            g = cv2.GaussianBlur(np.random.default_rng(f.seed).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 0.9 * k)
            im = im + (g / g.std() * 0.011 * v["film"])[..., None]
        return np.clip(im, 0, 1).astype(np.float32)
