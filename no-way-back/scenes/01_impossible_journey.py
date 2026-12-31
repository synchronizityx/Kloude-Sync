"""IMAGE 01: THE IMPOSSIBLE JOURNEY. Volumetric gas canyon (kloudray/src/volume.cpp, mode 1) plus a small 2D-drawn provisional ship.
Concept only: every design here is provisional, not final game art."""

import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kloudray"))  # shared engine
from kloudray import *
from kloudray.cli import options

opt = options("01_impossible_journey", 1)
sc, spp = opt.scale, opt.spp
w = int(2560 * sc)
h = int(1440 * sc)
k = w / 2560
c = volume(1, w, h, "canyon").copy()
m = cv2.medianBlur(c, 3)
c = np.where(np.abs(c - m) > 0.35 * (m + 0.02), m, c)  # despeckle
# tiny provisional ship, drawn 4x supersampled into the bright gap
S = 4
R = int(150 * k)
cx, cy = int(1316 * k), int(700 * k)
ov = np.zeros((2 * R * S, 2 * R * S), np.float32)
A = np.radians(-14)


def P(x, y):
    q = np.array([[np.cos(A), -np.sin(A)], [np.sin(A), np.cos(A)]]) @ np.array([x, y]) * k * S
    return (int(round((R * S + q[0]) * 16)), int(round((R * S + q[1]) * 16)))


def poly(p, m=1.0):
    cv2.fillPoly(ov, [np.array([P(*q) for q in p])], m, cv2.LINE_AA, 4)


poly([(-19, -3), (-9, -5.5), (8, -4.5), (19, -0.5), (20, 1.5), (9, 4.5), (-12, 5), (-19, 3)])
poly([(-15, -4), (-20, -11), (-12, -11), (-3, -4)])
poly([(-9, 4), (-15, 10), (-6, 10), (2, 4)])
poly([(2, -4), (4, -8), (9, -8), (10, -4)])
poly([(-25, -2), (-18, -2.6), (-18, 2.6), (-25, 2)])
ov = cv2.resize(ov, (2 * R, 2 * R), interpolation=cv2.INTER_AREA)[..., None]
y0, x0 = cy - R, cx - R
reg = c[y0 : y0 + 2 * R, x0 : x0 + 2 * R]
Y, X = np.mgrid[0 : 2 * R, 0 : 2 * R] - R
rim = np.clip((ov - np.roll(ov, (-1, -1), (0, 1))) * 1.5, 0, 1)
reg[:] = reg * (1 - ov * 0.965) + ov * np.array([0.035, 0.022, 0.03]) + rim * np.array([1.4, 0.6, 0.35]) * 0.5


def dot(x, y, col, r):
    p = np.array(P(x, y)) / 16 / S - R
    g = np.exp(-((X - p[0]) ** 2 + (Y - p[1]) ** 2) / (2 * (r * k) ** 2))[..., None]
    reg[:] = reg + g * np.array(col)


dot(13, -0.5, (9, 11, 12), 1.1)
dot(5, -6.3, (6, 7, 7), 0.8)
dot(-26, 0, (30, 34, 40), 1.7)
# faint wake falling behind toward the viewer
t = np.linspace(0, 1, 260)
bx = cx + k * (-26 * np.cos(A)) - k * (430 * t + 70 * t * t)
by = cy - k * 26 * np.sin(A) + k * (118 * t + 250 * t * t)
L = np.zeros((h, w), np.float32)
for i in range(len(t) - 1):
    cv2.line(
        L,
        (int(bx[i] * 16), int(by[i] * 16)),
        (int(bx[i + 1] * 16), int(by[i + 1] * 16)),
        float((1 - t[i]) ** 1.7),
        max(1, int((1.6 + 2.2 * t[i]) * k)),
        cv2.LINE_AA,
        4,
    )
L = cv2.GaussianBlur(L, (0, 0), 1.1 * k + 0.2) + 0.5 * cv2.GaussianBlur(L, (0, 0), 5 * k)
c = c + L[..., None] * np.array([0.75, 0.95, 1.1]) * 0.55
c = c.astype(np.float32)
im = film(bloom(c, 0.14, k), 1.0)
im[y0 : y0 + 2 * R, x0 : x0 + 2 * R] *= (
    1
    - 0.72
    * ov
    * (
        1
        - np.clip(
            sum(
                np.exp(
                    -(
                        (X - (np.array(P(*q)) / 16 / S - R)[0]) ** 2
                        + (Y - (np.array(P(*q)) / 16 / S - R)[1]) ** 2
                    )
                    / (2 * (1.6 * k) ** 2)
                )
                for q in ((13, -0.5), (5, -6.3))
            ),
            0,
            1,
        )
    )[..., None]
)
im = paint(im, max(2, 4 * k), 0.5)
finish(usm(im, 1.4, 0.5), opt.out, vig=0.42, con=1.12, sat=1.08, grain=0.014)

print("wrote", opt.out)
