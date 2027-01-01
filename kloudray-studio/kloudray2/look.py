"""Small picture tools shared by the styles: tone curve, glow, OKLab colour."""

import numpy as np, cv2


def tone(c, exposure=1.0):
    """HDR light to screen colour. Bright colours roll off to white instead of clipping."""
    x = np.maximum(c * exposure, 0)
    L = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    f = lambda v: np.clip(v * (2.51 * v + 0.03) / (v * (2.43 * v + 0.59) + 0.14), 0, 1)
    y = 0.65 * f(x) + 0.35 * np.clip(x / (L + 1e-6) * f(L), 0, 1.2)
    k = np.clip((L - 1.5) / 8, 0, 1) * 0.3
    y = y * (1 - k) + y.max(-1, keepdims=True) * k
    return (np.clip(y, 0, 1) ** (1 / 2.2)).astype(np.float32)


def glow(c, amount=0.12, size=1.0, over=0.0):
    """Light bleeding out of bright areas. size is relative to picture width."""
    h, w = c.shape[:2]
    b = np.maximum(c - over, 0)
    o = np.zeros_like(c)
    for s, k in ((0.0012, 0.35), (0.004, 0.27), (0.012, 0.2), (0.035, 0.18)):
        r = s * w * size
        q = max(1, int(r / 3))
        d = cv2.GaussianBlur(cv2.resize(b, (max(1, w // q), max(1, h // q)), interpolation=cv2.INTER_AREA), (0, 0), max(0.3, r / q))
        o += k * cv2.resize(d, (w, h), interpolation=cv2.INTER_LINEAR)
    return c + o * amount if over > 0 else c * (1 - amount) + o * amount


_A = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]], np.float32)
_B = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]], np.float32)
_Ai, _Bi = np.linalg.inv(_A).astype(np.float32), np.linalg.inv(_B).astype(np.float32)


def to_lab(rgb):
    """Screen RGB (0 to 1) to OKLab, where equal distances look equally different."""
    r = np.asarray(rgb, np.float32)
    r = np.where(r <= 0.04045, r / 12.92, ((np.maximum(r, 0) + 0.055) / 1.055) ** 2.4)
    return np.cbrt(r @ _A.T) @ _B.T


def to_rgb(lab):
    r = ((np.asarray(lab, np.float32) @ _Bi.T) ** 3) @ _Ai.T
    r = np.clip(r, 0, 1)
    return np.where(r <= 0.0031308, r * 12.92, 1.055 * r ** (1 / 2.4) - 0.055)
