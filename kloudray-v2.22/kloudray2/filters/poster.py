"""Screen print: Only a few flat, bold colours."""

import numpy as np, cv2
from ..plugin import Filter, Lever
from ._tools import blur, grey, mix, size


class Poster(Filter):
    name = "poster"
    title = "Screen print"
    about = "Only a few flat, bold colours."
    levers = {"amount": Lever(1.0, 0, 1, "How strong it is")}
    presets = {"normal": {}, "light": dict(amount=0.5)}
    default = "normal"

    def apply(self, img, f, v):
        n = 4
        s = np.clip(0.5 + (img - 0.48) * 1.25, 0, 1)
        g = grey(s)
        c = np.clip(g + (s - g) * 1.45, 0, 1)
        return mix(img, np.round(c * n) / n, v["amount"])
