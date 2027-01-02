"""Arcade screen: Scan lines and glowing colour dots from an old tube TV."""

import numpy as np, cv2
from ..plugin import Filter, Lever
from ._tools import blur, grey, mix, size


class Crt(Filter):
    name = "crt"
    title = "Arcade screen"
    about = "Scan lines and glowing colour dots from an old tube TV."
    levers = {"amount": Lever(1.0, 0, 1, "How strong it is")}
    presets = {"normal": {}, "light": dict(amount=0.5)}
    default = "normal"
    spreads = True

    def apply(self, img, f, v):
        h, w = img.shape[:2]
        p = max(1, int(round(size(img))))
        b = np.maximum(img, blur(img, 1.2 * p) * 1.05)
        line = np.where((np.arange(h) // p) % 3 == 2, 0.60, 1.08)[:, None, None]
        dots = np.stack([np.where((np.arange(w) // p) % 3 == k, 1.16, 0.90) for k in range(3)], -1)[None]
        return mix(img, np.clip(b * line * dots, 0, 1), v["amount"])
