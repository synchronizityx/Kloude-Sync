"""COMIC BOOK, HAND DRAWN. Redraws the scene the way a comic page is made: pencilled edges become ink strokes, shadows are
hatched line by line, solid blacks are spotted in, and a colourist's flat colours go underneath.

The lines are real strokes, not an edge filter. Edges are found from the 3D shapes, traced into paths, smoothed, given a
slight hand wobble and drawn with a pen width that swells and tapers."""

import numpy as np, cv2
from numba import njit
from scipy.ndimage import gaussian_filter1d
from skimage.morphology import skeletonize
from ..kit.noise import fbA
from ..look import tone, glow, to_lab, to_rgb
from ..plugin import Plugin, Lever


@njit(cache=True)
def trace(sk, most):
    """Walk a one-pixel-wide skeleton into long paths, going as straight as possible at crossings."""
    h, w = sk.shape
    left = sk.copy()
    pts = np.empty((most, 2), np.int32)
    ends = [0]
    n = 0
    dy = np.array([-1, -1, 0, 1, 1, 1, 0, -1])
    dx = np.array([0, 1, 1, 1, 0, -1, -1, -1])
    for tips in (True, False):
        for y0 in range(1, h - 1):
            for x0 in range(1, w - 1):
                if not left[y0, x0]:
                    continue
                if tips:
                    c = 0
                    for k in range(8):
                        c += left[y0 + dy[k], x0 + dx[k]]
                    if c != 1:
                        continue
                y, x, hy, hx = y0, x0, 0.0, 0.0
                while True:
                    left[y, x] = False
                    pts[n, 0], pts[n, 1] = x, y
                    n += 1
                    best, bk = -9.0, -1
                    for k in range(8):
                        Y, X = y + dy[k], x + dx[k]
                        if 0 < Y < h - 1 and 0 < X < w - 1 and left[Y, X]:
                            s = (dy[k] * hy + dx[k] * hx) / np.sqrt(dy[k] ** 2 + dx[k] ** 2)
                            if s > best:
                                best, bk = s, k
                    if bk < 0 or best < -0.3:
                        break
                    hy, hx = hy * 0.8 + dy[bk] * 0.2, hx * 0.8 + dx[bk] * 0.2
                    y, x = y + dy[bk], x + dx[bk]
                ends.append(n)
    return pts[:n], np.array(ends)


