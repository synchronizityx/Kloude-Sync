"""ANIME BASIC. Clean cel shading with two or three flat tones, thin tapered lines tinted by the colour beside them,
painted backgrounds that stay softer than the characters, and big luminous light."""

import copy
import numpy as np, cv2
from .comic import Comic
from ..fx import screen_pos, shafts, motes
from ..look import tone, glow, to_lab, to_rgb
from ..plugin import Lever


class AnimeBasic(Comic):
    name = "anime-basic"
    title = "Anime Basic"
    about = "Cel-shaded characters, thin coloured lines, painted backgrounds and big glowing light."
    levers = {
        "tones": Lever(2, 1, 4, "Flat steps of light and shade on characters"),
        "shade": Lever(0.55, 0, 1, "How dark the cel shadow is"),
        "shade_hue": Lever("violet", help="Colour the shadows lean toward", choices=["violet", "blue", "rose", "none"]),
        "line": Lever(0.8, 0, 3, "Line thickness"),
        "line_color": Lever(0.6, 0, 1, "0 = black lines, 1 = lines in a darker shade of what they outline"),
        "detail": Lever(0.45, 0, 1, "How many inner lines are drawn"),
        "backdrop": Lever(0.6, 0, 1, "Painted softness of things far away"),
        "shine": Lever(0.6, 0, 1, "Hair bands, glints and wet highlights"),
        "rim": Lever(0.5, 0, 1, "Bright edge on the lit side"),
        "beams": Lever(0.4, 0, 1, "Light beams"),
        "glow": Lever(0.45, 0, 1.5, "Dreamy bloom"),
        "motes": Lever(0.3, 0, 1, "Drifting petals of light"),
        "sky_wash": Lever(0.35, 0, 1, "Coloured light washing over the frame from the sky"),
        "contrast": Lever(1.05, 0.5, 2, "Difference between light and dark"),
        "color": Lever(1.3, 0, 2, "Colour strength"),
        "bright": Lever(1.0, 0.3, 3, "Overall brightness"),
    }
    presets = {
        "film": {},
        "tv": dict(tones=2, glow=0.15, beams=0, motes=0, backdrop=0.25, sky_wash=0.1, line=1.0, line_color=0.25),
        "sunset": dict(shade_hue="rose", glow=0.8, beams=0.6, sky_wash=0.65, motes=0.5),
        "night": dict(shade_hue="blue", bright=0.5, glow=0.6, beams=0.15, shade=0.7, sky_wash=0.3, contrast=1.12),
    }
    default = "film"

    def size(self, v, quality):
        return {"draft": (1280, 720, 12), "good": (2560, 1440, 20), "best": (2560, 1440, 56)}[quality]

    def develop(self, f, v):
        h, w = f.h, f.w
        k = w / 2560
        rg = np.random.default_rng(f.seed)
        solid = f.obj >= 0
        D = np.where(solid, f.depth, 1e5).astype(np.float32)
        toon = np.array([q.startswith(("c_", "c")) and q.startswith("c_") for q in (f.names.get(i, "") for i in range(max(f.names) + 2))] + [False])
        who = toon[np.clip(f.mat, -1, len(toon) - 2)] & solid  # materials named c_... belong to characters
        flat_face = np.array([f.names.get(i, "").startswith("c_face") for i in range(max(f.names) + 2)] + [False])[np.clip(f.mat, -1, max(f.names) + 1)] & solid
        feat = ("c_white", "c_iris", "c_iris2", "c_dark", "c_lash", "c_brow", "c_mouth", "c_blush")
        feature = np.array([f.names.get(i, "") in feat for i in range(max(f.names) + 2)] + [False])[np.clip(f.mat, -1, max(f.names) + 1)] & solid  # drawn on the face, never outlined
        named = lambda *w: np.array([f.names.get(i, "").startswith(w) for i in range(max(f.names) + 2)] + [False])[np.clip(f.mat, -1, max(f.names) + 1)] & solid
        puff, soft = named("cloud", "smoke", "foam"), named("cloud", "smoke", "foam", "blade", "grass", "leaf", "fern", "hill", "sea")
        sun = np.array(f.shot.get("sun", (0, 1, 0)), float)
        sun /= np.linalg.norm(sun)
        light = np.array(f.shot.get("sunc", (1, 1, 1)), np.float32)
        raw = np.minimum(f.color, 30).astype(np.float32)

        # characters: paint colour times a light that only knows two or three values
        nl = np.clip(f.normal @ sun.astype(np.float32), -1, 1)
        nl = cv2.GaussianBlur(nl, (0, 0), 1.6 * k)
        lit = np.where(f.sun > 0, nl, np.minimum(nl, 0.05))
        lit = np.where(flat_face & (f.sun > 0), lit + 0.38, lit)  # faces stay open and bright
        lit = cv2.GaussianBlur(lit.astype(np.float32), (0, 0), 1.3 * k)
        lit = np.where(feature, 1.0, lit).astype(np.float32)
        n = v["tones"]
        edges = [0.16] if n == 2 else list(np.linspace(0.10, 0.55, n - 1)) if n > 1 else []
        s = np.zeros((h, w), np.float32)
        for e in edges:
            s += np.clip((lit - e) / 0.03 + 0.5, 0, 1) / len(edges)
        s = s if edges else s + 1
        amb = cv2.GaussianBlur(raw, (0, 0), 60 * k)
        amb = amb / max(1e-3, float(np.median(amb.mean(-1))))
        lum = light.mean()
        key = light / max(lum, 1e-3) if lum > 0.02 else np.ones(3, np.float32)
        base = to_lab(np.clip(tone(f.base * 1.45), 0, 1))
        cel = base.copy()
        sh = 1 - s
        cel[..., 0] *= 1 - 0.34 * v["shade"] * sh
        cel[..., 0] *= 0.90 + 0.13 * np.clip(f.open, 0, 1)
        push = dict(violet=(0.012, -0.040), blue=(-0.012, -0.052), rose=(0.036, -0.010), none=(0, 0))[v["shade_hue"]]
        cel[..., 1] += push[0] * sh * v["shade"] * 1.4
        cel[..., 2] += push[1] * sh * v["shade"] * 1.4
        ch = to_rgb(cel) * np.clip(0.72 + 0.28 * key, 0, 1.15) ** (1 / 2.2)
        wash = np.clip(amb, 0.55, 1.5) ** 0.35
        ch = np.clip(ch * wash, 0, 1)

        # clouds: big soft-edged cel shapes, lit side against a cool side
        if puff.any():
            smooth = cv2.GaussianBlur(nl.astype(np.float32), (0, 0), 7 * k) + 0.16 * np.clip(f.normal[..., 1], -1, 1)
            a = (np.clip((smooth - 0.18) / 0.10 + 0.5, 0, 1) * (0.25 + 0.75 * np.clip(f.sun * 4, 0, 1)))[..., None]
            under = np.array([0, *push], np.float32) * 1.5 * v["shade"]
            dark = base + under
            dark[..., 0] = base[..., 0] * (1 - 0.30 * v["shade"])
            sky0 = raw[~solid]
            air = to_lab(np.clip(tone(np.median(sky0, axis=0) * v["bright"]), 0, 1)) if sky0.size > 300 else dark[0, 0]
            dark = dark * 0.62 + air * 0.38
            puffs = to_rgb(dark * (1 - a) + base * a) * np.clip(0.72 + 0.28 * key, 0, 1.15) ** (1 / 2.2) * v["bright"] ** 0.3

        # everything else: soft painted light, simplified into broad areas
        bg = tone(glow(raw, 0.06, 1.2), v["bright"])
        b = bg.astype(np.float32)
        hole = cv2.dilate(who.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        keep = (~hole).astype(np.float32)
        for s_ in (6, 20, 70, 220):  # paint the background in behind the characters so they never smear into it
            z = cv2.GaussianBlur(keep, (0, 0), s_ * k)
            fill = cv2.GaussianBlur(b * keep[..., None], (0, 0), s_ * k) / (z[..., None] + 1e-5)
            use = hole & (z > 0.02)
            b = np.where(use[..., None], fill, b).astype(np.float32)
            keep = np.where(use, 1, keep).astype(np.float32)
            hole = hole & ~use
        r = max(3, int(9 * k) | 1)
        for _ in range(2):
            b = cv2.bilateralFilter(b, r, 0.09, 7 * k + 1)
        far = np.clip((D / max(1e-3, np.percentile(D[solid], 35) if solid.any() else 1) - 0.8) / 2.5, 0, 1)
        b2 = self.daub(b, k, rg)
        b2 = np.where(solid[..., None], b2, b)
        m = (v["backdrop"] * (0.35 + 0.65 * far))[..., None]
        bg = b * (1 - m) + b2 * m
        lab = to_lab(bg)
        q = 15
        L = lab[..., 0]
        lab[..., 0] = L * 0.45 + (np.floor(L * q) + np.clip((L * q - np.floor(L * q) - 0.5) / 0.35 + 0.5, 0, 1)) / q * 0.55
        bg = to_rgb(lab)
        im = np.where(who[..., None], ch * v["bright"] ** 0.5, bg).astype(np.float32)
        if puff.any():
            im = np.where(puff[..., None], puffs * (1 - 0.25 * far[..., None]) + bg * 0.25 * far[..., None], im).astype(np.float32)
        im = np.where(f.glow[..., None], np.clip(tone(raw, v["bright"]), 0, 1), im)

        if v["shine"] > 0:  # sharp highlight shapes where the light mirrors toward the eye
            cam = np.array(f.shot["cam"], float)
            to = (cam - np.array(f.shot["tgt"], float))
            half = to / np.linalg.norm(to) + sun
            half = (half / np.linalg.norm(half)).astype(np.float32)
            g = np.clip(f.normal @ half, 0, 1)
            hi = np.clip((g - 0.972) / 0.006, 0, 1) * (f.sun > 0) * who * ~flat_face
            im = im + (1 - im) * hi[..., None] * 0.55 * v["shine"]
        if v["rim"] > 0:
            dx = int(max(2, 7 * k))
            to = np.array(f.shot["tgt"], float) - np.array(f.shot["cam"], float)
            right = np.cross(to, (0, 1, 0))
            sx = dx if sun @ right > 0 else -dx
            back = np.roll(np.roll(D, -sx, 1), dx // 2, 0)
            e = (back > D * 1.04 + 0.15) & solid & (f.sun * 0 + lit > -0.35)
            e = cv2.GaussianBlur(e.astype(np.float32), (0, 0), 0.8 * k) * np.where(who, 1, 0.35)
            im = im + (1 - im) * (e * v["rim"] * 0.75)[..., None] * np.clip(key, 0, 1.3)

        if v["line"] > 0:
            q = {"ink": v["line"] * 0.62, "wobble": 0.0, "detail": v["detail"], "far_fade": 1.0}
            plain = copy.copy(f)
            plain.obj = np.where(feature | flat_face, 10**7, f.obj)
            plain.normal = np.where((feature | flat_face)[..., None], np.float32([0, 0, 1]), f.normal)
            plain.obj = np.where(soft, 10**7 + 7 + f.mat, plain.obj)
            plain.normal = np.where(soft[..., None], np.float32([0, 1, 0]), plain.normal)
            ink, ref, _ = self.lines(plain, q, k, rg)
            inner = cv2.erode(soft.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
            ink = np.where(inner, 0, ink) * np.where(cv2.dilate(puff.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, 0.35, 1)
            ink = ink * np.where(cv2.dilate(who.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0, 1.0, 0.75 - 0.55 * far)
            near = cv2.erode(im, np.ones((3, 3), np.uint8))
            c = to_lab(cv2.GaussianBlur(near, (0, 0), 2 * k))
            c[..., 0] *= 0.36
            c[..., 1:] *= 1.15
            c = to_rgb(c) * v["line_color"] + np.array([0.07, 0.05, 0.10], np.float32) * (1 - v["line_color"])
            im = im * (1 - ink[..., None]) + c * ink[..., None]

        sky = raw[~solid]
        tint = np.median(sky, axis=0) if sky.size > 300 else key
        tint = np.clip(tint / max(float(tint.max()), 1e-3), 0, 1)
        if v["beams"] > 0 and lum > 0.05:
            p = screen_pos(f.shot, w, h, sun)
            if p is None:
                p = np.array([w * (1.2 if sun @ np.cross(np.array(f.shot["tgt"], float) - np.array(f.shot["cam"], float), (0, 1, 0)) > 0 else -0.2), -0.4 * h])
            p = np.clip(p, (-0.8 * w, -1.2 * h), (1.8 * w, 1.4 * h))
            m = (~solid * np.clip(raw.mean(-1), 0, 2)).astype(np.float32)
            b = shafts(None, m, p, 0.7)[..., None] * v["beams"] * 0.42
            im = 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip(b * (0.5 * tint + 0.5), 0, 0.75))
        if v["sky_wash"] > 0:
            y = np.linspace(1, 0, h, dtype=np.float32)[:, None, None] ** 1.3
            im = 1 - (1 - np.clip(im, 0, 1)) * (1 - y * tint * 0.22 * v["sky_wash"])
        if v["glow"] > 0:
            b = np.maximum(im - 0.62, 0)
            b = cv2.GaussianBlur(b, (0, 0), 14 * k) * 0.55 + cv2.GaussianBlur(b, (0, 0), 55 * k) * 0.75
            e = cv2.GaussianBlur(np.where(f.glow[..., None], np.clip(raw, 0, 4), 0).astype(np.float32), (0, 0), 22 * k) * 0.35
            im = 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip((b + e) * v["glow"], 0, 1))
        if v["motes"] > 0:
            m = cv2.GaussianBlur(motes(w, h, int(150 * v["motes"]), rg, 2.2 * k), (0, 0), 1.0 * k)[..., None]
            im = im + (1 - im) * np.clip(m, 0, 1) * 0.65 * (0.6 + 0.4 * tint)
        lab = to_lab(np.clip(im, 0, 1))
        L = lab[..., 0]
        lab[..., 0] = np.clip(0.55 + (L - 0.55) * v["contrast"], 0, 1)
        lab[..., 1:] *= v["color"]
        return to_rgb(lab).astype(np.float32)

    @staticmethod
    def daub(img, k, rg):
        """Gouache-like dabs: each spot takes the colour of a nearby spot, so edges break into short brush marks."""
        h, w = img.shape[:2]
        out = img.copy()
        Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
        for r in (9, 5):
            r = r * k + 0.5
            n = lambda: cv2.resize(rg.normal(0, 1, (int(h / (r * 1.1)) + 2, int(w / (r * 2.2)) + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
            out = cv2.remap(out, X + n() * r * 1.1, Y + n() * r * 0.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            out = cv2.bilateralFilter(out, max(3, int(r * 1.6) | 1), 0.10, r)
        return out
