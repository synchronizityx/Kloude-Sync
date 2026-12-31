"""IMAGE 04: THE UNKNOWN PLANET. Path-traced porous (gyroid) towers, procedural sky.
Concept only: every design here is provisional, not final game art."""

import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kloudray"))  # shared engine
from kloudray import *
from kloudray.cli import options

opt = options("04_unknown_planet", 36)
sc, spp = opt.scale, opt.spp
s = Scene()
rg = np.random.default_rng(5)
s.mat(
    "rock",
    (0.42, 0.075, 0.115),
    (0.70, 0.27, 0.23),
    rough=0.75,
    scale=0.09,
    bump=0.10,
    contrast=2.2,
    strat=0.7,
)
s.mat(
    "near", (0.10, 0.045, 0.055), (0.24, 0.11, 0.10), rough=0.7, scale=1.1, bump=0.14, contrast=2, strat=0.4
)
s.mat("water", (0.012, 0.022, 0.022), rough=0.10, f0=0.035)
s.mat("suit", (0.07, 0.06, 0.065), (0.12, 0.10, 0.10), rough=0.7, scale=9)
# --- porous towers: gyroid shell carved out of soft tower masses
res = 1.2 if sc > 0.5 else 2.2  # tower voxel size, metres
lo = np.array([-210, -6, 60.0])
hi = np.array([210, 168, 470.0])
T = [
    (-95, 190, 46, 120),
    (-30, 300, 52, 150),
    (62, 235, 40, 98),
    (135, 330, 60, 140),
    (-165, 330, 50, 110),
    (28, 135, 13, 30),
    (-52, 118, 10, 22),
    (98, 150, 16, 44),
    (-128, 130, 20, 52),
    (10, 430, 70, 128),
    (175, 200, 24, 70),
]


def land(X, Y, Z):
    w = (fbA(X * 0.018, Y * 0.012, Z * 0.018, 3) - 0.5) * 46
    w2 = (fbA(X * 0.018 + 9, Y * 0.012 + 4, Z * 0.018, 3) - 0.5) * 46
    m = np.full(X.shape, -9e9, np.float32)
    for x, z, r, h in T:
        t = np.clip(Y / h, 0, 1.2)
        rr = r * (1.12 - 0.62 * t**1.4 + 0.10 * np.sin(Y * 0.09 + x))
        d = rr - np.sqrt((X + w * 0.55 - x - h * 0.10 * np.sin(t * 2.2 + x)) ** 2 + (Z + w2 * 0.55 - z) ** 2)
        d = np.minimum(d, (h - Y) * 0.8)
        m = np.maximum(m, d)
    k = 0.150
    x, y, z = (X + w * 0.5) * k, (Y * 0.62) * k, (Z + w2 * 0.5) * k
    g = np.sin(x) * np.cos(y) + np.sin(y) * np.cos(z) + np.sin(z) * np.cos(x)
    sh = 0.27 - np.abs(g + 0.25)
    d = np.minimum(m, sh * 9.0)
    fl = (fbA(X * 0.03, Y * 0, Z * 0.03, 4) - 0.56) * 16 - Y  # low shoals
    return -np.maximum(d, fl) - (fbA(X * 0.16, Y * 0.30, Z * 0.16, 3) - 0.5) * 1.8


s.sdf(land, lo, hi, res, "rock")
s.quad((-3000, 0, -400), (-3000, 0, 4000), (3000, 0, 4000), (3000, 0, -400), "water")


# --- foreground ledge
def ledge(X, Y, Z):
    top = (
        11.2
        + 1.4 * (fbA(X * 0.10, Y * 0, Z * 0.10, 4) - 0.5) * 2
        - 0.10 * np.maximum(0, X + 3)
        - 0.9 * np.maximum(0, Z - 8.5 + 0.55 * X + 4 * (fbA(X * 0.22, Y * 0.05, Z * 0.22, 3) - 0.5))
    )
    return (Y - top) * 0.6 - (fbA(X * 0.55, Y * 1.1, Z * 0.55, 4) - 0.5) * 1.0