class Pen:
    """Draws strokes of changing width on a double-size sheet, then shrinks it for smooth edges."""

    def __init__(s, w, h):
        s.a = np.zeros((h * 2, w * 2), np.uint8)

    def stroke(s, p, r, v=255):
        q = np.round(p * 2 * 16).astype(np.int32)
        t = np.maximum(1, np.round((r[1:] + r[:-1]) * 2)).astype(int)
        for i in range(len(q) - 1):
            cv2.line(s.a, (int(q[i, 0]), int(q[i, 1])), (int(q[i + 1, 0]), int(q[i + 1, 1])), v, int(t[i]), cv2.LINE_AA, 4)

    def sheet(s):
        return cv2.resize(s.a, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def inside(a, m, s):
    """Blur a picture without letting colours cross from one material to another (m: list of masks)."""
    o = np.zeros_like(a)
    for q in m:
        k = q.astype(np.float32)
        z = cv2.GaussianBlur(k, (0, 0), s) + 1e-4
        o[q] = (cv2.GaussianBlur(a * k[..., None], (0, 0), s) / z[..., None])[q]
    return o


class Comic(Plugin):
    name = "comic"
    title = "Comic Book, Hand Drawn"
    about = "Ink strokes with changing pen pressure, hatched shadows, solid blacks and flat colour on paper."
    levers = {
        "ink": Lever(1.0, 0.2, 3, "Pen thickness"),
        "wobble": Lever(0.5, 0, 2, "How shaky the hand is. 0 = ruler straight"),
        "detail": Lever(0.6, 0, 1, "How many small inner lines are drawn"),
        "hatch": Lever(0.6, 0, 1, "Pen hatching in the shadows"),
        "hatch_gap": Lever(1.0, 0.5, 3, "Space between hatch lines"),
        "black": Lever(0.35, 0, 1, "How much of the shadow is filled solid black"),
        "scratch": Lever(0.0, 0, 1, "Lines scratched in white where the picture is solid black"),
        "bands": Lever(3, 2, 6, "Steps of light and shade in the colour"),
        "color": Lever(1.25, 0, 2, "Colour strength. 0 = black and white"),
        "spot": Lever("none", help="With color=0: the one colour that stays", choices=["none", "red", "gold", "green", "blue"]),
        "flat": Lever(0.75, 0, 1, "1 = one flat colour per area, 0 = painted shading"),
        "dots": Lever(0.0, 0, 1, "Printed dots in the half-shadows"),
        "misprint": Lever(0.3, 0, 2, "Colour printed slightly off the lines"),
        "paper": Lever(0.5, 0, 1, "Paper grain and tint"),
        "burst": Lever(0.0, 0, 1, "Action lines bursting out from the middle of the picture, on the sky"),
        "border": Lever(True, help="Hand-inked panel border"),
        "bright": Lever(1.0, 0.3, 3, "Overall brightness"),
        "far_fade": Lever(0.6, 0, 1, "Far lines get thinner and lighter"),
    }
    presets = {
        "color": {},
        "noir": dict(color=0, black=0.75, scratch=0.75, hatch=0.8, bands=2, flat=1.0, ink=1.15, misprint=0, paper=0.35),
        "newsprint": dict(dots=0.8, hatch=0.15, misprint=1.1, paper=0.9, color=1.1, bands=3, flat=0.95, burst=0.5),
        "sketch": dict(color=0.55, flat=0.4, wobble=1.1, hatch=1.0, black=0.1, ink=0.75, detail=0.9, paper=0.8),
        "lanterns": dict(bright=0.70, black=0.55, hatch=0.6, ink=0.82, bands=5, color=1.45, detail=0.6, flat=0.45, far_fade=0.6),  # V2.22
    }
    default = "color"

    def size(self, v, quality):
        return {"draft": (1280, 720, 16), "good": (1920, 1080, 40), "best": (2560, 1440, 72)}[quality]

    # ------------------------------------------------------------------ line art
    def lines(self, f, v, k, rg):
        h, w = f.h, f.w
        D = np.where(f.obj < 0, 1e6, f.depth)
        m = np.zeros((h, w), np.float32)
        big = np.bincount(f.obj.ravel() + 1, minlength=2)[f.obj + 1] > (60 - 45 * v["detail"]) * k * k * 6
        cos = 0.35 + 0.5 * v["detail"]
        for ax, st in ((1, 1), (0, 1)):
            a = [slice(None)] * 2
            b = [slice(None)] * 2
            a[ax], b[ax] = slice(0, -2 * st), slice(2 * st, None)
            a, b = tuple(a), tuple(b)
            dz = D[b] - D[a]
            near = np.minimum(D[a], D[b])
            jump = np.abs(dz) > near * 0.02 + 0.10
            other = f.obj[a] != f.obj[b]
            crease = (f.obj[a] == f.obj[b]) & (f.obj[a] >= 0) & ((f.normal[a] * f.normal[b]).sum(-1) < cos) & (np.abs(dz) < near * 0.05)
            e = np.where(other & jump, 1.0, np.where(other, 0.55 * (v["detail"] > 0.15), np.where(jump & ~other, 0.7, np.where(crease, 0.4 * (v["detail"] > 0.05), 0))))
            e *= (big[a] | big[b]) & ~np.where(D[a] <= D[b], f.glow[a], f.glow[b])  # lights get no outline
            c = [slice(None)] * 2
            c[ax] = slice(1, -1)
            m[tuple(c)] = np.maximum(m[tuple(c)], e)
        busy = cv2.blur((m > 0).astype(np.float32), (int(13 * k) | 1,) * 2) > 0.50  # too crowded to draw: keep outlines only
        m[busy & (m < 0.65)] = 0
        sk = skeletonize(cv2.dilate((m > 0).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
        wt = cv2.dilate(m, np.ones((5, 5), np.uint8))
        pts, ends = trace(sk, int(sk.sum()) + 10)
        D1 = cv2.erode(D.astype(np.float32), np.ones((7, 7), np.uint8))  # an outline belongs to the nearer shape
        ref = np.median(D[D < 1e5]) if (D < 1e5).any() else 1
        pen = Pen(w, h)
        for i in range(len(ends) - 1):
            p = pts[ends[i] : ends[i + 1]]
            if len(p) < 5 * k + 2:
                continue
            x, y = np.clip(p[:, 0], 0, w - 1), np.clip(p[:, 1], 0, h - 1)
            q = gaussian_filter1d(p.astype(np.float32), 1.6 * k + 0.4, axis=0, mode="nearest")
            n = len(q)
            t = np.arange(n) / (n - 1)
            g = np.gradient(q, axis=0)
            g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-6
            wav = np.interp(np.arange(n), np.arange(0, n + 40 * k, 22 * k), rg.normal(0, 1, int(np.ceil((n + 40 * k) / (22 * k)))))
            wav = gaussian_filter1d(wav, 5 * k)
            q = q + np.stack([-g[:, 1], g[:, 0]], 1) * (wav * v["wobble"] * 1.3 * k)[:, None]
            if n > 40 * k and v["wobble"] > 0:  # let the pen run slightly past the corner
                o = rg.uniform(0, 5) * k * min(1, v["wobble"])
                q = np.vstack([q, q[-1] + g[-1] * o])
                g, t = np.vstack([g, g[-1:]]), np.append(t, 1)
                x, y = np.append(x, x[-1]), np.append(y, y[-1])
            near = np.clip(D1[y, x], 0, 1e5)
            fade = (1 + near / ref) / 2
            r = 2.3 * k * v["ink"] * gaussian_filter1d(wt[y, x], 6 * k, mode="nearest") / (fade ** (0.7 * v["far_fade"]))
            press = 0.45 + 0.75 * np.sin(np.pi * np.clip(t, 0.02, 0.98)) ** 0.6
            sun = gaussian_filter1d(f.sun[y, x], 8 * k, mode="nearest")
            r = r * press * (1.25 - 0.5 * np.clip(sun, 0, 1)) * (1 + 0.18 * np.interp(np.arange(len(q)), np.linspace(0, len(q), 6), rg.normal(0, 1, 6)))
            s = max(1, int(2 * k))
            pen.stroke(q[::s], np.maximum(r[::s], 0.3))
        return pen.sheet(), ref, D

    # ------------------------------------------------------------------ hatching
    def hatching(self, f, v, k, dark, rg):
        h, w = f.h, f.w
        pen = Pen(w, h)
        w3 = f.normal
        cam, tgt = (np.array(f.shot[q], float) for q in ("cam", "tgt"))
        d = tgt - cam
        d /= np.linalg.norm(d)
        r = np.cross(d, [0, 1, 0])
        r /= np.linalg.norm(r) + 1e-9
        nx, ny = w3 @ r.astype(np.float32), w3 @ np.cross(r, d).astype(np.float32)
        nx, ny = cv2.GaussianBlur(nx, (0, 0), 6 * k), cv2.GaussianBlur(ny, (0, 0), 6 * k)
        ang = np.degrees(np.arctan2(ny, nx + 1e-6))
        side = np.where(np.hypot(nx, ny) < 0.35, 0, np.where(np.abs(ny) > np.abs(nx) * 1.3, 3, np.where(nx * ny > 0, 1, 2)))
        rough = cv2.resize(rg.normal(0, 1, (h // 12 + 2, w // 12 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        gap = 8.5 * k * v["hatch_gap"]
        for b, (a0, a1) in enumerate(((52, -35), (38, 100), (128, 60), (18, 75))):
            for a, cut in ((a0, 0.42), (a1, 0.74)):
                q = np.radians(a + rg.normal(0, 1.5))
                u, n = np.array([np.cos(q), -np.sin(q)]), np.array([np.sin(q), np.cos(q)])
                L = np.hypot(w, h) / 2
                t = np.arange(-L, L, 3 * k)
                for c in np.arange(-L, L, gap):
                    c += rg.normal(0, 0.16) * gap
                    bend = 2.2 * k * v["wobble"] * np.sin(t / (90 * k) + rg.uniform(0, 6))
                    p = np.array([w / 2, h / 2]) + u * t[:, None] + n * (c + bend)[:, None]
                    x, y = p[:, 0].astype(int), p[:, 1].astype(int)
                    ok = (x >= 0) & (x < w) & (y >= 0) & (y < h)
                    x, y = np.where(ok, x, 0), np.where(ok, y, 0)
                    on = ok & (side[y, x] == b) & (dark[y, x] > cut + 0.05 * rough[y, x])
                    e = np.flatnonzero(np.diff(np.concatenate([[0], on.astype(int), [0]])))
                    for i, j in zip(e[::2], e[1::2]):
                        if j - i < 4:
                            continue
                        z = np.linspace(0, 1, j - i)
                        s = np.clip((dark[y[i:j], x[i:j]] - cut) * 2.4 + 0.45, 0.3, 1.25)
                        pen.stroke(p[i:j], np.maximum(0.3, 0.95 * k * v["ink"] * s * np.sin(np.pi * np.clip(z * 0.92 + 0.05, 0, 1)) ** 0.5))
        return pen.sheet()

    # ------------------------------------------------------------------ the page
    def develop(self, f, v):
        h, w = f.h, f.w
        k = w / 2560
        rg = np.random.default_rng(f.seed)
        T = tone(glow(f.color, 0.10, 1.3), v["bright"])
        ids = np.unique(f.mat)
        masks = [f.mat == q for q in ids]
        soft = inside(T, masks, max(1.2, 5 * k))
        lab = to_lab(soft)
        L = lab[..., 0]
        # flat colour: every material gets one colour per light step, mixed with a little of the local light
        flat = np.zeros_like(lab)
        nb = v["bands"]
        for q, m in zip(ids, masks):
            z = L[m]
            if z.size == 0:
                continue
            lo, hi = np.percentile(z, (4, 96))
            n = max(1, min(nb if q >= 0 else nb + 3, int(np.ceil((hi - lo) / 0.07))))
            e = lo + (hi - lo) * np.arange(1, n) / n
            b = np.digitize(z, e)
            c = np.stack([lab[m][b == i].mean(0) if (b == i).any() else lab[m].mean(0) for i in range(n)])
            s = 0.012
            i = np.zeros_like(z)
            for g in e:
                i += np.clip((z - g) / s + 0.5, 0, 1)
            i0 = np.minimum(i.astype(int), n - 1)
            fr = (i - i0)[:, None]
            flat[m] = c[i0] * (1 - fr) + c[np.minimum(i0 + 1, n - 1)] * fr
        wide = to_lab(inside(T, masks, 45 * k))
        mix = v["flat"]
        out = flat * mix + (0.5 * lab + 0.5 * wide) * (1 - mix)
        out[..., 0] = np.clip(0.60 + (out[..., 0] - 0.55) * 1.12, 0.12, 1)

        # how dark each spot is, for hatching and solid blacks. Lights never go dark.
        lamp = cv2.GaussianBlur(f.glow.astype(np.float32), (0, 0), 5 * k)
        light = cv2.GaussianBlur(L, (0, 0), 2.5 * k)
        shade = 1 - np.clip(cv2.GaussianBlur(f.sun, (0, 0), 2 * k) * 1.8, 0, 1) if f.sun.min() < 1 else 0 * L
        dark = np.clip((0.62 - light) / 0.50, 0, 1) * 0.75 + 0.25 * shade + 0.35 * np.clip(0.55 - cv2.GaussianBlur(f.open, (0, 0), 3 * k), 0, 1)
        dark = np.where(f.obj < 0, np.clip((0.42 - light) / 0.42, 0, 1) * 0.8, dark) * (1 - np.clip(lamp * 2, 0, 1))

        ink, ref, D = self.lines(f, v, k, rg)
        hat = self.hatching(f, v, k, dark, rg) * min(1, v["hatch"] * 1.6) if v["hatch"] > 0 else 0 * ink
        Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
        nse = fbA(X / (26 * k), Y / (26 * k), X * 0 + 7, 4)
        cut = 1.14 - 0.72 * v["black"]
        solid = np.clip((dark + (nse - 0.5) * 0.22 - cut) / 0.02 + 0.5, 0, 1) if v["black"] > 0 else 0 * ink
        hat = hat * (1 - solid)

        out[..., 1:] *= v["color"]
        if v["spot"] != "none" and v["color"] < 0.2:
            c = to_lab(soft)
            a = {"red": 27, "gold": 82, "green": 145, "blue": 255}[v["spot"]]
            hue = np.degrees(np.arctan2(c[..., 2], c[..., 1]))
            near = np.clip(1.6 - np.abs((hue - a + 180) % 360 - 180) / 22, 0, 1) * np.clip((np.hypot(c[..., 1], c[..., 2]) - 0.035) / 0.03, 0, 1)
            near = cv2.GaussianBlur(near, (0, 0), 1.5 * k)[..., None]
            u = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))], np.float32)
            out[..., 1:] += near * u * 0.17
        if v["color"] < 0.2:  # black and white: push greys apart so the page reads as ink on paper
            out[..., 0] = np.clip(0.5 + (out[..., 0] - 0.52) * 1.7, 0.10, 1)
        fine = fbA(X / (3.2 * k + 0.6), Y / (3.2 * k + 0.6), X * 0 + 3, 3)
        out[..., 0] += (nse - 0.5) * 0.05 * v["paper"] + (fine - 0.5) * 0.05 * v["paper"]
        rgb = to_rgb(out)
        if v["dots"] > 0:  # halftone screen: dots grow where the light drops
            q, g = np.radians(28), 11 * k
            U, V = (X * np.cos(q) + Y * np.sin(q)) / g, (-X * np.sin(q) + Y * np.cos(q)) / g
            r = np.hypot(U - np.floor(U) - 0.5, V - np.floor(V) - 0.5)
            a = np.sqrt(np.clip((0.80 - light) * 0.75, 0, 0.42))
            d = np.clip((a - r) * g / 1.4 + 0.5, 0, 1)[..., None] * v["dots"]
            rgb = rgb * (1 - d) + (rgb**1.25) * np.array([0.72, 0.60, 0.78], np.float32) * d
        if v["misprint"] > 0:
            s = v["misprint"] * 5 * k
            rgb = cv2.warpAffine(rgb.astype(np.float32), np.float32([[1, 0, s], [0, 1, s * 0.6]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
        if v["burst"] > 0:
            b, c = Pen(w, h), np.array([w * 0.5, h * 0.52])
            for a in np.sort(rg.uniform(0, 2 * np.pi, int(230 * v["burst"]))):
                r0, z = h * rg.uniform(0.42, 0.75), np.linspace(0, 1, 24)
                u = np.array([np.cos(a), np.sin(a)])
                b.stroke(c + u * (r0 + z[:, None] * w * 0.7), np.maximum(0.3, k * v["ink"] * (0.4 + 6.5 * z * rg.uniform(0.3, 1))))
            ink = np.maximum(ink, b.sheet() * (f.obj < 0))
        inkc = np.array([0.055, 0.05, 0.075], np.float32)
        far = np.clip((D / ref - 1.2) / 5, 0, 0.75) * v["far_fade"] * (v["color"] > 0.2)
        far = cv2.GaussianBlur(cv2.erode(far.astype(np.float32), np.ones((5, 5), np.uint8)), (0, 0), 2 * k)[..., None]
        line = inkc * (1 - far) + rgb * 0.5 * far
        a = np.clip(1 - (1 - ink) * (1 - hat * 0.92), 0, 1)[..., None]
        rgb = rgb * (1 - a) + line * a
        rgb = rgb * (1 - solid[..., None]) + inkc * solid[..., None]
        if v["scratch"] > 0:
            s = (np.clip(ink * 1.1, 0, 1) * cv2.GaussianBlur(solid, (0, 0), 3 * k) ** 2 * v["scratch"] * (0.35 + 0.65 / (1 + (D / ref / 2.2) ** 2)))[..., None]
            rgb = rgb * (1 - s) + np.array([0.80, 0.80, 0.78], np.float32) * s
        page = np.array([1.0, 0.975, 0.925], np.float32)
        tint = 1 - (1 - page) * v["paper"]
        if v["border"]:
            b = Pen(w, h)
            e = 34 * k
            box = [(e, e), (w - e, e), (w - e, h - e), (e, h - e), (e, e)]
            keep = np.zeros((h, w), np.uint8)
            c = []
            for (x0, y0), (x1, y1) in zip(box, box[1:]):
                t = np.linspace(-0.004, 1.004, 60)
                p = np.stack([x0 + (x1 - x0) * t, y0 + (y1 - y0) * t], 1)
                p += gaussian_filter1d(rg.normal(0, 1, (60, 2)), 5, axis=0) * 4 * k * v["wobble"]
                b.stroke(p, 3.4 * k * v["ink"] * (1 + 0.12 * gaussian_filter1d(rg.normal(0, 1, 60), 4) * 2))
                c += list(p[1:-1])
            cv2.fillPoly(keep, [np.round(np.array(c)).astype(np.int32)], 1)
            rgb = np.where(keep[..., None] > 0, rgb, 0.985)
            q = b.sheet()[..., None]
            rgb = rgb * (1 - q) + inkc * q
        return (rgb * tint * (1 - (fine[..., None] - 0.5) * 0.06 * v["paper"])).astype(np.float32)
