"""SANTA. The miniature Christmas village on the mantelpiece: hand-painted glazed porcelain, a warm bulb in every house,
cotton snow with glitter in it, and the family tree twinkling out of focus behind."""

import numpy as np, cv2
from ..fx import autofocus, disc_blur
from ..look import tone, glow, to_lab, to_rgb
from ..plugin import Plugin, Lever


class Santa(Plugin):
    name = "santa"
    title = "Santa"
    about = "Collectible Christmas village: glazed porcelain houses, warm windows, glitter snow and twinkling tree lights."
    levers = {
        "snow": Lever(0.78, 0, 1, "How much has settled on roofs and ledges"),
        "glaze": Lever(0.75, 0, 1, "Shiny porcelain coat"),
        "hand_paint": Lever(0.6, 0, 2, "Uneven brush colour, like painted by hand"),
        "chunky": Lever(0.022, 0, 0.12, "How rounded the moulded edges are"),
        "warm": Lever(0.6, 0, 1, "Lamp-lit warmth"),
        "windows": Lever(1.0, 0, 4, "Brightness of the lit windows"),
        "sparkle": Lever(0.6, 0, 1, "Star glints on lights, glaze and glitter"),
        "flakes": Lever(0.35, 0, 1, "Falling snow"),
        "focus": Lever(0.6, 0, 1.5, "Close-up camera blur. Turns far lights into glowing discs"),
        "glow": Lever(0.22, 0, 0.8, "Soft halo around lights"),
        "contrast": Lever(1.06, 0.5, 2, "Difference between light and dark"),
        "color": Lever(1.12, 0, 2, "Colour strength"),
        "bright": Lever(1.0, 0.2, 4, "Overall brightness"),
        "memory": Lever(0.4, 0, 1, "Old holiday-photo softness and tint"),
    }
    presets = {
        "village": {},
        "snowed_in": dict(snow=1.0, flakes=0.9, warm=0.45, memory=0.5),
        "shop_window": dict(glaze=1.0, sparkle=0.9, memory=0.1, flakes=0.0, contrast=1.15),
        "old_photo": dict(memory=1.0, color=0.95, sparkle=0.3, glow=0.35),
    }
    default = "village"

    def size(self, v, quality):
        return {"draft": (960, 540, 24), "good": (1920, 1080, 72), "best": (2560, 1440, 130)}[quality]

    def prepare(self, scene, shot, v):
        for name, i in scene.names.items():
            m = scene.m[i]
            if max(m[6:9]) > 0:
                if name.startswith("win"):
                    m[6:9] = [q * v["windows"] for q in m[6:9]]
                continue
            if name.startswith("raw_"):
                m[22] = -1  # no snow settles here
            if m[16] != 0 or m[23] > 0 or name.startswith(("cotton", "raw_")):
                continue
            base = np.array(m[0:3])
            m[3:6], m[0:3] = list(base * (1 + 0.10 * v["hand_paint"])), list(base * (1 - 0.30 * v["hand_paint"]))
            m[12], m[13], m[14] = 3.2, 0.018 * v["hand_paint"], 1.7
            m[9], m[10] = 0.5, 0.04
            m[11] = 0
            m[21], m[22], m[24] = v["chunky"], 0.010, v["glaze"]
        shot["snow"] = v["snow"]
        shot["vary"] = 0.10 * v["hand_paint"]
        shot["sunr"] = max(0.05, shot.get("sunr", 0.01))
        shot["depth"] = max(6, shot.get("depth", 5))
        return shot

    def develop(self, f, v):
        h, w = f.h, f.w
        k = w / 2560
        rg = np.random.default_rng(f.seed + 3)
        c = np.minimum(f.color, 60).astype(np.float32)
        if v["focus"] > 0:
            at = autofocus(f)
            D = np.where(f.depth <= 0, 1e4, f.depth)
            z = 1 - at / D
            R = (np.maximum(np.abs(z) - 0.05, 0) * np.where(z > 0, 46, 30) * v["focus"] * k).astype(np.float32)
            top = float(np.percentile(R, 99.8))
            st = np.concatenate([[0], np.geomspace(max(0.8, top / 24), max(1.2, top), 6)])
            layers = [c]
            for r in st[1:]:
                m = np.clip(1 - np.maximum(r - R, 0) / max(1, r * 0.5), 0.02, 1)[..., None].astype(np.float32)
                layers.append(disc_blur(c * m, r) / np.maximum(disc_blur(np.repeat(m, 3, 2), r), 1e-4))
            i = np.clip(np.searchsorted(st, R.ravel(), "right") - 1, 0, len(st) - 2).reshape(h, w)
            t = np.clip((R - st[i]) / (st[i + 1] - st[i]), 0, 1)[..., None]
            S = np.stack(layers)
            Y, X = np.indices((h, w))
            c = (S[i, Y, X] * (1 - t) + S[i + 1, Y, X] * t).astype(np.float32)
        x = glow(c * v["bright"], v["glow"] * 0.6, 1.5)
        x = x + glow(np.minimum(np.maximum(x - 1.3, 0), 8), 1.0, 1.8) * v["glow"] * 1.5
        if v["sparkle"] > 0:  # six-pointed glints on the brightest points
            L = np.minimum(f.color, 60).max(-1)
            pk = (L == cv2.dilate(L, np.ones((int(44 * k) | 1,) * 2))) & (L > np.percentile(L, 99.2))
            ys, xs = np.nonzero(pk)
            o = np.argsort(-L[ys, xs])[:260]
            s = np.zeros((h, w, 3), np.float32)
            for y, q in zip(ys[o], xs[o]):
                a = min(1.0, (L[y, q] / 14) ** 0.5)
                n = (26 + 70 * a * rg.uniform(0.5, 1)) * k * v["sparkle"]
                col = np.minimum(f.color[y, q], 30)
                col = col / max(col.max(), 1e-3)
                for d in range(3):
                    th = np.radians(60 * d + 30)
                    m = n * (1 if d == 1 else 0.62)
                    e = (np.cos(th) * m, np.sin(th) * m)
                    cv2.line(s, (int((q - e[0]) * 8), int((y - e[1]) * 8)), (int((q + e[0]) * 8), int((y + e[1]) * 8)), tuple(float(z) for z in col * a), max(1, int(1.6 * k)), cv2.LINE_AA, 3)
            s = cv2.GaussianBlur(s, (0, 0), 1.0 * k + 0.2) + 0.8 * cv2.GaussianBlur(s, (0, 0), 5 * k)
            x = x + s * 1.1 * v["sparkle"]
        im = tone(x)
        if v["flakes"] > 0:
            s = np.zeros((h, w), np.float32)
            for _ in range(int(620 * v["flakes"])):
                r = rg.gamma(1.6, 1.3) * k * 1.3 + 0.6 * k
                cv2.circle(s, (int(rg.uniform(0, w) * 8), int(rg.uniform(0, h) * 8)), max(3, int(r * 8)), float(min(0.9, 1.5 / (1 + 0.22 * r / k))), -1, cv2.LINE_AA, 3)
            s = cv2.GaussianBlur(s, (0, 0), 1.3 * k)[..., None]
            im = im + (1 - im) * s * np.array([0.92, 0.95, 1.0], np.float32) * 0.75
        lab = to_lab(np.clip(im, 0, 1))
        L = lab[..., 0]
        lab[..., 0] = np.clip(0.5 + (L - 0.5) * v["contrast"], 0, 1)
        lab[..., 1:] *= v["color"]
        g = v["warm"]
        lab[..., 1] += 0.012 * g * L
        lab[..., 2] += g * (0.050 * np.clip(L - 0.25, 0, 1) - 0.030 * np.clip(0.4 - L, 0, 1))
        m = v["memory"]
        if m > 0:
            lab[..., 0] = lab[..., 0] * (1 - 0.07 * m) + 0.06 * m
            lab[..., 1] += 0.010 * m
            y, q = np.mgrid[-1 : 1 : h * 1j, -1 : 1 : w * 1j]
            lab[..., 0] *= 1 - 0.20 * m * np.clip(q**2 + y**2 - 0.55, 0, 2)
        im = to_rgb(lab).astype(np.float32)
        if m > 0:
            im = im * (1 - 0.35 * m) + cv2.GaussianBlur(im, (0, 0), 3.2 * k) * 0.35 * m
        return im
