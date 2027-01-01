"""Comic dots: Printed dots in the shadows."""

import numpy as np, cv2
from ..plugin import Filter, Lever
from ._tools import blur, grey, mix, size


class Dots(Filter):
    name = "dots"
    title = "Comic dots"
    about = "Printed dots in the shadows."
    levers = {"amount": Lever(1.0, 0, 1, "How strong it is")}
    presets = {"normal": {}, "light": dict(amount=0.5)}
    default = "normal"

    def apply(self, img, f, v):
        h, w = img.shape[:2]
        p = 6 * max(1, int(round(size(img))))
        y, x = np.mgrid[:h, :w]
        o = ((y // p) % 2) * (p / 2)
        d = np.hypot((x + o) % p - p / 2 + 0.5, y % p - p / 2 + 0.5) / (p / 2)
        g = grey(img)[..., 0]
        ink = np.clip((np.sqrt(np.clip(1.02 - g, 0, 1)) * 1.08 - d) * p * 0.30 + 0.5, 0, 1)[..., None]
        flat = np.clip(np.round(img * 5) / 5 * 1.06 + 0.05, 0, 1)
        return mix(img, flat * (1 - 0.46 * ink * np.float32([0.95, 1.0, 0.85])), v["amount"])
