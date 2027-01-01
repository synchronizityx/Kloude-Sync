"""CLAYMATION BASIC. The look of Kloudray V1, reproduced: same light, same film curve, same soft bloom and finish.
tools/compare_with_v1.py measures how close it is."""

import numpy as np
from ..plugin import Plugin, Lever
from ..v1post import bloom, film, paint, usm, finish


class ClayBasic(Plugin):
    name = "clay-basic"
    title = "Claymation Basic"
    about = "The OG Kloudray V1 look: soft, toy-like clay with gentle thumb marks."
    levers = {
        "bright": Lever(1.0, 0.2, 4, "Overall brightness"),
        "glow": Lever(0.13, 0, 0.6, "Soft light around bright things"),
        "contrast": Lever(1.10, 0.5, 2, "Difference between light and dark"),
        "color": Lever(1.16, 0, 2, "Colour strength"),
        "edges": Lever(0.22, 0, 1, "Darker picture edges"),
        "thumbs": Lever(1.0, 0, 3, "Depth of the thumb marks"),
        "painted": Lever(0.0, 0, 1, "V1's brush-stroke filter. 0.4 is the NO WAY BACK look"),
        "grain": Lever(0.006, 0, 0.1, "Fine picture grain"),
        "turn_to_clay": Lever(True, help="Give clay to materials that were not made as clay"),
    }
    presets = {"clay": {}, "painted": dict(painted=0.45, contrast=1.12, color=1.1, glow=0.15, edges=0.3, turn_to_clay=False, grain=0.012)}
    default = "clay"

    def size(self, v, quality):
        return {"draft": (960, 540, 16), "good": (1920, 1080, 48), "best": (2560, 1440, 96)}[quality]

    def prepare(self, scene, shot, v):
        for m in scene.m:
            if max(m[6:9]) > 0 or m[16] != 0 or m[23] > 0 or m[15] >= 2:
                continue
            if v["turn_to_clay"] and m[13] == 0 and m[11] < 0.5:  # V1's own clay recipe
                m[3:6], m[0:3] = list(m[0:3]), [0.88 * q for q in m[0:3]]
                m[9], m[10], m[12], m[13], m[14] = max(0.30, min(0.55, m[9])), 0.045, 5, 0.035, 1.3
            m[13] *= v["thumbs"]
        return shot

    def develop(self, f, v):
        k = f.w / 2560
        im = film(bloom(f.color, v["glow"], k), 0.92 * v["bright"])
        if v["painted"] > 0:
            im = paint(im, max(2, 5 * k), v["painted"])
        return finish(usm(im, 1.1, 0.35), vig=v["edges"], con=v["contrast"], sat=v["color"], grain=v["grain"])
