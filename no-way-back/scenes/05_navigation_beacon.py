"""IMAGE 05: THE NAVIGATION BEACON. Path-traced storm plain and provisional beacon.
Concept only: every design here is provisional, not final game art."""

import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kloudray"))  # shared engine
from kloudray import *
from kloudray.cli import options

opt = options("05_navigation_beacon", 36)
sc, spp = opt.scale, opt.spp
s = Scene()
rg = np.random.default_rng(8)
s.mat(
    "ground",
    (0.13, 0.15, 0.18),
    (0.36, 0.40, 0.44),
    rough=0.55,
    scale=1.5,
    bump=0.12,
    contrast=2.2,
    strat=0.3,
)
s.mat("suit", (0.10, 0.10, 0.11), (0.20, 0.19, 0.18), rough=0.65, scale=8, bump=0.05)
s.mat("metal", (0.40, 0.40, 0.41), rough=0.36, metal=1, scale=5, bump=0.06)
s.mat("paint", (0.38, 0.36, 0.32), (0.55, 0.52, 0.46), rough=0.55, scale=4, bump=0.05, contrast=2)
s.mat("dark", (0.035, 0.035, 0.04), (0.07, 0.07, 0.075), rough=0.5, scale=6)
s.mat("beac", (0, 0, 0), e=(210, 32, 9))
s.mat("hot", (0, 0, 0), e=(110, 17, 5))
s.mat("hl", (0, 0, 0), e=(420, 430, 400))
s.mat("weld", (0, 0, 0), e=(900, 1000, 1150))
s.mat("cable", (0.05, 0.05, 0.05), rough=0.5)


def H(X, Z):
    if np.ndim(X) == 0:
        return H(np.full((1, 1), X, np.float32), np.full((1, 1), Z, np.float32))[0, 0]
    o = np.zeros_like(X)
    r = np.sqrt((X + 16) ** 2 + (Z - 34) ** 2) + 5 * (fbA(X * 0.10, Z * 0.10, o, 3) - 0.5)
    a = np.sqrt(np.sin(r * 0.62) ** 2 + 0.035)
    am = np.clip((np.sqrt(X**2 + (Z - 6) ** 2) - 2.2) / 9, 0.08, 1) * np.clip((Z - 3.5) / 6, 0.12, 1)
    return (
        np.clip(1 - a, 0, 1) ** 1.6 * 1.9 * am
        + (fbA(X * 0.35, Z * 0.35, o + 2, 4) - 0.5) * 0.5
        + np.clip((r - 46) * -0.02, -1, 1.4) * 0.6
    )


def grid(x0, x1, z0, z1, n, m):
    X, Z = np.meshgrid(np.linspace(x0, x1, n, dtype=np.float32), np.linspace(z0, z1, m, dtype=np.float32))
    Y = H(X, Z)
    dx = np.gradient(Y, X[0, 1] - X[0, 0], axis=1)
    dz = np.gradient(Y, Z[1, 0] - Z[0, 0], axis=0)
    N = np.stack([-dx, np.ones_like(Y), -dz], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    i = np.arange(n * m).reshape(m, n)
    F = np.concatenate(
        [
            np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3),
            np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3),
        ]
    )
    s.mesh(np.stack([X, Y, Z], -1).reshape(-1, 3), F, "ground", N.reshape(-1, 3))


grid(-70, 70, -6, 120, 1500, 1350)
for k in range(150):  # wind-cut shards, all leaning one way
    x = rg.uniform(-40, 40)
    z = rg.uniform(7, 80)
    if (x * x + (z - 6) ** 2) < 30 or abs(x) < 2 + z * 0.02:
        continue
    h = rg.uniform(0.3, 1.0) * (1 + z * 0.05)
    w = h * rg.uniform(0.10, 0.24)
    p = np.array(
        [
            [-w, -0.4, -w * 0.6],
            [w, -0.4, -w * 0.5],
            [w * 0.7, -0.4, w],
            [-w * 0.8, -0.4, w * 0.7],
            [h * 0.55, h, 0],
            [h * 0.60, h * 0.93, 0.05 * h],
        ]
    )
    s.hull(p, "ground", rot("y", rg.uniform(-18, 18)), (x, float(H(x, z)), z))
B = np.array([0.35, 0, 6.0])
B[1] = float(H(B[0], B[2]))
# --- provisional beacon: three splayed legs, segmented mast, offset collars
top = 6.6
for a in (25, 150, 268):
    d = np.array([np.cos(np.radians(a)), 0, np.sin(np.radians(a))])
    f = B + d * 1.55
    f[1] = float(H(f[0], f[2]))
    k = B + d * 0.75 + [0, 1.15, 0]
    s.tube([B + [0, 1.75, 0] + d * 0.12, k, f + [0, 0.05, 0]], [0.055, 0.075, 0.05], "paint", 12)
    s.cyl(k - d * 0.05, k + d * 0.10 + [0, 0.05, 0], 0.10, "dark")
    s.tube([B + [0, 0.75, 0] + d * 0.1, k], 0.028, "metal", 8)
    s.lathe([(0, 0.09), (0.10, 0.09), (0.24, 0.02), (0.24, -0.05), (0, -0.05)], f, "dark", 24)
