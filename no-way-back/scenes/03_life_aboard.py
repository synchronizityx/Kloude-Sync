"""IMAGE 03: LIFE ABOARD THE SHIP. Path-traced interior.
Concept only: every design here is provisional, not final game art."""

import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kloudray"))  # shared engine
from kloudray import *
from kloudray.cli import options

opt = options("03_life_aboard", 64)
sc, spp = opt.scale, opt.spp
s = Scene()
rg = np.random.default_rng(11)
s.mat("wall", (0.20, 0.21, 0.20), (0.36, 0.36, 0.33), rough=0.6, scale=2.2, bump=0.05, contrast=2.2)
s.mat("wall2", (0.16, 0.20, 0.20), (0.27, 0.31, 0.29), rough=0.55, scale=3, bump=0.04)
s.mat("patch", (0.42, 0.24, 0.10), (0.55, 0.36, 0.18), rough=0.6, scale=4, bump=0.06)
s.mat("floor", (0.07, 0.07, 0.07), (0.20, 0.18, 0.15), rough=0.42, scale=3.5, bump=0.06, contrast=2.6)
s.mat("metal", (0.42, 0.40, 0.37), rough=0.38, metal=1, scale=8, bump=0.06)
s.mat("pipe", (0.30, 0.16, 0.09), (0.42, 0.27, 0.17), rough=0.45, scale=6, bump=0.05)
s.mat("dark", (0.045, 0.045, 0.05), (0.08, 0.08, 0.08), rough=0.6, scale=5)
s.mat("man", (0.011, 0.011, 0.013), rough=0.8)
s.mat("cl1", (0.30, 0.20, 0.15), (0.42, 0.30, 0.22), rough=0.9, scale=12, bump=0.1)
s.mat("cl2", (0.16, 0.20, 0.24), (0.24, 0.29, 0.32), rough=0.9, scale=12, bump=0.1)
s.mat("cl3", (0.45, 0.42, 0.36), (0.6, 0.56, 0.48), rough=0.9, scale=12, bump=0.1)
s.mat("lamp", (0, 0, 0), e=(330, 175, 70))
s.mat("cool", (0, 0, 0), e=(3.6, 6.6, 7.0))
s.mat("work", (0, 0, 0), e=(120, 92, 58))
s.mat("red", (0, 0, 0), e=(14, 1.2, 0.4))
s.mat("scr", (0, 0, 0), e=(0.8, 2.6, 2.2))
s.mat("amb", (0, 0, 0), e=(7, 3.2, 0.8))
s.mat("wood", (0.20, 0.12, 0.07), (0.33, 0.21, 0.12), rough=0.45, scale=5, strat=0.6)
L = 9.6
# hull section: chamfered; walls x=+-1.75, height 2.25
sec = [
    (-1.75, 0.35),
    (-1.45, 0),
    (1.45, 0),
    (1.75, 0.35),
    (1.75, 1.72),
    (1.15, 2.28),
    (-1.15, 2.28),
    (-1.75, 1.72),
]
for k in range(8):
    a = sec[k]
    b = sec[(k + 1) % 8]
    m = "floor" if k == 1 else "wall"
    for j in range(8):
        z0 = -1.4 + j * 1.375
        z1 = z0 + 1.36
        s.quad((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1), m)
    s.quad(
        (a[0] * 1.03, a[1] * 1.03 - 0.03, -1.5),
        (b[0] * 1.03, b[1] * 1.03 - 0.03, -1.5),
        (b[0] * 1.03, b[1] * 1.03 - 0.03, L),
        (a[0] * 1.03, a[1] * 1.03 - 0.03, L),
        "dark",
    )
for j in range(8):  # ribs
    z = -1.4 + j * 1.375
    P = [np.array([x * 0.985, y * 0.985 + 0.02, z]) for x, y in sec]
    for k in [0, 2, 3, 4, 5, 6, 7]:
        a, b = P[k], P[(k + 1) % 8]
        v = b - a
        l = np.linalg.norm(v)
        s.box(
            (a + b) / 2,
            (l / 2 + 0.02, 0.045, 0.055),
            "wall2",
            R=rot("z", np.degrees(np.arctan2(v[1], v[0]))),
            bev=0.012,
        )
# floor grating strips
for z in np.arange(-1.2, L, 0.23):
    s.box((0, 0.012, z), (0.55, 0.012, 0.085), "metal", bev=0.006)
# back bulkhead with hatch opening
for c, h in (
    ((-1.2, 1.15, L), (0.65, 1.2, 0.08)),
    ((1.2, 1.15, L), (0.65, 1.2, 0.08)),
    ((0, 2.15, L), (0.6, 0.2, 0.08)),
):
    s.box(c, h, "wall2")
