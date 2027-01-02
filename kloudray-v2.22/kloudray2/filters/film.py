"""Film grain: Fine grain and softer blacks, like a cinema print."""

import numpy as np, cv2
from ..plugin import Filter, Lever
from ._tools import blur, grey, mix, size


class Film(Filter):
    name = "film"
    title = "Film grain"
    about = "Fine grain and softer blacks, like a cinema print."
    levers = {"amount": Lever(1.0, 0, 1, "How strong it is")}
    presets = {"normal": {}, "light": dict(amount=0.5)}
    default = "normal"

    def apply(self, img, f, v):
        h, w = img.shape[:2]
        g = blur(np.random.default_rng(3).normal(0, 1, (h, w)), 0.55 * size(img))[..., None]
        t = mix(np.float32([0.03, 0.035, 0.05]), np.float32([1.0, 0.985, 0.95]), img)
        return mix(img, t + g / g.std() * 0.042 * (1.1 - grey(img)), v["amount"])
