"""IMAGE 02: THE CAPTAIN'S SECRET. Path-traced interior; the view outside is src/volume.cpp mode 2.
Concept only: every design here is provisional, not final game art."""

import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kloudray"))  # shared engine
from kloudray import *
from kloudray.cli import options

opt = options("02_captains_secret", 56)
sc, spp = opt.scale, opt.spp
s = Scene()
rg = np.random.default_rng(4)
s.mat("wall", (0.10, 0.105, 0.12), (0.17, 0.17, 0.18), rough=0.55, scale=1.3, bump=0.05)
s.mat(
    "floor", (0.10, 0.10, 0.108), (0.20, 0.195, 0.19), rough=0.36, f0=0.06, scale=2.2, bump=0.03, contrast=2.4
)
s.mat("rib", (0.06, 0.062, 0.07), (0.11, 0.11, 0.12), rough=0.42, f0=0.06, scale=3, bump=0.05)
s.mat("man", (0.022, 0.022, 0.026), rough=0.75)
s.mat("dark", (0.03, 0.03, 0.034), rough=0.6)
s.mat("warm", (0, 0, 0), e=(50000, 24000, 9000))
s.mat("hall", (0.45, 0.38, 0.30), rough=0.8)
s.mat("led", (0, 0, 0), e=(5, 1.5, 0.5))
s.mat("led2", (0, 0, 0), e=(0.5, 2.6, 2.0))
s.mat("metal", (0.35, 0.35, 0.37), rough=0.35, metal=1, scale=6, bump=0.05)
X = 4.4
Hh = 3.45
zb = -5.0
zf = 4.0
# floor plates
xs = np.linspace(-X, X, 8)
zs = np.arange(zb, zf + 0.01, 1.125)
for i in range(7):
    for j in range(len(zs) - 1):
        s.box(
            ((xs[i] + xs[i + 1]) / 2, -0.03 + rg.uniform(-0.003, 0.003), (zs[j] + zs[j + 1]) / 2),
            ((xs[1] - xs[0]) / 2 - 0.008, 0.03, 0.5625 - 0.008),
            "floor",
            bev=0.008,
        )
s.box((0, -0.12, 0), (6, 0.05, 6), "dark")
s.box((0, Hh + 0.1, -0.5), (X + 0.3, 0.1, 5), "wall")
for sg in (-1, 1):
    s.box((sg * (X + 0.1), Hh / 2, -0.5), (0.1, Hh / 2 + 0.1, 5), "wall")
    for z in np.arange(-4.2, 4, 1.35):
        s.box((sg * (X - 0.10), Hh / 2, z), (0.13, Hh / 2, 0.10), "rib", bev=0.03)
        s.box((sg * (X - 0.42), Hh - 0.30, z), (0.10, 0.55, 0.09), "rib", R=rot("z", sg * -48), bev=0.03)
        s.box((sg * (X - 0.06), 1.0 + rg.uniform(-0.2, 0.5), z + 0.66), (0.06, 0.42, 0.42), "dark", bev=0.04)
    for k in range(4):
        y = 2.45 + 0.13 * k
        s.tube(
            [(sg * (X - 0.22), y + 0.02 * np.sin(z * 2 + k), z) for z in np.linspace(-5, 4, 24)],
            0.035 + 0.012 * (k % 2),
            "metal",
            10,
        )
for z in np.arange(-4.2, 4, 1.35):
    s.box((0, Hh - 0.07, z), (X, 0.11, 0.10), "rib", bev=0.03)
for k in range(6):
    x = -2.4 + k * 0.9
    s.tube(
        [(x + 0.06 * np.sin(z * 1.3 + k), Hh - 0.24 - 0.03 * (k % 3), z) for z in np.linspace(-5, 3.9, 20)],
        0.028 + 0.01 * (k % 3),
        "dark",
        8,
    )
# window wall: polygon opening
wl, wr, wb, wt = -3.75, 3.75, 0.42, 3.12
s.box((0, wb / 2, zf + 0.15), (X + 0.1, wb / 2, 0.22), "wall", bev=0.03)
s.box((0, (wt + Hh) / 2 + 0.1, zf + 0.15), (X + 0.1, (Hh - wt) / 2 + 0.1, 0.22), "wall", bev=0.03)
for sg in (-1, 1):
    s.box((sg * (X + 3.75) / 2, Hh / 2, zf + 0.15), ((X - 3.75) / 2 + 0.05, Hh / 2, 0.22), "wall", bev=0.03)


def strut(a, b, w, d=0.17):
    a = np.array(a, float)
    b = np.array(b, float)
    v = b - a
    L = np.linalg.norm(v)
    ang = np.degrees(np.arctan2(v[1], v[0]))
    s.box(((a + b) / 2)[0:2].tolist() + [zf + 0.1], (L / 2, w, d), "rib", R=rot("z", ang), bev=0.025)