s.quad((-1.4, -0.2, 12.4), (1.4, -0.2, 12.4), (1.4, 2.4, 12.4), (-1.4, 2.4, 12.4), "cool")
s.box((0, -0.03, 11), (1.5, 0.03, 1.6), "floor")
for sg in (-1, 1):
    s.box((sg * 0.60, 1, L - 0.1), (0.06, 1.0, 0.10), "patch", bev=0.02)
s.box((0, 2.0, L - 0.1), (0.66, 0.06, 0.10), "patch", bev=0.02)
# ceiling pipes and cables
for x, y, r, m in (
    (-0.85, 2.12, 0.055, "pipe"),
    (-0.68, 2.15, 0.03, "metal"),
    (-0.98, 2.0, 0.035, "metal"),
    (0.78, 2.10, 0.07, "metal"),
    (0.98, 2.02, 0.03, "pipe"),
    (0.30, 2.2, 0.025, "dark"),
    (0.22, 2.2, 0.02, "dark"),
):
    s.tube([(x, y, z) for z in np.linspace(-1.4, L, 6)], r, m, 14)
    for z in np.arange(-0.6, L, 1.7):
        s.cyl((x, y, z), (x, y, z + 0.09), r * 1.35, "dark", 14)
s.tube([(0.78, 2.10, 3.05), (0.78, 2.10, 3.42)], 0.092, "cl3", 14)
s.tube([(0.78, 2.10, 3.1), (0.78, 2.10, 3.16)], 0.1, "patch", 14)  # wrapped repair
for k in range(5):  # sagging cables
    z0 = 0.4 + k * 1.6
    x0 = -0.2 - 0.12 * k % 0.5
    s.tube(
        [
            (x0 + 0.5 * t, 2.2 - 0.30 * np.sin(np.pi * t) * (1 + 0.3 * (k % 2)), z0 + 1.3 * t)
            for t in np.linspace(0, 1, 14)
        ],
        0.012,
        "dark",
        8,
    )
# wall clutter
for sg in (-1, 1):
    for j in range(7):
        z = -0.72 + j * 1.375
        if sg == 1 and j == 2:
            continue
        if sg == -1 and j in (2, 3):
            continue
        for k in range(rg.integers(2, 4)):
            y = rg.uniform(0.6, 1.55)
            h = rg.uniform(0.10, 0.26)
            w = rg.uniform(0.12, 0.42)
            d = rg.uniform(0.04, 0.12)
            s.box(
                (sg * (1.74 - d), y, z + rg.uniform(-0.25, 0.25)),
                (d, h, w),
                rg.choice(["wall2", "dark", "patch", "wall2"]),
                bev=0.02,
            )
        if rg.random() < 0.8:
            s.box(
                (sg * 1.55, rg.uniform(1.1, 1.5), z + 0.2),
                (0.012, 0.012, 0.012),
                rg.choice(["red", "amb", "scr"]),
            )
        s.tube(
            [(sg * 1.70, 0.5 + 0.03 * np.sin(t * 9), z - 0.55 + 1.2 * t) for t in np.linspace(0, 1, 10)],
            0.022,
            "pipe",
            8,
        )
s.box((1.62, 1.30, 3.25), (0.02, 0.13, 0.20), "scr", R=rot("z", 8))
s.box((1.66, 1.30, 3.25), (0.04, 0.17, 0.24), "dark", R=rot("z", 8), bev=0.02)
# bunks on left (z 2.1..4.8)
for y in (0.55, 1.32):
    s.box((-1.38, y, 3.3), (0.36, 0.035, 1.0), "wall2", bev=0.015)
    s.box((-1.36, y + 0.075, 3.3), (0.33, 0.05, 0.96), "cl2" if y < 1 else "cl1", bev=0.03)
for z in (2.28, 4.32):
    s.cyl((-1.03, 0, z), (-1.03, 2.15, z), 0.022, "metal", 12)


# blanket over sleeper + dangling arm on upper bunk
def blk(X, Y, Z):
    r = 0.17 + 0.05 * np.sin(Z * 3.1 + 1) + 0.03 * np.cos(Z * 7)
    d = np.sqrt(((X + 1.38) / 1.35) ** 2 + ((Y - 1.42) / 1.05) ** 2) - r
    d = np.maximum(d, np.abs(Z - 3.2) - 0.80)
    return d - 0.03 * (
        fbA((X * 7).astype(np.float32), (Y * 7).astype(np.float32), (Z * 4).astype(np.float32), 3) - 0.5
    )