s.lathe(
    [
        (0, 0.45),
        (0.17, 0.45),
        (0.20, 0.55),
        (0.20, 1.55),
        (0.15, 1.7),
        (0.13, 1.75),
        (0.13, 2.6),
        (0.17, 2.62),
        (0.17, 2.72),
        (0.10, 2.75),
        (0.10, 3.9),
        (0.14, 3.92),
        (0.14, 4.0),
        (0.07, 4.03),
        (0.07, 5.5),
        (0.10, 5.52),
        (0.10, 5.6),
        (0, 5.62),
    ],
    B,
    "paint",
    28,
)
for y, r, h, t in (
    (2.05, 0.46, 0.10, 9),
    (2.42, 0.36, 0.06, -7),
    (3.35, 0.31, 0.07, 12),
    (4.75, 0.22, 0.05, -10),
):
    ax = rot("z", t) @ np.array([0, 1, 0])
    c = B + [0.05, y, 0]
    s.lathe(
        [
            (r, -h),
            (r + 0.05, -h * 0.6),
            (r + 0.05, h * 0.6),
            (r, h),
            (r - 0.05, h * 0.5),
            (r - 0.05, -h * 0.5),
            (r, -h),
        ],
        c,
        "metal",
        44,
        ax,
    )
    for q in range(3):
        an = np.radians(q * 120 + y * 50)
        s.cyl(B + [0, y, 0], c + np.array([np.cos(an) * r, 0, np.sin(an) * r]), 0.014, "dark", 8)
s.lathe([(0.075, 0), (0.095, 0.10), (0.095, 0.42), (0.06, 0.52), (0, 0.54)], B + [0, 5.62, 0], "beac", 24)
for y in (1.98, 2.95):
    (
        s.lathe([(0.205, 0), (0.205, 0.05)], B + [0, y, 0], "hot", 28)
        if y < 2
        else s.lathe([(0.108, 0), (0.108, 0.06)], B + [0, y, 0], "hot", 28)
    )
s.box(B + [-0.05, 1.05, -0.22], (0.13, 0.20, 0.05), "dark", bev=0.02)


def lampat(p, m="hl", r=0.022):
    s.lathe([(0, -r), (r * 0.8, -r * 0.5), (r, 0), (r * 0.8, r * 0.5), (0, r)], p, m, 12)


def person(x, z, yaw, lamp=True, hd=None, **k):
    y = float(H(x, z))
    human(s, "suit", (x, y, z), yaw, suit=True, pack=True, res=0.011, **k)
    if lamp and hd is not None:
        lampat(np.array([x, y, z]) + rot("y", yaw) @ np.array(hd))