strut((-2.35, wb), (-1.85, wt), 0.085)
strut((0.95, wb), (1.75, wt), 0.10)
strut((1.42, 2.02), (3.8, 1.72), 0.06)
strut((-3.8, 2.45), (-2.0, 2.2), 0.055)
strut((-3.75, 0.42), (-3.2, wb), 0.2)
strut((-3.9, 1.1), (-3.0, 0.35), 0.09)
strut((3.9, 1.05), (3.1, 0.35), 0.09)
strut((-3.9, 2.5), (-3.1, 3.2), 0.09)
strut((3.9, 2.5), (3.1, 3.2), 0.09)
strut((wl, wb), (wr, wb), 0.07, 0.25)
strut((wl, wt), (wr, wt), 0.07, 0.25)
# rail
s.tube([(x, 1.02, 3.35) for x in np.linspace(-3.7, 3.7, 20)], 0.026, "metal", 12)
for x in (-3.5, -2.1, -0.2, 1.6, 3.4):
    s.cyl((x, 0, 3.35), (x, 1.02, 3.35), 0.02, "metal", 10)
# side consoles
for sg, z in ((-1, 1.6), (1, 0.9), (1, 2.3)):
    s.box((sg * 3.75, 0.45, z), (0.42, 0.45, 0.55), "dark", bev=0.05)
    s.box((sg * 3.68, 0.96, z), (0.44, 0.05, 0.55), "rib", R=rot("z", sg * 14), bev=0.02)
    for k in range(3):
        s.box(
            (sg * (3.45 + 0.12 * k), 1.02 + 0.03 * k, z - 0.3 + 0.22 * k),
            (0.02, 0.008, 0.02),
            "led" if k == 1 else "led2",
        )
s.box((-3.45, 0.2, -0.2), (0.35, 0.2, 0.3), "dark", R=rot("y", 12), bev=0.04)
s.box((-3.5, 0.52, -0.22), (0.25, 0.12, 0.22), "rib", R=rot("y", -8), bev=0.03)
# back wall with doorway
dx0, dx1, dh = 1.25, 2.45, 2.12
s.box(((-X + dx0) / 2, Hh / 2, zb), ((X + dx0) / 2, Hh / 2, 0.12), "wall")
s.box(((X + dx1) / 2, Hh / 2, zb), ((X - dx1) / 2, Hh / 2, 0.12), "wall")
s.box(((dx0 + dx1) / 2, (Hh + dh) / 2, zb), (0.7, (Hh - dh) / 2, 0.12), "wall")
s.box((3.2, 2.95, -9.2), (0.045, 0.045, 0.03), "warm")
# corridor shell
s.box((2.9, -0.03, -7.3), (1.9, 0.03, 2.2), "hall")
# captain
human(
    s,
    "man",
    (-1.02, 0, 2.62),
    0,
    lh=(0.04, 0.97, -0.19),
    rh=(-0.05, 0.94, -0.20),
    lf=(0.13, 0, 0.02),
    rf=(-0.13, 0, -0.03),
    le=(1, -0.1, -0.6),
    re=(-1, -0.1, -0.6),
    look=(0.0, -0.10, 1),
    res=0.008,
    scale=1.03,
)
# one crew member in the doorway behind the camera (only the shadow is seen)
human(
    s,
    "man",
    (1.88, 0, -5.0),
    -18,
    rh=(-0.30, 1.0, 0.12),
    lh=(0.27, 0.93, 0.06),
    lf=(0.13, 0, 0.05),
    rf=(-0.12, 0, -0.04),
    scale=1.0,
)
h = 2560 if sc > 0.6 else 1024
E = volume(2, 2 * h, h, "web")
E = cv2.remap(
    E,
    *[
        q.astype(np.float32)
        for q in np.meshgrid(
            (np.arange(2 * h) - h) * 1.75 + h, (np.arange(h) - h / 2) * 1.75 + h / 2 + h * 0.03
        )
    ],
    cv2.INTER_CUBIC,
    borderMode=cv2.BORDER_REFLECT
)
E = np.maximum(E, 0)
s.write(
    work("02_captains_secret.scn"),
    2560,
    1440,
    spp,
    5,
    cam=(0.75, 1.38, -4.35),
    tgt=(0.12, 1.45, 4),
    fov=47,
    env=E,
    portal=[(wl, wb, zf + 0.3), (wr - wl, 0, 0), (0, wt - wb, 0)],
    fog=0.012,
    fogbox=[-6, -1, -11, 6, 4, 4.3],
    fogc=(0.95, 0.95, 0.95),
    fogg=0.45,
    clamp=5,
    envcam=0.36,
)
render(work("02_captains_secret.scn"), work("02_captains_secret.raw"), sc)
# --- grade
c, d, n = load(work("02_captains_secret.raw"))
k = c.shape[1] / 2560
im = film(bloom(c, 0.14, k), 2.4)
im = paint(im, max(2, 5 * k), 0.55)
finish(usm(im, 1.3, 0.35), opt.out, vig=0.35, con=1.08, sat=1.08)

print("wrote", opt.out)