s.sdf(blk, (-1.75, 1.36, 2.2), (-1.0, 1.85, 4.2), 0.014, "cl2")
s.tube(
    [(-1.12, 1.47, 3.62), (-1.0, 1.40, 3.60), (-0.97, 1.12, 3.58), (-0.975, 0.92, 3.55), (-0.97, 0.86, 3.55)],
    [0.05, 0.046, 0.038, 0.036, 0.028],
    "man",
    12,
)
# laundry line across the aisle
s.tube(
    [(-1.1 + 2.35 * t, 1.98 - 0.13 * np.sin(np.pi * t), 5.65 + 0.2 * t) for t in np.linspace(0, 1, 20)],
    0.006,
    "cl3",
    6,
)


def cloth(x, w, h, m, z=5.75, sd=0):
    U, Vv = np.meshgrid(np.linspace(0, 1, 24), np.linspace(0, 1, 24))
    t0 = (x + 1.1) / 2.35
    y = 1.98 - 0.13 * np.sin(np.pi * (t0 + w * U / 2.35))
    X = x + w * U + 0.02 * np.sin(Vv * 5 + sd)
    Y = y - h * Vv
    Z = 5.65 + 0.2 * t0 + 0.035 * np.sin(U * 11 + sd) * Vv + 0.03 * np.sin(U * 5 + 2 * sd) * Vv
    v = np.stack([X, Y, Z], -1).reshape(-1, 3)
    F = []
    for i in range(23):
        for j in range(23):
            a = i * 24 + j
            F += [[a, a + 1, a + 24], [a + 1, a + 25, a + 24]]
    s.mesh(v, F, m)


cloth(-0.86, 0.40, 0.52, "cl3", sd=1)
cloth(-0.36, 0.12, 0.30, "cl1", sd=2)
cloth(-0.20, 0.12, 0.27, "cl1", sd=3)
cloth(0.52, 0.48, 0.60, "cl2", sd=4)
# table, off-axis right
tz = 3.55
s.box((0.55, 0.74, tz), (0.52, 0.025, 0.70), "wood", bev=0.015)
s.cyl((0.55, 0, tz), (0.55, 0.74, tz), 0.05, "metal")
s.box((0.55, 0.02, tz), (0.25, 0.02, 0.25), "dark", bev=0.01)


def mug(x, z, m="cl3"):
    s.lathe(
        [(0, 0.0), (0.036, 0), (0.040, 0.09), (0.034, 0.09), (0.031, 0.012), (0, 0.012)], (x, 0.766, z), m, 20
    )


mug(0.30, 3.12)
mug(0.78, 3.35, "patch")
mug(0.35, 3.95, "cl2")
s.lathe(
    [(0, 0), (0.05, 0), (0.09, 0.045), (0.082, 0.045), (0.045, 0.008), (0, 0.008)],
    (0.62, 0.766, 3.05),
    "metal",
    24,
)
s.lathe(
    [(0, 0), (0.05, 0), (0.09, 0.045), (0.082, 0.045), (0.045, 0.008), (0, 0.008)],
    (0.55, 0.766, 3.88),
    "metal",
    24,
)
for k in range(5):
    s.box(
        (0.70 + rg.uniform(-0.06, 0.06), 0.770 + 0.004 * k, 3.68 + rg.uniform(-0.04, 0.04)),
        (0.075, 0.0018, 0.11),
        "cl3",
        R=rot("y", rg.uniform(-25, 25)),
    )
# hanging lamp
lx, ly = 0.50, 1.56
s.cyl((lx, 2.25, tz), (lx, ly + 0.14, tz), 0.008, "dark", 8)
s.lathe(
    [(0.035, 0.15), (0.05, 0.13), (0.19, 0.0), (0.185, 0.0), (0.045, 0.12), (0, 0.12)],
    (lx, ly, tz),
    "patch",
    36,
)
s.lathe([(0, 0.035), (0.045, 0.04), (0.05, 0.075), (0, 0.10)], (lx, ly, tz), "lamp", 20)


# stools
def stool(x, z):
    s.cyl((x, 0.42, z), (x, 0.47, z), 0.17, "cl1", 28)
    s.cyl((x, 0, z), (x, 0.42, z), 0.03, "metal")


