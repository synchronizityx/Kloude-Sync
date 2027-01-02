"""Sunset: Late golden light."""

import numpy as np, cv2
from ..plugin import Filter, Lever
from ._tools import blur, grey, mix, size


class Sunset(Filter):
    name = "sunset"
    title = "Sunset"
    about = "Late golden light."
    levers = {"amount": Lever(1.0, 0, 1, "How strong it is")}
    presets = {"normal": {}, "light": dict(amount=0.5)}
    default = "normal"

    def apply(self, img, f, v):
        g = grey(img)
        warm = img * np.float32([1.16, 0.93, 0.70]) + np.float32([0.05, 0.015, 0.03]) * (1 - g)
        return mix(img, np.clip(0.5 + (warm - 0.5) * 1.06, 0, 1), v["amount"])
