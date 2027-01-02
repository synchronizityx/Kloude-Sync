"""Menu parts and a letter set, sculpted like everything else. Sizes here are in metres at 128 pixels per metre."""

import numpy as np
from ..kit.scene import rot
from .shapes import A, ball, limb, block
from .things import heart, star, coin, spin_ring


def slab(o, w, h, face, rim, deep=0.05, lip=0.055, soft=0.16):
    """A rounded tile with a raised rim. The middle stays plain, so it can be stretched as a nine-patch."""
    x, y = w / 2 - lip, h / 2 - lip
    r = min(0.16, x * 0.8, y * 0.8)
    path = []
    for cx, cy, a0 in ((x - r, y - r, 0), (-x + r, y - r, 90), (-x + r, -y + r, 180), (x - r, -y + r, 270)):
        path += [A(cx + r * np.cos(a), cy + r * np.sin(a), 0) for a in np.radians(np.linspace(a0, a0 + 90, 9))]
    path.append(path[0])
    from .shapes import skin

    p = np.array(path[:-1])
    skin(o, [p * A(0.97, 0.97, 0) + A(0, 0, -deep), p + A(0, 0, -deep * 0.4), p + A(0, 0, 0.0)], face)
    limb(o, np.array(path), lip * 0.72, rim, n=len(path), seg=12)


def panel(o, t, q):
    slab(o, 2.9, 1.9, "paper", "wood"), [ball(o, (x * 1.33, y * 0.83, 0.045), 0.040, "metal", None, 12) for x in (-1, 1) for y in (-1, 1)]


def dialog(o, t, q):
    slab(o, 4.4, 1.2, "paper", "accent2"), limb(o, [(-1.55, -0.50, 0), (-1.72, -0.66, 0), (-1.92, -0.74, 0)], [0.10, 0.06, 0.008], "accent2", n=9)


def button(o, t, q):  # normal, hover, pressed
    k = int(round(t * 2))
    slab(o, 1.72 - 0.05 * (k == 2), 0.56 - 0.05 * (k == 2), ("accent", "gold", "gold2")[k], ("wood2", "wood", "wood2")[k], lip=0.05)
    k < 2 and ball(o, (-0.52, 0.125, 0.02), (0.20, 0.016, 0.01), "paper", None, 10)


def slot(o, t, q):  # empty, selected
    slab(o, 0.74, 0.74, "stone2", "gold" if t > 0.5 else "wood2", lip=0.065 if t > 0.5 else 0.05)


