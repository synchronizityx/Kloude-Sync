"""PIXEL ART. Redraws the scene on a small pixel grid with a limited palette, dithering and outlines.

It is not a shrunken photo: each pixel takes one material's colour (no blurry in-between pixels), silhouettes get a dark
edge of their own hue, stray pixels are cleaned up, and the 8-bit look obeys a real limit of a few colours per tile."""

import numpy as np, cv2
from numba import njit, prange
from ..look import tone, glow, to_lab, to_rgb
from ..plugin import Plugin, Lever

SS = 4  # each art pixel is rendered as 4 x 4
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16 + 1 / 32


@njit(parallel=True, cache=True)
def cells(col, mat, lit, h, w, k):
    """Pick the material that owns most of each cell, then average only that material's colour."""
    out = np.zeros((h, w, 3), np.float32)
    rep = np.zeros((h, w), np.int64)
    for y in prange(h):
        m = np.empty(k * k, np.int64)
        for x in range(w):
            for j in range(k):
                for i in range(k):
                    m[j * k + i] = mat[y * k + j, x * k + i]
            best, bn = m[0], -1
            for a in range(k * k):
                n = 0
                for b in range(k * k):
                    n += m[a] == m[b]
                if lit[y * k + a // k, x * k + a % k]:
                    n *= 3  # lamps win ties, so small lights survive
                if n > bn:
                    bn, best = n, m[a]
            c = 0
            for a in range(k * k):
                if m[a] == best:
                    Y, X = y * k + a // k, x * k + a % k
                    for q in range(3):
                        out[y, x, q] += col[Y, X, q]
                    c += 1
                    rep[y, x] = Y * col.shape[1] + X
            for q in range(3):
                out[y, x, q] /= c
    return out, rep


@njit(parallel=True, cache=True)
def nearest(lab, pal, allow, th, tile):
    """Closest and second-closest palette colour, and how far each pixel sits between them (0 to 0.5)."""
    h, w, _ = lab.shape
    a, b, t = np.zeros((h, w), np.int32), np.zeros((h, w), np.int32), np.zeros((h, w), np.float32)
    for y in prange(h):
        for x in range(w):
            d1 = d2 = 1e9
            i1 = i2 = 0
            for i in range(len(pal)):
                if not allow[y // tile, x // tile, i]:
                    continue
                d = 0.0
                for q in range(3):
                    d += (lab[y, x, q] - pal[i, q]) ** 2
                if d < d1:
                    d2, i2, d1, i1 = d1, i1, d, i
                elif d < d2:
                    d2, i2 = d, i
            a[y, x], b[y, x] = i1, i2
            s = n = 0.0
            for q in range(3):
                e = pal[i2, q] - pal[i1, q]
                s += (lab[y, x, q] - pal[i1, q]) * e
                n += e * e
            t[y, x] = min(0.5, max(0.0, s / n)) if 0 < n < th * th else 0.0
    return a, b, t


@njit(parallel=True, cache=True)
def tile_choice(lab, pal, n, tile):
    """For every tile, greedily choose the n palette colours that fit it best."""
    h, w, _ = lab.shape
    H, W, P = (h + tile - 1) // tile, (w + tile - 1) // tile, len(pal)
    ok = np.zeros((H, W, P), np.bool_)
    for Y in prange(H):
        for X in range(W):
            ys, xs = range(Y * tile, min(h, (Y + 1) * tile)), range(X * tile, min(w, (X + 1) * tile))
            best = np.full((tile, tile), 9.0)
            for r in range(n):
                bi, be = 0, 1e18
                for i in range(P):
                    e = 0.0
                    for y in ys:
                        for x in xs:
                            d = 0.0
                            for q in range(3):
                                d += (lab[y, x, q] - pal[i, q]) ** 2
                            e += min(d, best[y - Y * tile, x - X * tile])
                    if e < be - 1e-9:
                        bi, be = i, e
                ok[Y, X, bi] = True
                for y in ys:
                    for x in xs:
                        d = 0.0
                        for q in range(3):
                            d += (lab[y, x, q] - pal[bi, q]) ** 2
                        best[y - Y * tile, x - X * tile] = min(best[y - Y * tile, x - X * tile], d)
    return ok


def console():
    """A fixed 60-colour master palette, built by rule: 12 hues in 4 or 5 steps, plus greys. Not any real console's."""
    p = [(l, 0, 0) for l in (0.0, 0.22, 0.42, 0.62, 0.82, 1.0)]
    for k in range(12):
        h = np.radians(k * 30 + 20)
        for l, c in ((0.28, 0.09), (0.44, 0.15), (0.62, 0.18), (0.78, 0.14), (0.90, 0.07)):
            p.append((l, c * np.cos(h), c * np.sin(h)))
    return to_lab(np.clip(to_rgb(np.array(p, np.float32)), 0, 1))


def pick(lab, n, seed, master=None):
    """Best n colours for this picture. Rare colours count for more than their area, so small accents keep their hue."""
    q, c = np.unique(np.round(lab.reshape(-1, 3) / 0.02).astype(np.int32), axis=0, return_counts=True)
    d = np.repeat(q * 0.02, np.ceil(np.sqrt(c)).astype(int), 0).astype(np.float32)
    cv2.setRNGSeed(seed)
    n = min(n, len(q))
    _, _, pal = cv2.kmeans(d, n, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 60, 1e-4), 4, cv2.KMEANS_PP_CENTERS)
    if master is None:
        return pal
    use = np.zeros(len(master))  # the master colours this picture would use most
    near = ((d[:, None] - master[None]) ** 2).sum(-1).argmin(1)
    np.add.at(use, near, 1)
    keep = np.argsort(-use, kind="stable")[:n]
    return master[keep[use[keep] > 0]]


class Pixel(Plugin):
    name = "pixel"
    title = "Pixel Art"
    about = "Retro game art on a real pixel grid: 8-bit, 16-bit, or a modern hybrid of both."
    pixels = True
    levers = {
        "grid": Lever("320", help="Pixels across. Lower is chunkier", choices=["160", "256", "320", "512", "640"]),
        "colors": Lever(48, 4, 256, "How many colours the whole picture may use"),
        "palette": Lever("auto", help="auto picks colours from the scene, console uses a fixed retro set", choices=["auto", "console"]),
        "tile_colors": Lever(0, 0, 16, "Colours allowed in each 8x8 tile, the classic 8-bit limit. 0 = no limit"),
        "dither": Lever(0.6, 0, 1, "Checker patterns that blend two colours"),
        "outline": Lever(0.6, 0, 1, "Dark edge around shapes"),
        "rim": Lever(0.3, 0, 1, "Light edge on tops that catch the sun"),
        "hue_shift": Lever(0.5, 0, 1, "Shadows lean cool and lights lean warm, like hand-picked ramps"),
        "contrast": Lever(1.1, 0.5, 2, "Difference between light and dark"),
        "color": Lever(1.15, 0, 2, "Colour strength. 0 = grey"),
        "bright": Lever(1.0, 0.3, 3, "Overall brightness"),
        "glow": Lever(0.08, 0, 0.6, "Soft light around lamps and screens"),
        "clean": Lever(True, help="Remove single stray pixels"),
        "bits": Lever(5, 2, 8, "Colour depth per channel. 5 is typical 16-bit"),
    }
    presets = {
        "8bit": dict(grid="256", colors=26, palette="console", tile_colors=4, dither=0.35, outline=0.85, rim=0.35, hue_shift=0.2, contrast=1.25, color=1.35, glow=0.03, bits=8),
        "16bit": dict(grid="320", colors=56, dither=0.7, outline=0.6, rim=0.35, hue_shift=0.6, contrast=1.15, color=1.2),
        "hybrid": dict(grid="512", colors=112, dither=0.4, outline=0.4, rim=0.25, hue_shift=0.45, glow=0.2, bits=6),
        "chunky": dict(grid="160", colors=20, dither=0.25, outline=0.7, rim=0.3, hue_shift=0.5, contrast=1.2, color=1.3),
    }
    default = "16bit"

    def size(self, v, quality):
        g = int(v["grid"])
        return g * SS, g * 9 // 16 * SS, {"draft": 8, "good": 32, "best": 96}[quality]

    def develop(self, f, v):
        h, w = f.h // SS, f.w // SS
        img = tone(glow(f.color, v["glow"], 1.6), v["bright"])
        c, rep = cells(img, f.mat.astype(np.int64), f.glow, h, w, SS)
        at = lambda a: a.reshape(-1)[rep]
        depth, obj, lamp, sun = at(f.depth), at(f.obj), at(f.glow), at(f.sun)
        depth = np.where(obj < 0, 1e6, depth)

        lab = to_lab(c)
        lab[..., 0] = np.clip(0.55 + (lab[..., 0] - 0.55) * v["contrast"], 0, 1)
        lab[..., 1:] *= v["color"]
        L, k = lab[..., 0], v["hue_shift"] * 0.045
        lab[..., 1] += k * (np.clip(L - 0.6, 0, 1) * 0.6 + np.clip(0.45 - L, 0, 1) * 0.5) * ~lamp
        lab[..., 2] += k * (np.clip(L - 0.6, 0, 1) * 1.6 - np.clip(0.5 - L, 0, 1) * 2.2) * ~lamp

        # silhouettes: a pixel is an edge when something clearly farther away sits next to it
        edge = np.zeros((4, h, w), bool)
        for n, (dy, dx) in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))):
            d2 = np.roll(depth, (-dy, -dx), (0, 1))
            o2 = np.roll(obj, (-dy, -dx), (0, 1))
            e = (d2 > depth * 1.012 + 0.12) & (o2 != obj)
            e[0 if dy < 0 else -1 if dy > 0 else slice(None), 0 if dx < 0 else -1 if dx > 0 else slice(None)] = False
            edge[n] = e
        thin = (edge[0] & edge[1]) | (edge[2] & edge[3])  # wires and poles stay their own colour
        ink = edge.any(0) & ~thin & ~lamp
        top = edge[0] & (sun > 0.25) & ~lamp
        ink &= ~(top & (v["rim"] > 0))
        lab[ink, 0] *= 1 - 0.62 * v["outline"]
        lab[ink, 1:] *= 1 - 0.25 * v["outline"]
        lab[top, 0] += 0.22 * v["rim"]
        lab[..., 0] = np.clip(lab[..., 0], 0, 1)

        pal = pick(lab, v["colors"], f.seed, console() if v["palette"] == "console" else None)
        q = 2 ** v["bits"] - 1
        rgb = np.round(np.clip(to_rgb(pal), 0, 1) * q) / q
        pal = to_lab(rgb).astype(np.float32)
        n, tile = v["tile_colors"], 8
        ok = tile_choice(lab, pal, min(n, len(pal)), tile) if n else np.ones(((h + 7) // 8, (w + 7) // 8, len(pal)), bool)
        a, b, t = nearest(lab, pal, ok, 0.16, tile)
        if v["clean"]:
            for _ in range(2):
                s = [np.roll(a, d, ax) for ax in (0, 1) for d in (1, -1)]
                lone = ~np.any([a == q for q in s], 0) & ~lamp & ~thin
                a, t = np.where(lone, s[2], a), np.where(lone, 0, t)
        steps = np.floor(t * 8 + 0.5) / 8  # few, tidy patterns
        grid = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
        a = np.where((grid < steps * v["dither"] * 1.0) & ~ink & ~lamp, b, a)
        return rgb[a].astype(np.float32)
