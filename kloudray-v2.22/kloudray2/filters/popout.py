"""Vivid: Stronger colour and contrast."""

import numpy as np, cv2
from ..plugin import Filter, Lever
from ._tools import blur, grey, mix, size


class Popout(Filter):
    name = "popout"
    title = "Vivid"
    about = "Stronger colour and contrast."
    levers = {"amount": Lever(1.0, 0, 1, "How strong it is")}
    presets = {"normal": {}, "light": dict(amount=0.5)}
    default = "normal"

    def apply(self, img, f, v):
        g = grey(img)
        c = g + (img - g) * 1.5
        return mix(img, np.clip(0.5 + (c - 0.5) * 1.14, 0, 1), v["amount"])