stool(-0.16, 3.30)
stool(0.55, 4.62)
stool(0.62, 2.52)
# crew: near seated with back to us, far seated facing, side seated
human(
    s,
    "man",
    (-0.16, 0, 3.30),
    82,
    pelvis=(0, 0.60, 0),
    chest=(0.02, 1.0, 0.10),
    head=(0.03, 1.27, 0.17),
    look=(0.1, -0.25, 1),
    lf=(0.18, 0, 0.32),
    rf=(-0.16, 0, 0.28),
    lh=(0.22, 0.80, 0.45),
    rh=(-0.06, 0.82, 0.50),
    le=(1, -0.6, -0.2),
    re=(-1, -0.6, -0.2),
    res=0.009,
)
human(
    s,
    "man",
    (0.55, 0, 4.62),
    180,
    pelvis=(0, 0.60, 0),
    chest=(0, 0.99, 0.13),
    head=(0.0, 1.24, 0.23),
    look=(-0.1, -0.45, 1),
    lf=(0.16, 0, 0.30),
    rf=(-0.16, 0, 0.30),
    lh=(0.10, 1.10, 0.36),
    rh=(-0.22, 0.80, 0.42),
    le=(0.8, -0.9, 0.3),
    re=(-1, -0.6, -0.2),
    res=0.009,
)
# standing, leaning at left bunk post holding mug
human(
    s,
    "man",
    (-0.72, 0, 4.75),
    128,
    pelvis=(0, 0.94, -0.05),
    chest=(0.02, 1.36, -0.12),
    look=(0.15, -0.12, 1),
    lf=(0.12, 0, 0.10),
    rf=(-0.10, 0, 0.16),
    lh=(0.10, 1.18, 0.22),
    rh=(-0.16, 1.08, 0.16),
    le=(1, -0.8, -0.2),
    re=(-1, -0.8, -0.2),
    res=0.010,
)
# kneeling at open panel, right foreground, with work light
s.box((1.60, 0.62, 1.35), (0.10, 0.34, 0.36), "dark", bev=0.01)
s.box((1.38, 0.60, 0.90), (0.012, 0.33, 0.30), "wall2", R=rot("y", -52), bev=0.008)
for k in range(9):
    s.tube(
        [
            (1.50, 0.34 + 0.06 * k, 1.08),
            (1.44 - 0.02 * (k % 3), 0.36 + 0.055 * k, 1.2 + 0.03 * k),
            (1.50, 0.40 + 0.05 * k, 1.60),
        ],
        0.010 + 0.004 * (k % 2),
        "patch" if k % 3 == 0 else "pipe",
        8,
    )
s.box((1.50, 1.00, 1.62), (0.035, 0.022, 0.035), "work")
s.box((1.50, 1.035, 1.62), (0.05, 0.018, 0.05), "dark")
human(
    s,
    "man",
    (0.86, 0, 1.52),
    82,
    pelvis=(0, 0.42, -0.12),
    chest=(0, 0.80, 0.06),
    head=(0, 1.06, 0.16),
    look=(0, -0.25, 1),
    lf=(0.13, 0, 0.26),
    rf=(-0.12, 0, -0.42),
    rkp=(0, -1, 0.7),
    lh=(0.10, 0.62, 0.52),
    rh=(-0.10, 0.80, 0.50),
    le=(1, -0.5, -0.2),
    re=(-1, -0.3, -0.2),
    res=0.008,
)
# figure in far hatch
human(
    s,
    "man",
    (-0.06, 0, L + 0.35),
    176,
    rh=(-0.40, 1.45, 0.05),
    re=(-1, -0.2, 0),
    lf=(0.13, 0, 0.06),
    rf=(-0.12, 0, -0.04),
    res=0.011,
)
# crates and net
for c, h, a, m in (
    ((-1.20, 0.24, 1.05), (0.30, 0.24, 0.32), 6, "patch"),
    ((-1.25, 0.66, 1.10), (0.24, 0.17, 0.26), -9, "wall2"),
    ((-1.22, 0.20, 5.3), (0.28, 0.20, 0.35), 4, "dark"),
    ((1.3, 0.22, 5.6), (0.27, 0.22, 0.4), -5, "patch"),
    ((1.32, 0.60, 5.55), (0.22, 0.15, 0.28), 8, "wall2"),
):
    s.box(c, h, m, R=rot("y", a), bev=0.025)
    s.box((c[0], c[1], c[2]), (h[0] * 1.015, 0.02, h[2] * 1.015), "metal", R=rot("y", a))
s.lathe(
    [(0, 0), (0.10, 0), (0.12, 0.05), (0.12, 0.34), (0.09, 0.38), (0, 0.38)], (-0.86, 0, 0.62), "metal", 28
)
s.write(
    work("03_life_aboard.scn"),
    2560,
    1440,
    spp,
    6,
    cam=(-0.42, 1.36, -0.95),
    tgt=(0.12, 1.02, 4.2),
    fov=52,
    fog=0.016,
    fogbox=[-3, -1, -2, 3, 3, 12],
    fogg=0.35,
    clamp=4,
    lens=0.006,
    focus=4.6,
)
render(work("03_life_aboard.scn"), work("03_life_aboard.raw"), sc)
# --- grade
c, d, n = load(work("03_life_aboard.raw"))
k = c.shape[1] / 2560
im = film(bloom(c, 0.13, k), 2.8)
im = paint(im, max(2, 5 * k), 0.55)
finish(usm(im, 1.3, 0.35), opt.out, vig=0.3, con=1.05, sat=1.05)

print("wrote", opt.out)
