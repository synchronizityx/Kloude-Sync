"""Bloom, filmic tone map, painterly (anisotropic Kuwahara) filter, sharpening, grading, PNG output."""

import numpy as np, cv2
from numba import njit, prange


@njit(parallel=True, fastmath=True, cache=True)
def kuwahara(img, ang, ani, rad):
    H, W, _ = img.shape
    out = np.empty_like(img)
    N = 8
    for y in prange(H):
        for x in range(W):
            a = ang[y, x]
            A = ani[y, x]
            ca = np.cos(a)
            sa = np.sin(a)
            ra = rad * (1 + A)
            rb = rad / (1 + A)
            R = int(ra) + 1
            m = np.zeros((N, 3))
            s = np.zeros(N)
            w = np.zeros(N)
            for j in range(-R, R + 1):
                for i in range(-R, R + 1):
                    u = (ca * i + sa * j) / ra
                    v = (-sa * i + ca * j) / rb
                    r2 = u * u + v * v
                    if r2 > 1:
                        continue
                    Y = min(H - 1, max(0, y + j))
                    X = min(W - 1, max(0, x + i))
                    g = np.exp(-2 * r2)
                    if r2 < 1e-9:
                        for k in range(N):
                            w[k] += g * 0.125
                            for c in range(3):
                                m[k, c] += g * 0.125 * img[Y, X, c]
                            s[k] += g * 0.125 * (img[Y, X, 0] ** 2 + img[Y, X, 1] ** 2 + img[Y, X, 2] ** 2)
                        continue
                    k = int((np.arctan2(v, u) / (2 * np.pi) + 1.0) * N) % N
                    w[k] += g
                    q = 0.0
                    for c in range(3):
                        z = img[Y, X, c]
                        m[k, c] += g * z
                        q += z * z
                    s[k] += g * q
            t0 = t1 = t2 = 0.0
            tw = 0.0
            for k in range(N):
                if w[k] <= 0:
                    continue
                a0 = m[k, 0] / w[k]
                a1 = m[k, 1] / w[k]
                a2 = m[k, 2] / w[k]
                va = max(0.0, s[k] / w[k] - a0 * a0 - a1 * a1 - a2 * a2)
                p = 1 / (1 + (255 * va**0.5 * 0.35) ** 4)
                t0 += a0 * p
                t1 += a1 * p
                t2 += a2 * p
                tw += p
            out[y, x, 0] = t0 / tw
            out[y, x, 1] = t1 / tw
            out[y, x, 2] = t2 / tw
    return out


def paint(im, rad=5, mixv=0.75):
    g = cv2.cvtColor(im.astype(np.float32), cv2.COLOR_RGB2GRAY)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1)
    k = rad * 1.6
    E, F, G = [cv2.GaussianBlur(q, (0, 0), k) for q in (gx * gx, gx * gy, gy * gy)]
    r = np.sqrt((E - G) ** 2 + 4 * F * F)
    ang = 0.5 * np.arctan2(2 * F, E - G) + np.pi / 2
    ani = np.clip(r / (E + G + 1e-7), 0, 1)
    p = kuwahara(im.astype(np.float32), ang.astype(np.float32), (ani * 0.9).astype(np.float32), float(rad))
    return im * (1 - mixv) + p * mixv


def bloom(c, amt=0.12, s=1.0, thr=0.0):
    b = np.maximum(c - thr, 0)
    h, w = c.shape[:2]
    o = np.zeros_like(c)
    tw = 0
    for sg, wt in ((3, 0.35), (9, 0.27), (27, 0.2), (80, 0.18)):
        f = max(1, int(sg * s / 4))
        d = cv2.resize(b, (w // f, h // f), interpolation=cv2.INTER_AREA)
        d = cv2.GaussianBlur(d, (0, 0), sg * s / f)
        o += wt * cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
        tw += wt
    return c + (o / tw) * amt if thr > 0 else c * (1 - amt) + o / tw * amt


def film(c, ex=1.0, desat=0.25):
    x = np.maximum(c * ex, 0)
    L = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    f = lambda v: np.clip((v * (2.51 * v + 0.03)) / (v * (2.43 * v + 0.59) + 0.14), 0, 1)
    y = f(x)
    yl = (x / (L[..., None] + 1e-6)) * f(L)[..., None]
    y = y * 0.7 + np.clip(yl, 0, 1.2) * 0.3
    k = np.clip((L[..., None] - 1.2) / 6, 0, 1) * desat
    y = y * (1 - k) + y.max(-1, keepdims=True) * k
    return np.clip(y, 0, 1) ** (1 / 2.2)


def finish(im, path, vig=0.25, grain=0.012, seed=0, sat=1.05, con=1.05, lift=(0, 0, 0)):
    h, w = im.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    r = (X / w - 0.5) ** 2 * 1.1 + (Y / h - 0.5) ** 2 * 1.2
    im = im * (1 - vig * np.clip(r * 2, 0, 1))[..., None]
    g = im.mean(-1, keepdims=True)
    im = g + (im - g) * sat
    im = 0.5 + (im - 0.5) * con if con != 1 else im
    im = im + np.array(lift, np.float32) * (1 - im) ** 3
    n = np.random.default_rng(seed).normal(0, 1, (h, w)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), 0.7) * 1.6
    im = im + n[..., None] * grain * (0.4 + 0.6 * (1 - g))
    cv2.imwrite(path, (np.clip(im, 0, 1)[..., ::-1] * 255 + 0.5).astype(np.uint8))


def usm(im, s=1.2, a=0.4):
    return im + (im - cv2.GaussianBlur(im, (0, 0), s)) * a


def stars(c, d, k, n=900, seed=1, gain=1.0):
    """Faint star points behind everything (only where nothing was hit)."""
    rg = np.random.default_rng(seed)
    H, W = d.shape
    L = np.zeros_like(c)
    for x, y, b, t in zip(rg.uniform(0, W, n), rg.uniform(0, H, n), rg.power(0.35, n) * 0 + rg.exponential(0.22, n), rg.uniform(0, 1, n)):
        xi, yi = int(x), int(y)
        if d[yi, xi] == 0:
            L[yi, xi] = b * np.array([0.8 + 0.3 * t, 0.9, 1.1 - 0.3 * t]) * 7
    L = cv2.GaussianBlur(L, (0, 0), 0.55 * k + 0.25) + 0.12 * cv2.GaussianBlur(L, (0, 0), 2.6 * k)
    return c + L * gain * (d == 0)[..., None]