# kneeling, fixing a foot plate
a = np.radians(150)
fx, fz = B[0] + 1.55 * np.cos(a), B[2] + 1.55 * np.sin(a)
person(
    fx - 0.72,
    fz - 0.38,
    58,
    pelvis=(0, 0.44, -0.10),
    chest=(0, 0.80, 0.12),
    head=(0, 1.04, 0.28),
    look=(0, -0.5, 1),
    lf=(0.14, 0, 0.28),
    rf=(-0.13, 0, -0.40),
    rkp=(0, -1, 0.7),
    lh=(0.08, 0.42, 0.66),
    rh=(-0.08, 0.38, 0.68),
    hd=(0.12, 1.12, 0.40),
)
lampat((fx - 0.08, float(H(fx, fz)) + 0.16, fz - 0.14), "weld", 0.016)
# braced against the wind on a guy line
gx, gz = B[0] + 3.15, B[2] - 0.55
gy = float(H(gx, gz))
hand = np.array([gx, gy, gz]) + rot("y", -82) @ np.array([0, 1.17, 0.07])
person(
    gx,
    gz,
    -82,
    pelvis=(0, 0.86, -0.30),
    chest=(0, 1.22, -0.44),
    head=(0, 1.50, -0.42),
    look=(0, 0.45, 1),
    lf=(0.14, 0, 0.34),
    rf=(-0.13, 0, -0.06),
    lh=(0.05, 1.17, 0.07),
    rh=(-0.05, 1.10, -0.05),
    hd=(0.12, 1.60, -0.29),
)
s.tube(
    [
        B + [0.1, 3.92, 0],
        hand,
        hand + [0.35, -0.45, -0.05],
        [gx + 0.55, gy + 0.03, gz - 0.1],
        [gx + 1.1, float(H(gx + 1.1, gz - 0.4)) + 0.03, gz - 0.4],
    ],
    0.013,
    "cable",
    8,
)
s.tube(
    [B + [-0.1, 3.92, 0.1]]
    + [
        B + [-0.1 - 3.4 * t, 3.92 * (1 - t) - 0.12 * np.sin(np.pi * t), 0.1 + 3.6 * t]
        for t in np.linspace(0.1, 1, 10)
    ],
    0.012,
    "cable",
    8,
)
# third carrying a case, coming up from behind
person(
    -3.9,
    11.2,
    150,
    pelvis=(0, 0.90, 0),
    chest=(0, 1.29, 0.13),
    lf=(0.12, 0, 0.34),
    rf=(-0.12, 0.02, -0.30),
    lh=(0.27, 0.80, 0.05),
    rh=(-0.29, 0.72, 0.02),
    look=(0, -0.1, 1),
    hd=(0.12, 1.62, 0.22),
)
c = np.array([-3.9, float(H(-3.9, 11.2)), 11.2]) + rot("y", 150) @ np.array([-0.36, 0.45, 0.02])
s.box(c, (0.10, 0.17, 0.27), "paint", R=rot("y", 150), bev=0.03)
s.box((2.05, float(H(2.05, 4.9)) + 0.17, 4.9), (0.33, 0.18, 0.22), "paint", R=rot("y", 24), bev=0.04)
s.box((2.05, float(H(2.05, 4.9)) + 0.37, 4.9), (0.30, 0.02, 0.19), "dark", R=rot("y", 24))
# --- storm sky
h = 1024
V, U = np.mgrid[0:h, 0 : 2 * h].astype(np.float32)
th = (V + 0.5) / h * np.pi
ph = ((U + 0.5) / (2 * h) - 0.5) * 2 * np.pi
D = np.stack([np.sin(th) * np.sin(ph), np.cos(th), np.sin(th) * np.cos(ph)], -1)
el = np.clip(D[..., 1], 0, 1)
c0 = nz((0.42, 0.50, 1)).astype(np.float32)
u = nz(np.cross([0, 1, 0], c0)).astype(np.float32)
v = np.cross(c0, u).astype(np.float32)
den = np.maximum(0.15, D @ c0)
x = D @ u / den
y = D @ v / den * 1.7
r = np.sqrt(x * x + y * y)
an = np.arctan2(y, x) + 2.3 * np.log(r + 0.10)
q = fbA(np.cos(an) * 1.6 + 4, np.sin(an) * 1.6, r * 3.4, 6)
q2 = fbA(np.cos(an) * 3.6 + 9, np.sin(an) * 3.6, r * 8, 5)
q = q * 0.65 + q2 * 0.35
b = np.clip((q - 0.36) * 2.7, 0, 1)
E = (
    np.array([0.035, 0.055, 0.085])
    + np.array([0.24, 0.37, 0.46]) * (b**1.5)[..., None] * (0.35 + 0.9 * np.exp(-r * 1.0))[..., None]
    + np.array([0.75, 0.95, 1.0]) * (np.exp(-((r / 0.17) ** 2)) * 0.85)[..., None]
)
E = E * (1 - 0.5 * np.exp(-el * 9))[..., None] + np.array([0.17, 0.23, 0.27]) * np.exp(-el * 8)[..., None]
s.write(
    work("05_navigation_beacon.scn"),
    2560,
    1440,
    spp,
    5,
    cam=(-0.55, float(H(-0.55, -2.2)) + 1.02, -2.2),
    tgt=(0.15, 2.95, 6),
    up=(0.045, 1, 0),
    fov=49,
    env=E.astype(np.float32),
    sun=nz((0.42, 0.50, 1)),
    sunc=(0.62, 0.80, 0.90),
    sunr=0.05,
    fog=0.026,
    fogh=9,
    fogy=0,
    fogbox=[-90, -3, -8, 90, 60, 130],
    fogc=(0.95, 0.96, 0.97),
    fogg=0.42,
    clamp=4,
)
render(work("05_navigation_beacon.scn"), work("05_navigation_beacon.raw"), sc)
# --- grade
c, d, n = load(work("05_navigation_beacon.raw"))
k = c.shape[1] / 2560
# wind-driven dust streaks (2D, screen-space)
rg = np.random.default_rng(3)
h, w = c.shape[:2]
st = np.zeros((h, w), np.float32)
for i in range(420):
    x, y = rg.uniform(-0.1, 1.1) * w, rg.beta(2.6, 1.5) * h
    L = rg.uniform(0.01, 0.07) * w
    a = np.radians(-9 + rg.normal(0, 3))
    q = np.zeros_like(st) if 0 else st
    cv2.line(
        q,
        (int(x), int(y)),
        (int(x + L * np.cos(a)), int(y + L * np.sin(a))),
        float(rg.uniform(0.01, 0.05)),
        max(1, int(rg.uniform(1, 2.6) * k)),
        cv2.LINE_AA,
    )
st = cv2.GaussianBlur(st, (0, 0), 1.6 * k + 0.3)
gl = cv2.GaussianBlur(c, (0, 0), 60 * k)
c = c + st[..., None] * (gl * 1.6 + 0.10)
im = film(bloom(c, 0.17, k), 1.2)
im = paint(im, max(2, 5 * k), 0.55)
finish(usm(im, 1.3, 0.4), opt.out, vig=0.3, con=1.12, sat=1.15)

print("wrote", opt.out)
