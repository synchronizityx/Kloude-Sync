"""Small helpers shared by the filters."""
import numpy as np, cv2

grey = lambda c: (c @ np.float32([0.30, 0.59, 0.11]))[..., None]
mix = lambda a, b, t: a + (b - a) * t


def blur(c, r):
    return cv2.GaussianBlur(c.astype(np.float32), (0, 0), max(r, 0.3), borderType=cv2.BORDER_REPLICATE)


def size(c):
    """How big details should be: 1 on a 1080 high picture, never below 1 for small sprites."""
    return max(1.0, c.shape[0] / 1080)