s.sdf(ledge, (-26, -2, -12), (30, 15.5, 30), 0.16, "near")
import numpy as _n


def gy(x, z):
    Y = np.arange(16, 4, -0.02, dtype=np.float32)
    d = ledge(np.full_like(Y, x), Y, np.full_like(Y, z))
    i = np.argmax(d < 0)
    return float(Y[i]) - 0.03


def person(x, z, yaw, **k):
    human(s, "suit", (x, gy(x, z), z), yaw, suit=True, pack=True, res=0.014, **k)


person(
    1.9,
    6.0,
    -8,
    rh=(-0.26, 0.9, 0.1),
    lh=(0.28, 0.95, 0.12),
    lf=(0.14, 0, 0.12),
    rf=(-0.12, 0, -0.10),
    look=(0, 0.35, 1),
)
person(0.7, 6.3, 14, rh=(-0.52, 1.62, 0.42), re=(-1, -0.4, 0), lh=(0.27, 0.9, 0.05), look=(-0.2, 0.25, 1))
person(
    3.7,
    4.3,
    -20,
    pelvis=(0, 0.90, 0.0),
    chest=(0, 1.30, 0.10),
    lf=(0.12, 0.03, 0.34),
    rf=(-0.12, 0, -0.30),
    lh=(0.26, 0.98, 0.30),
    rh=(-0.27, 0.88, -0.20),
)
# --- sky
h = 1024
V, U = np.mgrid[0:h, 0 : 2 * h].astype(np.float32)
th = (V + 0.5) / h * np.pi
ph = ((U + 0.5) / (2 * h) - 0.5) * 2 * np.pi
D = np.stack([np.sin(th) * np.sin(ph), np.cos(th), np.sin(th) * np.cos(ph)], -1)
sun = nz((-0.30, 0.235, 1))
mu = D @ sun.astype(np.float32)
el = np.clip(D[..., 1], 0, 1)
zen = np.array([0.035, 0.17, 0.22])
hor = np.array([0.70, 0.88, 0.46])
sky = hor * np.exp(-el * 4.2)[..., None] + zen * (1 - np.exp(-el * 4.2))[..., None]
sky += (
    np.array([1.5, 0.85, 0.32]) * (np.clip(mu, 0, 1) ** 14 * 0.36)[..., None]
    + np.array([3.0, 2.0, 0.9]) * (np.clip(mu, 0, 1) ** 350)[..., None]
)
P = D / np.maximum(0.10, D[..., 1:2] + 0.06)
q = fbA(
    P[..., 0] * 0.55 + 0.4 * fbA(P[..., 0], P[..., 2], P[..., 0] * 0, 3),
    P[..., 2] * 1.7,
    P[..., 0] * 0 + 3,
    6,
)
cl = np.clip((q - 0.47) * 4.5, 0, 1) * np.clip(el * 9, 0, 1)
sky = (
    sky * (1 - 0.62 * cl[..., None])
    + cl[..., None] * (np.array([0.75, 0.34, 0.28]) * (0.35 + 1.5 * np.clip(mu, 0, 1) ** 6)[..., None]) * 0.62
)
E = sky.astype(np.float32)
s.write(
    work("04_unknown_planet.scn"),
    2560,
    1440,
    spp,
    5,
    cam=(2.6, 13.1, -6.8),
    tgt=(-4.0, 26.5, 100),
    fov=44,
    env=E,
    sun=sun,
    sunc=(15, 9.6, 5.4),
    sunr=0.012,
    fog=0.0015,
    fogh=48,
    fogy=0,
    fogbox=[-900, 0, -60, 900, 260, 1500],
    fogc=(0.95, 0.95, 0.92),
    fogg=0.62,
    clamp=5,
)
render(work("04_unknown_planet.scn"), work("04_unknown_planet.raw"), sc)
# --- grade
c, d, n = load(work("04_unknown_planet.raw"))
k = c.shape[1] / 2560
im = film(bloom(c, 0.13, k), 0.95)
im = paint(im, max(2, 5 * k), 0.6)
finish(usm(im, 1.3, 0.4), opt.out, vig=0.22, con=1.08, sat=1.22)

print("wrote", opt.out)
