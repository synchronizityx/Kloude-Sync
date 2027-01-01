"""Night: Moonlight: blue, dark and quiet."""

import numpy as np, cv2
from ..plugin import Filter, Lever
from ._tools import blur, grey, mix, size


class Night(Filter):
    name = "night"
    title = "Night"
    about = "Moonlight: blue, dark and quiet."
    levers = {"amount": Lever(1.0, 0, 1, "How strong it is")}
    presets = {"normal": {}, "light": dict(amount=0.5)}
    default = "normal"

    def apply(self, img, f, v):
        g = grey(img)
        n = mix(g, img, 0.45) * np.float32([0.40, 0.55, 0.92]) * 0.78 + np.float32([0.015, 0.03, 0.085])
        hot = np.clip((img.max(-1, keepdims=True) - 0.90) / 0.10, 0, 1) * np.clip((img[..., :1] - img[..., 2:] + 0.05) * 4, 0, 1)
        return mix(img, mix(n, img, hot * 0.75), v["amount"])
