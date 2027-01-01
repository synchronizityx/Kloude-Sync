"""ABSTRACT. Takes the solidity out of a scene. Several possible versions of every shape share the picture, edges come
loose and drift away as particles, waves from different sources interfere in empty space, and the result is painted
along invisible currents. Recognisable things stay half-recognisable."""

import numpy as np, cv2
from numba import njit, prange
from ..kit.noise import fbA
from ..look import tone, glow, to_lab, to_rgb
from ..plugin import Plugin, Lever


@njit(parallel=True, cache=True, fastmath=True)
def drift(img, fx, fy, L, steps):
    """Average the picture along the current through each pixel: paint dragged by a wide brush."""
    h, w, c = img.shape
    out = np.empty_like(img)
    for y in prange(h):
        acc = np.zeros(c, np.float32)
        for x in range(w):
            acc[:] = img[y, x]
            tot = 1.0
            s = L[y, x] / steps
            if s > 0.02:
                for d in (-1.0, 1.0):
                    px, py = float(x), float(y)
                    for k in range(steps):
                        i, j = min(h - 1, max(0, int(py))), min(w - 1, max(0, int(px)))
                        px += d * s * fx[i, j]
                        py += d * s * fy[i, j]
                        if px < 0 or py < 0 or px >= w - 1 or py >= h - 1:
                            break
                        i, j = int(py), int(px)
                        g = 1.0 - k / steps
                        for q in range(c):
                            acc[q] += g * img[i, j, q]
                        tot += g
            for q in range(c):
                out[y, x, q] = acc[q] / tot
    return out


@njit(cache=True)
def walk(fx, fy, x, y, n, s):
    """Follow the current from many starting points at once."""
    h, w = fx.shape
    P = np.empty((len(x), n, 2), np.float32)
    for a in range(len(x)):
        px, py = x[a], y[a]
        for k in range(n):
            P[a, k, 0], P[a, k, 1] = px, py
            i, j = min(h - 1, max(0, int(py))), min(w - 1, max(0, int(px)))
            px += s * fx[i, j]
            py += s * fy[i, j]
    return P


# colour journeys from dark to light: (lightness, strength, hue in degrees)
TRIPS = {
    "aurora": ((0.08, 0.05, 290), (0.28, 0.12, 265), (0.50, 0.15, 200), (0.72, 0.16, 155), (0.95, 0.08, 105)),
    "ember": ((0.07, 0.04, 320), (0.27, 0.13, 350), (0.50, 0.20, 25), (0.74, 0.17, 65), (0.97, 0.07, 100)),
    "deep": ((0.05, 0.04, 270), (0.22, 0.11, 280), (0.45, 0.17, 310), (0.70, 0.17, 10), (0.96, 0.06, 80)),
    "bloom": ((0.14, 0.07, 300), (0.38, 0.14, 330), (0.62, 0.17, 0), (0.82, 0.11, 50), (0.98, 0.04, 95)),
    "ghost": ((0.10, 0.03, 250), (0.35, 0.05, 230), (0.60, 0.05, 210), (0.82, 0.04, 180), (0.98, 0.02, 120)),
}


