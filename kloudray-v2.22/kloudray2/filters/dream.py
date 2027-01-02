"""Dream glow: Soft light spilling from everything bright."""

import numpy as np, cv2
from ..plugin import Filter, Lever
from ._tools import blur, grey, mix, size


class Dream(Filter):
    name = "dream"
    title = "Dream glow"
    about = "Soft light spilling from everything bright."
    levers = {"amount": Lever(1.0, 0, 1, "How strong it is")}
    presets = {"normal": {}, "light": dict(amount=0.5)}
    default = "normal"
    spreads = True

    def apply(self, img, f, v):
        r = max(3.0, img.shape[0] / 70)
        g = blur(np.clip(img - 0.35, 0, 1) * 1.4, r) + 0.5 * blur(img, r * 0.45)
        return mix(img, 1 - (1 - img * 0.93) * (1 - np.clip(g * 0.52, 0, 1) * np.float32([1.0, 0.96, 0.98])), v["amount"])
