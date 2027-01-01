"""Monochrome: Black and white with rich darks."""

import numpy as np, cv2
from ..plugin import Filter, Lever
from ._tools import blur, grey, mix, size


class Mono(Filter):
    name = "mono"
    title = "Monochrome"
    about = "Black and white with rich darks."
    levers = {"amount": Lever(1.0, 0, 1, "How strong it is")}
    presets = {"normal": {}, "light": dict(amount=0.5)}
    default = "normal"

    def apply(self, img, f, v):
        g = np.clip(0.5 + (grey(img) - 0.47) * 1.18, 0, 1)
        return mix(img, np.repeat(g, 3, -1), v["amount"])