def bar_frame(o, t, q):
    limb(o, [(-0.98, 0, -0.08), (0.98, 0, -0.08)], 0.115, "ink", n=12), limb(o, [A(x, y, 0) for x, y in [(1.0, 0.12), (-1.0, 0.12)] + [(-1.0 + 0.12 * np.cos(a), 0.12 * np.sin(a)) for a in np.linspace(np.pi / 2, 1.5 * np.pi, 13)] + [(-1.0, -0.12), (1.0, -0.12)] + [(1.0 + 0.12 * np.cos(a), 0.12 * np.sin(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, 13)]], 0.034, "metal", n=80, seg=10)


def bar_fill(o, t, q, m="red"):
    limb(o, [(-0.98, 0, 0), (0.98, 0, 0)], 0.082, m, n=12), limb(o, [(-0.94, 0.040, 0.066), (0.94, 0.040, 0.066)], 0.012, "paper", n=12)


def cursor(o, t, q):
    d = 0.03 * np.sin(2 * np.pi * t)
    limb(o, [(-0.20 + d, 0, 0), (0.02 + d, 0, 0)], 0.055, "gold"), o.hull(np.array([(0.0 + d, 0.15, 0), (0.0 + d, -0.15, 0), (0.20 + d, 0, 0), (0.05 + d, 0, 0.07), (0.05 + d, 0, -0.07)]), "gold")


def icon(name):
    def make(o, t, q):
        ball(o, (0, 0, -0.08), (0.26, 0.26, 0.05), "accent2", None, 20), limb(o, spin_ring((0, 0, -0.05), 0.255), 0.026, "metal", n=33, seg=9)
        L = lambda *p, r=0.034: limb(o, [A(x, y, 0.02) for x, y in p], r, "paper", n=14, soft=0)
        if name == "play":
            o.hull(np.array([(-0.08, 0.13, 0), (-0.08, -0.13, 0), (0.15, 0, 0), (-0.02, 0, 0.05)]), "paper")
        if name == "pause":
            L((-0.065, 0.10), (-0.065, -0.10)), L((0.065, 0.10), (0.065, -0.10))
        if name == "close":
            L((-0.09, 0.09), (0.09, -0.09)), L((-0.09, -0.09), (0.09, 0.09))
        if name == "check":
            L((-0.11, 0.0), (-0.03, -0.09), (0.12, 0.10))
        if name == "gear":
            limb(o, spin_ring((0, 0, 0.02), 0.085), 0.034, "paper", n=33, seg=9), [L((0.11 * np.cos(a), 0.11 * np.sin(a)), (0.145 * np.cos(a), 0.145 * np.sin(a)), r=0.024) for a in np.arange(8) * np.pi / 4]
        if name == "sound":
            o.hull(np.array([(-0.13, 0.04, 0), (-0.13, -0.04, 0), (-0.02, 0.12, 0), (-0.02, -0.12, 0), (-0.06, 0, 0.05)]), "paper"), [limb(o, [A(0.0 + r * np.cos(a), r * np.sin(a), 0.02) for a in np.linspace(-0.8, 0.8, 9)], 0.020, "paper", n=9, soft=0) for r in (0.07, 0.13)]
        if name == "home":
            L((-0.13, 0.0), (0, 0.12), (0.13, 0.0)), block(o, (0, -0.055, 0.02), (0.085, 0.065, 0.03), "paper", None, 0.3)

    return make


MENUS = dict(panel=(panel, 3.1, 2.1, 1, 40), dialog=(dialog, 4.6, 1.7, 1, 40), button=(button, 1.9, 0.75, 3, 30), slot=(slot, 0.9, 0.9, 2, 0), bar_frame=(bar_frame, 2.4, 0.45, 1, 0), bar_health=(bar_fill, 2.4, 0.45, 1, 0), bar_progress=(lambda o, t, q: bar_fill(o, t, q, "gem"), 2.4, 0.45, 1, 0), cursor=(cursor, 0.65, 0.5, 6, 0))
MENUS.update({"icon_" + n: (icon(n), 0.7, 0.7, 1, 0) for n in ("play", "pause", "close", "check", "gear", "sound", "home")})

# ---- letters: strokes on a grid 1 high. "~" in front = a smooth curve. Lower case is drawn as small capitals.
GLYPHS = """A 0,0 .32,1 .64,0 ; .12,.34 .52,.34
B 0,0 0,1 ; ~0,1 .42,1 .50,.76 .40,.54 0,.53 ; ~0,.53 .48,.53 .60,.27 .48,0 0,0
C ~.58,.84 .40,1 .16,.96 0,.68 0,.32 .16,.04 .40,0 .58,.16
D 0,0 0,1 ; ~0,1 .34,1 .60,.78 .60,.22 .34,0 0,0
E .54,1 0,1 0,0 .54,0 ; 0,.52 .44,.52
F .54,1 0,1 0,0 ; 0,.52 .42,.52
G ~.58,.84 .40,1 .16,.96 0,.68 0,.32 .16,.04 .42,0 .60,.16 .60,.42 ; .36,.44 .60,.44
H 0,0 0,1 ; .58,0 .58,1 ; 0,.5 .58,.5
I 0,0 0,1
J ~.42,1 .42,.26 .34,.03 .12,.0 0,.20
K 0,0 0,1 ; .54,1 .02,.46 ; .18,.60 .58,0
L 0,1 0,0 .50,0
M 0,0 .06,1 .38,.34 .70,1 .76,0
N 0,0 0,1 .58,0 .58,1
O ~.32,1 .10,.92 0,.5 .10,.08 .32,0 .54,.08 .64,.5 .54,.92 .32,1
P 0,0 0,1 ; ~0,1 .46,1 .58,.74 .46,.46 0,.46
Q ~.32,1 .10,.92 0,.5 .10,.08 .32,0 .54,.08 .64,.5 .54,.92 .32,1 ; .40,.24 .66,-.06
R 0,0 0,1 ; ~0,1 .46,1 .58,.74 .46,.48 0,.48 ; .26,.48 .60,0
S ~.52,.86 .36,1 .12,.98 .02,.76 .16,.56 .42,.46 .54,.24 .42,.02 .16,0 0,.15
T 0,1 .62,1 ; .31,1 .31,0
U ~0,1 0,.30 .10,.04 .30,0 .50,.04 .60,.30 .60,1
V 0,1 .31,0 .62,1
W 0,1 .18,0 .40,.66 .62,0 .80,1
X 0,1 .58,0 ; .58,1 0,0
Y 0,1 .30,.48 .60,1 ; .30,.48 .30,0
Z 0,1 .56,1 0,0 .58,0
0 ~.28,1 .08,.90 0,.5 .08,.10 .28,0 .48,.10 .56,.5 .48,.90 .28,1
1 0,.78 .22,1 .22,0
2 ~0,.80 .12,.98 .36,1 .50,.80 .42,.55 .02,.02 ; 0,0 .54,0
3 ~0,.86 .16,1 .40,.98 .48,.76 .36,.56 .18,.54 ; ~.18,.54 .44,.52 .54,.27 .42,.03 .16,0 0,.14
4 .42,0 .42,1 0,.30 .58,.30
5 .48,1 .06,1 .03,.58 ; ~.03,.58 .30,.66 .52,.52 .52,.16 .30,0 0,.12
6 ~.46,.92 .26,1 .06,.74 0,.30 .12,.03 .34,0 .52,.16 .50,.44 .30,.58 .04,.42
7 0,1 .54,1 .18,0
8 ~.28,.54 .06,.66 .06,.90 .28,1 .50,.90 .50,.66 .28,.54 .02,.38 .02,.10 .28,0 .54,.10 .54,.38 .28,.54
9 ~.50,.60 .28,.42 .04,.54 .02,.84 .20,1 .42,.98 .54,.70 .48,.26 .28,0 .08,.08
. 0,.02 .01,.02
, .05,.04 0,-.16
! 0,1 0,.34 ; 0,.02 .01,.02
? ~0,.80 .12,.99 .36,.98 .46,.76 .24,.52 .22,.34 ; .22,.02 .23,.02
: 0,.60 .01,.60 ; 0,.12 .01,.12
' 0,1 0,.76
" 0,1 0,.76 ; .20,1 .20,.76
- 0,.44 .34,.44
+ 0,.46 .44,.46 ; .22,.68 .22,.24
/ 0,-.05 .40,1.05
( ~.20,1.08 .02,.76 .02,.24 .20,-.08
) ~0,1.08 .18,.76 .18,.24 0,-.08
% .02,0 .58,1 ; ~.14,.98 .02,.84 .14,.70 .26,.84 .14,.98 ; ~.46,.30 .34,.16 .46,.02 .58,.16 .46,.30
& ~.60,.0 .14,.66 .16,.94 .34,.99 .42,.80 .06,.42 .02,.16 .18,0 .42,.06 .58,.36
* .20,.92 .20,.48 ; .01,.81 .39,.59 ; .01,.59 .39,.81
= 0,.58 .40,.58 ; 0,.32 .40,.32
# .16,.96 .08,.04 ; .44,.96 .36,.04 ; 0,.66 .56,.66 ; -.04,.34 .52,.34"""


def glyph(o, strokes, size, r, mat="paper"):
    for st in strokes.split(";"):
        st = st.strip()
        soft = st.startswith("~")
        p = [A(*map(float, c.split(",")), 0) * size for c in st.lstrip("~").split()]
        if soft:
            from scipy.interpolate import splprep, splev

            u = splprep(np.array(p).T[:2], s=0, k=3)[0]
            p = np.stack([*splev(np.linspace(0, 1, 26), u), np.zeros(26)], 1)
            limb(o, p, r, mat, n=26, soft=0, seg=12)
        else:
            for a, b in zip(p[:-1], p[1:]):
                limb(o, [a, b], r, mat, n=4, seg=12)
