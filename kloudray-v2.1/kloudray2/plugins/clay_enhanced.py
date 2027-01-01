"""CLAYMATION ENHANCED. Hand-modelled clay you could pick up: real fingerprint ridges, lumpy shapes, rounded edges and a
soft studio light."""

import numpy as np, cv2
from ..fx import focus_blur, autofocus
from ..kit import textures
from ..look import tone, glow, to_lab, to_rgb
from ..plugin import Plugin, Lever
from ..sculpt import split, lumps


class ClayEnhanced(Plugin):
    name = "clay-enhanced"
    title = "Claymation Enhanced"
    about = "Hand-modelled clay with fingerprints, lumpy shapes, rounded edges and soft studio light."
    texture, wax, relief, fill = "clay", 0.006, 4.6, 0.85
    levers = {
        "prints": Lever(1.0, 0, 3, "Depth of fingerprints and dents"),
        "print_size": Lever(1.0, 0.3, 4, "Bigger prints make the set feel smaller"),
        "lumpy": Lever(1.0, 0, 2, "How wonky the shapes are"),
        "round": Lever(0.045, 0, 0.15, "Edge softness, in metres"),
        "wax": Lever(0.5, 0, 2, "Light soaking into the clay"),
        "shine": Lever(1.0, 0.3, 2.5, "Higher = fresher, oilier clay"),
        "soft_light": Lever(1.0, 0, 5, "Size of the studio light. Higher = softer shadows"),
        "focus": Lever(0.25, 0, 1, "Miniature-set blur in front of and behind the subject"),
        "bright": Lever(1.0, 0.2, 4, "Overall brightness"),
        "glow": Lever(0.14, 0, 0.6, "Soft light around bright things"),
        "contrast": Lever(1.10, 0.5, 2, "Difference between light and dark"),
        "color": Lever(1.15, 0, 2, "Colour strength"),
        "clay_metal": Lever(True, help="Model metal parts in clay too"),
    }
    presets = {"studio": {}, "rough": dict(prints=1.9, lumpy=1.8, round=0.07, shine=0.8), "smooth": dict(prints=0.35, lumpy=0.2)}
    default = "studio"

    def size(self, v, quality):
        return {"draft": (960, 540, 20), "good": (1920, 1080, 64), "best": (2560, 1440, 110)}[quality]

    def clay(self, scene, v):
        """Turn every solid material into clay."""
        for i, m in enumerate(scene.m):
            if max(m[6:9]) > 0 or m[16] < 0 or m[23] > 0:
                continue
            if m[16] > 0:  # leaves and cloth become thin clay sheets
                m[16] *= 0.35
            if m[11] > 0.5 and not v["clay_metal"]:
                m[21] = v["round"] * 0.4
                continue
            m[11] = 0.0
            if m[15] < 2:
                m[12], m[13] = (m[12] if m[13] == 0 else 2.5), 0.0
            m[9], m[10] = float(np.clip(np.clip(m[9], 0.34, 0.62) / v["shine"], 0.1, 1)), 0.045
            m[17], m[18], m[19] = 1, 1.9 * v["print_size"], self.relief * v["prints"]
            m[20] = i % 17
            m[21], m[22] = v["round"], self.wax * v["wax"]
        big = np.concatenate(scene.t)
        area = np.linalg.norm(np.cross(big[:, 3:6] - big[:, :3], big[:, 6:9] - big[:, :3]), axis=1).sum() / 2
        if v["lumpy"] > 0:
            split(scene, max(0.28, (area / 90000) ** 0.5), 1500000)
            lumps(scene, 0.075 * v["lumpy"])

    def prepare(self, scene, shot, v):
        self.clay(scene, v)
        if shot.get("env") is not None:
            shot["env"] = shot["env"] * self.fill
        shot["textures"] = [textures.make(self.texture, 1024)]
        shot["vary"] = 0.06
        shot["sunr"] = max(shot.get("sunr", 0.01), 0.06) * v["soft_light"]
        return shot

    def lens(self, f, v, c):
        if v["focus"] <= 0:
            return c
        return focus_blur(np.minimum(c, 30).astype(np.float32), f.depth, autofocus(f), 34 * v["focus"], f.w, keep=0.06)

    def develop(self, f, v):
        c = self.lens(f, v, f.color)
        im = tone(glow(c, v["glow"], 1.3), v["bright"] * 0.95)
        im = im + (im - cv2.GaussianBlur(im, (0, 0), 1.2 * f.w / 2560 + 0.3)) * 0.35
        lab = to_lab(np.clip(im, 0, 1))
        L = lab[..., 0]
        lab[..., 0] = np.clip(0.5 + (L - 0.5) * v["contrast"], 0, 1)
        lab[..., 1:] *= v["color"]
        lab[..., 2] += 0.012 * np.clip(L - 0.4, 0, 1)
        return to_rgb(lab).astype(np.float32)
