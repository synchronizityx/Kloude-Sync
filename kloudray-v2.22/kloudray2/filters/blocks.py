"""Big pixels: Chunky squares."""

import numpy as np, cv2
from ..plugin import Filter, Lever
from ._tools import blur, grey, mix, size


class Blocks(Filter):
    name = "blocks"
    title = "Big pixels"
    about = "Chunky squares."
    levers = {"amount": Lever(1.0, 0, 1, "How strong it is")}
    presets = {"normal": {}, "light": dict(amount=0.5)}
    default = "normal"
    spreads = True

    def apply(self, img, f, v):
        h, w = img.shape[:2]
        k = 2 + int(round(v["amount"] * 4)) * max(1, int(round(size(img))))
        k = k if k in (1, 2, 3, 4, 6) else 2 * (k // 2)
        p = cv2.resize(img[: h // k * k, : w // k * k], (w // k, h // k), interpolation=cv2.INTER_AREA)
        return cv2.copyMakeBorder(np.repeat(np.repeat(p, k, 0), k, 1), 0, h % k, 0, w % k, cv2.BORDER_REPLICATE)
