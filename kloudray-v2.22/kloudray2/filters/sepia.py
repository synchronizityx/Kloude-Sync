"""Sepia: Old brown photograph."""

import numpy as np, cv2
from ..plugin import Filter, Lever
from ._tools import blur, grey, mix, size


class Sepia(Filter):
    name = "sepia"
    title = "Sepia"
    about = "Old brown photograph."
    levers = {"amount": Lever(1.0, 0, 1, "How strong it is")}
    presets = {"normal": {}, "light": dict(amount=0.5)}
    default = "normal"

    def apply(self, img, f, v):
        g = grey(img) ** 0.95
        return mix(img, np.clip(g * np.float32([1.08, 0.87, 0.64]) + np.float32([0.03, 0.01, 0.0]), 0, 1), v["amount"])
