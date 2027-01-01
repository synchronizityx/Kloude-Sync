"""Camera and atmosphere effects shared by the modern styles: depth blur, light shafts, floating motes, smooth glow."""

import numpy as np, cv2


def screen_pos(shot, w, h, d):
    """Where a direction (or a point, if d has 'p') lands on screen, in pixels. None if behind the camera."""
    c, t, u = (np.array(shot.get(k, v), float) for k, v in (("cam", 0), ("tgt", 0), ("up", (0, 1, 0))))
    f = (t - c) / np.linalg.norm(t - c)
    r = np.cross(f, u)
    r /= np.linalg.norm(r)
    v = np.cross(r, f)
    d = np.asarray(d, float)
    z = d @ f
    if z <= 1e-3:
        return None
    k = np.tan(np.radians(shot.get("fov", 40) / 2))
    return np.array([w / 2 + (d @ r) / z / k * h / 2, h / 2 - (d @ v) / z / k * h / 2])


def shafts(img, mask, pos, length=0.8, n=48):
    """Streaks of light away from pos: mask holds the bright open areas."""
    h, w = mask.shape
    q = 4
    m = cv2.resize(mask, (w // q, h // q), interpolation=cv2.INTER_AREA).astype(np.float32)
    p = np.array(pos, np.float32) / q
    o, tot = np.zeros_like(m), 0
    for i in range(n):
        s = 1 - length * i / n
        M = np.float32([[1 / s, 0, p[0] * (1 - 1 / s)], [0, 1 / s, p[1] * (1 - 1 / s)]])
        g = 0.965**i
        o += g * cv2.warpAffine(m, M, (w // q, h // q), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        tot += g
    return cv2.resize(cv2.GaussianBlur(o / tot, (0, 0), 2), (w, h), interpolation=cv2.INTER_CUBIC)


def disc_blur(c, r):
    """Blur with a round iris, which is what makes out-of-focus lights look like discs."""
    if r < 0.6:
        return c
    n = int(np.ceil(r))
    y, x = np.mgrid[-n : n + 1, -n : n + 1]
    k = np.clip(r + 0.5 - np.hypot(x, y), 0, 1).astype(np.float32)
    return cv2.filter2D(c, -1, k / k.sum(), borderType=cv2.BORDER_REFLECT)


def focus_blur(c, depth, focus, amount, width, levels=6, near=1.0, keep=0.0):
    """Depth of field after the fact. amount: blur radius in pixels (at 2560 wide) for things at infinity.
    keep: fraction of the focus distance that stays fully sharp on each side."""
    D = np.where(depth <= 0, 1e5, depth).astype(np.float32)
    z = 1 - focus / D
    z = np.sign(z) * np.maximum(np.abs(z) - keep, 0)
    R = np.where(z > 0, z, -z * near) * amount * width / 2560
    R = np.minimum(R, amount * 1.6 * width / 2560)
    top = float(R.max())
    if top < 0.7:
        return c
    st = np.concatenate([[0], np.geomspace(max(0.8, top / 2 ** (levels - 1)), top, levels)])
    bl = [c]
    for r in st[1:]:
        w = np.clip(1.0 - np.maximum(r - R, 0) / max(1, r * 0.6), 0.02, 1)[..., None].astype(np.float32)  # sharp things do not bleed outward
        bl.append(disc_blur(c * w, r) / np.maximum(disc_blur(np.repeat(w, 3, 2), r), 1e-4))
    # let blurred foreground spread over what is behind it
    Rn = cv2.GaussianBlur(np.where(z < 0, R, 0).astype(np.float32), (0, 0), max(0.5, top * 0.35)) if near and (z < 0).any() else 0
    R = np.maximum(R, Rn)
    i = np.clip(np.searchsorted(st, R.ravel(), "right") - 1, 0, len(st) - 2).reshape(R.shape)
    a, b = st[i], st[i + 1]
    t = np.clip((R - a) / (b - a), 0, 1)[..., None]
    S = np.stack(bl)
    Y, X = np.indices(R.shape)
    return S[i, Y, X] * (1 - t) + S[i + 1, Y, X] * t


def motes(w, h, n, rg, size=1.0, depth=None):
    """Soft floating specks: returns a brightness layer."""
    o = np.zeros((h, w), np.float32)
    for x, y, r, a in zip(rg.uniform(0, w, n), rg.uniform(0, h, n), rg.gamma(2.0, 0.8, n) * size, rg.uniform(0.15, 1, n)):
        cv2.circle(o, (int(x * 8), int(y * 8)), max(4, int(r * 8)), float(a / (1 + r * r * 0.10)), -1, cv2.LINE_AA, 3)
    return o


def autofocus(f):
    """Distance to the subject: whatever stands out nearest the middle, ignoring sky and far background."""
    if f.shot.get("focus_on"):
        return float(f.shot["focus_on"])
    y, x = np.mgrid[0 : f.h, 0 : f.w]
    w = (np.exp(-(((x / f.w - 0.5) / 0.2) ** 2 + ((y / f.h - 0.5) / 0.22) ** 2)) * (f.obj >= 0))[::4, ::4].ravel()
    d = f.depth[::4, ::4].ravel()
    if w.sum() < 1e-6:
        return 10.0
    i = np.argsort(d)
    c = np.cumsum(w[i]) / w.sum()
    return float(d[i][np.searchsorted(c, 0.3)])