class Abstract(Plugin):
    name = "abstract"
    title = "Abstract"
    about = "Surreal, quantum and spirit-world: shapes exist in several states at once and dissolve along invisible currents."
    levers = {
        "states": Lever(3, 0, 6, "How many other versions of everything show through"),
        "apart": Lever(0.5, 0, 1.5, "How far those versions wander from the original"),
        "dissolve": Lever(0.55, 0, 1.5, "How much shapes melt into the current"),
        "anchor": Lever(0.55, 0, 1, "How much of the subject stays readable"),
        "currents": Lever(1.0, 0.3, 4, "Scale of the swirls. Low = vast and slow, high = restless"),
        "waves": Lever(0.35, 0, 1, "Interference ripples through empty space"),
        "threads": Lever(0.4, 0, 1, "Fine lines of light following the current"),
        "particles": Lever(0.5, 0, 1, "Pieces breaking off the edges of things"),
        "trip": Lever("deep", help="Colour journey from dark to light", choices=list(TRIPS) + ["none"]),
        "recolor": Lever(0.55, 0, 1, "How far colours move toward that journey"),
        "paint": Lever(0.6, 0, 1, "Thick paint with ridges that catch the light"),
        "veil": Lever(0.35, 0, 1, "Luminous mist"),
        "contrast": Lever(1.12, 0.5, 2, "Difference between light and dark"),
        "color": Lever(1.2, 0, 2, "Colour strength"),
        "bright": Lever(1.0, 0.3, 3, "Overall brightness"),
    }
    presets = {
        "surreal": {},
        "quantum": dict(states=5, apart=0.9, dissolve=0.35, waves=0.85, threads=0.65, particles=0.9, paint=0.15, trip="aurora", veil=0.3, recolor=0.7),
        "spirit": dict(states=2, apart=0.7, dissolve=0.9, anchor=0.5, waves=0.3, threads=0.85, particles=0.6, paint=0.1, trip="ghost", veil=0.9, recolor=0.6, color=1.0),
        "fever": dict(states=4, apart=0.8, dissolve=0.9, currents=2.0, trip="ember", recolor=0.8, paint=1.0, color=1.35),
    }
    default = "surreal"

    def size(self, v, quality):
        return {"draft": (1280, 720, 12), "good": (1920, 1080, 36), "best": (2560, 1440, 60)}[quality]

    def develop(self, f, v):
        h, w = f.h, f.w
        k = w / 1920
        rg = np.random.default_rng(f.seed + 11)
        Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
        u, t = X / w * 2.4, Y / w * 2.4
        N = lambda s, z, o=4: fbA((u * s + 5.3 * z).astype(np.float32), (t * s + 2.1).astype(np.float32), np.full_like(u, z + f.seed * 0.37), o) - 0.5
        raw = np.minimum(f.color, 40)
        key = 0.16 / np.exp(np.mean(np.log(np.clip(raw.mean(-1), 2e-3, 8))))
        T = tone(glow(raw, 0.12, 1.6), v["bright"] * key**0.7).astype(np.float32)
        solid = (f.obj >= 0).astype(np.float32)
        D = np.where(f.obj < 0, np.nan, f.depth)
        lo, hi = (np.nanpercentile(D, 2), np.nanpercentile(D, 95)) if solid.any() else (0, 1)
        near = np.where(f.obj < 0, 0, np.clip(1 - (f.depth - lo) / max(hi - lo, 1e-6), 0, 1)).astype(np.float32)
        lum = T @ np.array([0.3, 0.6, 0.1], np.float32)

        # the current: slow swirls, bent so they slide around the shapes
        s = v["currents"]
        psi = cv2.GaussianBlur(N(0.55 * s, 1, 2) * 1.0 + N(1.5 * s, 2, 2) * 0.22, (0, 0), 9 * k)
        body = cv2.GaussianBlur(near * 0.7 + solid * 0.3, (0, 0), 26 * k)
        g = lambda a: (cv2.Sobel(a, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(a, cv2.CV_32F, 0, 1, ksize=5))
        (ax, ay), (bx, by) = g(psi.astype(np.float32)), g(body.astype(np.float32))
        na, nb = np.median(np.hypot(ax, ay)) + 1e-9, np.percentile(np.hypot(bx, by), 90) + 1e-9
        fx, fy = ay / na + 1.3 * by / nb, -ax / na - 1.3 * bx / nb
        m = np.hypot(fx, fy) + 1e-6
        fx, fy = (fx / m).astype(np.float32), (fy / m).astype(np.float32)

        # where the picture is allowed to stay itself
        cy, cx = (Y / h - 0.5) / 0.42, (X / w - 0.5) / 0.38
        calm = np.exp(-(cx * cx + cy * cy)) * (0.35 + 0.65 * cv2.GaussianBlur(near, (0, 0), 12 * k))
        hold = np.clip(cv2.GaussianBlur(solid * (0.45 + 0.55 * near), (0, 0), 5 * k) * 1.25, 0, 1) * (0.45 + 0.55 * np.exp(-(cx * cx + cy * cy) * 0.7))
        hold = np.clip(hold * (0.55 + 1.5 * v["anchor"]) + 2.4 * N(1.3, 3, 3) - 0.18, 0, 1).astype(np.float32)  # 1 = stays itself
        loose = np.clip(1.25 - 1.15 * hold, 0.05, 1.4).astype(np.float32)

        # other states of the same scene, each seen through its own shifting window
        out = to_lab(T)
        phase = 3.2 * N(1.1 * s, 4) + 2.2 * near + 0.8 * lum
        for i in range(int(v["states"])):
            a = 2.399 * i + 0.7
            r = v["apart"] * (0.035 + 0.030 * i) * w
            zoom, turn = 1 + 0.16 * v["apart"] * np.sin(1.7 * i + 1), np.radians(11 * v["apart"] * np.sin(2.3 * i + 0.4))
            M = np.array([[np.cos(turn), -np.sin(turn)], [np.sin(turn), np.cos(turn)]]) / zoom
            mx = w / 2 + M[0, 0] * (X - w / 2) + M[0, 1] * (Y - h / 2) + r * np.cos(a) + fx * r * 0.5
            my = h / 2 + M[1, 0] * (X - w / 2) + M[1, 1] * (Y - h / 2) + r * np.sin(a) * 0.6 + fy * r * 0.5
            q = to_lab(cv2.remap(T, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))
            sol = cv2.remap(solid, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR)
            th = np.radians(38 * (i + 1) * (-1) ** i) * min(1, v["apart"])
            q[..., 1], q[..., 2] = q[..., 1] * np.cos(th) - q[..., 2] * np.sin(th), q[..., 1] * np.sin(th) + q[..., 2] * np.cos(th)
            win = np.cos(6.283 * (phase + i / max(1, v["states"]))) * 0.5 + 0.5
            win = np.clip((win - 0.60) / 0.07, 0, 1) * (0.25 + 0.75 * sol) * np.clip(0.45 + 0.55 * loose, 0, 1)
            out += (q - out) * (win * (0.85 - 0.06 * i))[..., None].astype(np.float32)

        # interference: a few sources, each sending rings; where they agree the space brightens
        if v["waves"] > 0:
            e = cv2.GaussianBlur(lum * solid + 0.05, (0, 0), 30 * k)
            re, im = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
            for i in range(4):
                j = np.unravel_index(np.argmax(e), e.shape)
                cv2.circle(e, (int(j[1]), int(j[0])), int(0.17 * w), 0, -1)
                R = np.hypot(X - j[1], Y - j[0]) + 160 * k * N(0.8, 5 + i, 2)
                A = 1 / (1 + R / (0.25 * w))
                ph = R / ((17 + 5 * i) * k)
                re += A * np.cos(ph)
                im += A * np.sin(ph)
            I = re * re + im * im
            I = (I - I.mean()) / (I.std() + 1e-6)
            amp = v["waves"] * (1 - 0.72 * cv2.GaussianBlur(solid, (0, 0), 5 * k)) + 0.18 * v["waves"]
            out[..., 0] += 0.15 * np.tanh(I) * amp
            pa = np.arctan2(im, re)
            out[..., 1] += 0.05 * np.cos(pa) * amp
            out[..., 2] += 0.05 * np.sin(pa) * amp

        # use the whole range from black to white
        l = out[..., 0]
        q = np.quantile(l[::4, ::4], np.linspace(0, 1, 65))
        even = np.interp(l, q + np.arange(65) * 1e-6, np.linspace(0.02, 0.98, 65) ** 1.25)
        out[..., 0] = l * 0.35 + even * 0.65

        # a shared journey of colour
        if v["trip"] != "none" and v["recolor"] > 0:
            P = np.array(TRIPS[v["trip"]], np.float32)
            L = np.clip(out[..., 0] + 0.10 * N(1.3, 9), 0, 1)
            H = np.unwrap(np.radians(P[:, 2]))
            A = np.stack([P[:, 0], P[:, 1] * np.cos(H), P[:, 1] * np.sin(H)], 1)
            pos = np.linspace(0, 1, len(P))
            want = np.stack([np.interp(L, pos, A[:, c]) for c in range(3)], -1)
            out = out * (1 - v["recolor"]) + want * v["recolor"] + np.stack([0 * L, out[..., 1], out[..., 2]], -1) * v["recolor"] * 0.35
        out = out.astype(np.float32)

        # let go: drag everything along the current, more where the picture is loose
        sharp = out.copy()
        L = (190 * k * v["dissolve"] * loose**2.2).astype(np.float32)
        out = drift(out, fx, fy, L, 26)
        out = drift(out, fx, fy, L * 0.3, 12)
        m = cv2.GaussianBlur(hold, (0, 0), 3 * k)[..., None] * (0.35 + 0.5 * v["anchor"])
        out = (out * (1 - m) + sharp * m).astype(np.float32)
        L0 = out[..., 0].copy()

        lights = np.zeros((h, w, 3), np.float32)
        layer = lambda: np.zeros((h, w), np.uint8)
        hue = lambda d, c=0.16, l=0.86: np.clip(to_rgb(np.array([l, c * np.cos(np.radians(d)), c * np.sin(np.radians(d))], np.float32)), 0, 1)
        base = dict(aurora=160, ember=60, deep=20, bloom=40, ghost=190).get(v["trip"], 60)
        if v["threads"] > 0:
            n = int(2600 * v["threads"])
            edge = cv2.GaussianBlur(np.hypot(*g(body.astype(np.float32))), (0, 0), 8 * k) + 1e-4
            p = (edge / edge.sum()).ravel()
            idx = np.concatenate([rg.choice(h * w, int(n * 0.65), p=p), rg.integers(0, h * w, n - int(n * 0.65))])
            st = walk(fx, fy, (idx % w).astype(np.float32) + rg.normal(0, 14 * k, n).astype(np.float32), (idx // w).astype(np.float32) + rg.normal(0, 14 * k, n).astype(np.float32), 90, 3.2 * k)
            for c in range(3):
                a, b = layer(), layer()
                for q in st[c::3]:
                    l = int(rg.integers(25, 90))
                    cv2.polylines(a if rg.random() < 0.85 else b, [np.round(q[:l] * 8).astype(np.int32)], False, int(rg.integers(45, 190)), 1, cv2.LINE_AA, 3)
                b = cv2.GaussianBlur(b, (0, 0), 1.6 * k)
                z = a.astype(np.float32) / 255 * 0.55 + b.astype(np.float32) / 255 * 1.5
                lights += z[..., None] * hue(base + 70 * (c - 1)) * (0.35 + 0.9 * v["threads"])
        if v["particles"] > 0:
            e = cv2.morphologyEx(solid, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) + (np.abs(cv2.Laplacian(near, cv2.CV_32F)) > 0.02) * 0.6
            ys, xs = np.nonzero(e * loose > 0.25)
            if len(ys):
                n = int(9000 * v["particles"])
                i = rg.integers(0, len(ys), n)
                far = rg.gamma(1.1, 1.0, n)
                st = walk(fx, fy, xs[i].astype(np.float32), ys[i].astype(np.float32), 60, 2.6 * k)
                j = np.minimum(59, (far * 15).astype(int))
                p = st[np.arange(n), j] + rg.normal(0, 1, (n, 2)) * (far * 9 * k)[:, None] + np.stack([0 * far, -far * 7 * k], 1)
                col = T[ys[i], xs[i]]
                for q, d, c in zip(p, far, col):
                    r = max(0.5, rg.gamma(1.3, 0.7) * k * 1.0 / (0.6 + 0.35 * d))
                    b = float(np.clip(1.15 - 0.20 * d, 0.15, 1))
                    cc = np.clip(c * 0.7 + 0.35 * hue(base + rg.normal(0, 40)), 0, 1) * b
                    if 0 <= q[0] < w and 0 <= q[1] < h:
                        cv2.circle(lights, (int(q[0] * 8), int(q[1] * 8)), int(r * 8), tuple(float(z) for z in np.maximum(cc, lights[int(q[1]), int(q[0])])), -1, cv2.LINE_AA, 3)
        L = out[..., 0]
        out[..., 0] = np.clip(0.48 + (L - 0.48) * v["contrast"], 0, 1)
        out[..., 1:] *= v["color"]
        rgb = to_rgb(out).astype(np.float32)
        if v["paint"] > 0:  # bristle marks and ridges, lit from the upper left
            hair = rg.normal(0, 1, (h, w, 1)).astype(np.float32)
            hair = drift(cv2.GaussianBlur(hair, (0, 0), 0.9 * k + 0.2)[..., None], fx, fy, np.full((h, w), 44 * k, np.float32), 22)[..., 0]
            hair /= hair.std() + 1e-6
            H = hair * 0.30 + 9 * (cv2.GaussianBlur(L0, (0, 0), 1.2 * k) - cv2.GaussianBlur(L0, (0, 0), 7 * k))
            dx, dy = g(cv2.GaussianBlur(H.astype(np.float32), (0, 0), 0.8 * k + 0.2))
            lit = -(dx * 0.7 + dy * 0.7)
            lit = np.tanh(lit / (np.std(lit) * 2.2 + 1e-6))
            rgb = rgb * (1 + 0.20 * v["paint"] * lit)[..., None] + (np.clip(lit - 0.45, 0, 1) * 0.16 * v["paint"])[..., None]
        rgb = 1 - (1 - np.clip(rgb, 0, 1)) * (1 - np.clip(lights, 0, 1) * 0.85)
        if v["veil"] > 0:
            b = cv2.GaussianBlur(np.maximum(rgb - 0.55, 0), (0, 0), 20 * k) * 0.8 + cv2.GaussianBlur(np.maximum(rgb - 0.55, 0), (0, 0), 75 * k) * 1.2
            rgb = 1 - (1 - rgb) * (1 - np.clip(b * v["veil"], 0, 1))
        return np.clip(rgb, 0, 1).astype(np.float32)
