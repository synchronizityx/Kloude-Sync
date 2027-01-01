"""Characters as puppets. Everything that makes somebody who they are is in one dictionary of numbers and colours (the
"design"), so the same design always builds the same person. Poses only ever change joint angles, never the design."""

import hashlib
import numpy as np
from ..kit.scene import Scene, rot
from .shapes import A, ball, limb, loft, block, unit, bend

RIG = 1  # raise this only if old characters would come out looking different

COLORS = dict(
    red="#c23a30", crimson="#9e1f34", orange="#e27a2c", yellow="#eebb3a", mustard="#d39b2a", gold="#e0a93a", green="#4b9a4e", lime="#8cc63f", olive="#7b8043", teal="#2a938f", cyan="#4fc0d0",
    blue="#2f63b5", navy="#27406f", sky="#73b4e6", purple="#7a4bb0", violet="#8a5cc9", pink="#e88aa8", magenta="#c43f86", brown="#7a4a2c", chestnut="#6e3a22", tan="#c79a68", cream="#f1e2c0",
    white="#f2efe8", grey="#8c9097", gray="#8c9097", black="#2b2a33", silver="#b9c0c8", brass="#c9963f", bronze="#a8703a", copper="#bf6b3f", blonde="#e6bf62", ginger="#cf6a2b", auburn="#8c3b22", mint="#9fdcc0", lavender="#b9a3e0", coral="#ee7b66",
)
SKINS = ["#f3c7a4", "#e5ad85", "#c98a5f", "#a3683f", "#7a4a2e", "#56331f"]


def rgb(h):
    """Hex or colour name to linear light."""
    h = COLORS.get(h, h).lstrip("#")
    c = np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)]) / 255
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4))


def design(name, **asked):
    """A complete design. Anything not asked for is picked once from the name, then written down and never picked again."""
    q = np.random.default_rng(int(hashlib.sha256(name.lower().encode()).hexdigest()[:12], 16))
    pick = lambda *o: o[q.integers(len(o))]
    d = dict(
        rig=RIG, kind="human", height=1.14, head=1.0, width=1.0, legs=1.0, arms=1.0, boots=1.0, skin=pick(*SKINS), hair=pick("curly", "tufts", "bob", "ponytail", "short"), hair_color=pick("chestnut", "black", "blonde", "ginger", "auburn"),
        eyes=pick("#5a3a1e", "#2f6b52", "#2c5b8a"), freckles=bool(q.integers(2)), ears="none", tail="none", top="jacket", top_color=pick("teal", "mustard", "blue", "green", "coral"), shirt_color="cream",
        legs_color=pick("navy", "brown", "olive", "grey"), boots_color=pick("brown", "chestnut", "black"), sole_color="cream", gloves="none", belt="brown", hat="none", hat_color=pick("mustard", "teal", "brown"),
        scarf="none", bag="none", goggles="none", cape="none", badge=pick("star", "leaf", "sun", "drop"), badge_color="gold", seed=int(q.integers(1, 99999)),
    )
    for k, v in asked.items():
        if k not in d:
            raise SystemExit(f"A character design has no '{k}'. It has: {', '.join(d)}")
        d[k] = v
    return d


# ---------------------------------------------------------------- moves
# Angles in degrees. Forward is where the character faces. s: shoulder swing, o: arm out to the side, e: elbow bend,
# h: hip swing, k: knee bend, f: foot pitch (toe up is positive). lift: metres off the ground. spin: whole-body turn.
REST = dict(lift=0, spin=0, lean=3, twist=0, sway=0, head=0, look=0, sL=-4, sR=6, oL=12, oR=12, eL=18, eR=22, hL=4, hR=-3, kL=4, kR=6, fL=0, fR=0, squash=1, blink=0, mouth=0.2, lock=1, wind=0.25)


def swing(t, a, b, phase=0.0):
    return a + b * np.sin(2 * np.pi * (t + phase))


def walk(t, hip=27, knee=42, arm=26, lean=5, bounce=0.012, wind=0.45):
    p = dict(REST, lean=lean, twist=swing(t, 0, 9), wind=wind, lift=bounce * abs(np.sin(2 * np.pi * t)))
    for s, ph in (("L", 0.0), ("R", 0.5)):
        u = (t + ph) % 1
        p["h" + s] = hip * np.cos(2 * np.pi * u) + 3
        p["k" + s] = 7 + knee * np.exp(-(((u - 0.72 + 0.5) % 1 - 0.5) / 0.14) ** 2)
        p["f" + s] = 16 * np.exp(-(((u - 0.97 + 0.5) % 1 - 0.5) / 0.07) ** 2) - 30 * np.exp(-(((u - 0.56 + 0.5) % 1 - 0.5) / 0.09) ** 2)
        o = "R" if s == "L" else "L"
        p["s" + o], p["e" + o], p["o" + o] = arm * np.cos(2 * np.pi * u), 26 + 10 * np.cos(2 * np.pi * u), 9
    return p


def run(t):
    p = walk(t, 46, 78, 52, 15, 0.0, 1.0)
    p["lift"] = 0.055 * max(0, np.sin(4 * np.pi * t - 0.5))
    p.update(eL=p["eL"] + 52, eR=p["eR"] + 52, head=-7, mouth=0.5, oL=14, oR=14)
    return p


def keys(*frames):
    """Exact poses, one per frame. Each only lists what differs from standing."""
    return [dict(REST, **f) for f in frames]


CROUCH = dict(lean=26, hL=62, hR=50, kL=100, kR=96, sL=-38, sR=-30, eL=26, eR=30, head=-12, squash=0.97)
TUCK = dict(hL=112, hR=104, kL=128, kR=122, sL=58, sR=52, eL=66, eR=62, lean=34, head=16, lock=0, wind=1.0, fL=-20, fR=-20, mouth=0.5)
MOVES = {
    # name: (frames, frames per second, loops, what the game should know)
    "idle": (lambda: [dict(REST, squash=1 + 0.014 * np.sin(2 * np.pi * i / 8), sL=-4 + 2 * np.sin(2 * np.pi * i / 8), sR=6 - 2 * np.sin(2 * np.pi * i / 8), oL=12 + 2 * np.cos(2 * np.pi * i / 8), head=1.5 * np.sin(2 * np.pi * (i / 8 - 0.15)), blink=float(i == 5), wind=0.25 + 0.08 * np.sin(2 * np.pi * i / 8)) for i in range(8)], 8, True, ""),
    "walk": (lambda: [walk(i / 8) for i in range(8)], 10, True, "Move about 0.11 m per frame."),
    "run": (lambda: [run(i / 8) for i in range(8)], 14, True, "Move about 0.20 m per frame."),
    "jump": (lambda: keys(CROUCH, dict(lean=6, hL=-12, hR=-18, kL=4, kR=6, sL=150, sR=140, oL=16, oR=16, fL=-48, fR=-48, lift=0.01, squash=1.05, mouth=0.6), dict(lean=8, hL=58, hR=-14, kL=76, kR=22, sL=126, sR=40, oL=24, oR=30, fL=-26, fR=-40, lift=0.10, lock=1, wind=0.9, squash=1.03, mouth=0.7), dict(lean=12, hL=72, hR=24, kL=92, kR=58, sL=96, sR=58, oL=34, oR=38, fL=-20, fR=-28, lift=0.12, wind=0.4, mouth=0.7)), 12, False, "Drawn in place. The game moves the character up. Hold the last frame until it falls."),
    "fall": (lambda: [dict(REST, lean=4, hL=30 + 5 * q, hR=6 - 5 * q, kL=44, kR=34, sL=112 + 9 * q, sR=104 - 9 * q, oL=46, oR=48, eL=24, eR=24, fL=-22, fR=-26, lift=0.10, wind=-0.9 - 0.1 * q, head=-8, mouth=0.6) for q in (-1, 0, 1, 0)], 10, True, "Drawn in place."),
    "land": (lambda: keys(dict(lean=14, hL=40, hR=26, kL=58, kR=50, sL=70, sR=60, oL=40, oR=40, squash=0.99), dict(CROUCH, sL=24, sR=14, oL=40, oR=42, lean=34, squash=0.94), dict(lean=16, hL=34, hR=26, kL=54, kR=48, sL=4, sR=0, oL=24, oR=24, squash=0.98), {}), 14, False, ""),
    "backflip": (lambda: keys(CROUCH, dict(lean=-6, hL=-8, hR=-12, kL=6, kR=8, sL=162, sR=156, fL=-46, fR=-46, lift=0.03, squash=1.05, mouth=0.6), dict(TUCK, lean=4, hL=52, hR=44, kL=66, kR=60, sL=128, sR=122, eL=24, eR=24, spin=-48, lift=0.26), dict(TUCK, spin=-112, lift=0.40), dict(TUCK, spin=-170, lift=0.46), dict(TUCK, spin=-228, lift=0.44), dict(TUCK, spin=-286, lift=0.34, hL=84, hR=76, kL=92, kR=86), dict(lean=10, spin=-338, hL=44, hR=34, kL=44, kR=38, sL=86, sR=80, oL=34, oR=34, lock=0, lift=0.14, fL=10, fR=10, wind=-0.6), dict(CROUCH, sL=40, sR=30, oL=36, oR=36, squash=0.95), dict(lean=8, hL=16, hR=10, kL=22, kR=22, sL=8, sR=12, mouth=0.8)), 15, False, "The hop is drawn in, so the character lands where it started."),
    "climb": (lambda: [dict(REST, lean=4, look=180, sL=142 + 34 * q, sR=142 - 34 * q, oL=38 - 8 * q, oR=38 + 8 * q, eL=30 - 24 * q, eR=30 + 24 * q, hL=44 - 40 * q, hR=44 + 40 * q, kL=70 - 58 * q, kR=70 + 58 * q, fL=-14, fR=-14, sway=3 * q, lock=0, lift=0.05, wind=0.1) for q in np.sin(2 * np.pi * (np.arange(8) + 0.5) / 8)], 10, True, "Seen from behind, for ladders. The game moves the character up."),
    "crouch": (lambda: keys(dict(lean=14, hL=34, hR=26, kL=54, kR=48, squash=0.99), dict(CROUCH, sL=10, sR=16, eL=70, eR=66, head=-14), dict(CROUCH, sL=12, sR=18, eL=70, eR=66, head=-12, squash=0.96)), 12, False, "Hold the last frame."),
    "attack": (lambda: keys(dict(lean=-4, twist=-26, sR=-60, eR=96, sL=40, eL=60, hL=18, hR=-16, kR=18, oR=30), dict(lean=-8, twist=-38, sR=-86, eR=104, oR=36, sL=52, eL=58, hL=26, hR=-20, kL=22, kR=20), dict(lean=18, twist=34, sR=84, eR=6, oR=6, sL=-34, eL=50, hL=40, hR=-30, kL=36, kR=10, fR=-22, mouth=0.9, wind=1.0), dict(lean=20, twist=40, sR=72, eR=4, oR=2, sL=-42, eL=54, hL=42, hR=-32, kL=40, kR=10, fR=-24, mouth=0.9, wind=0.6), dict(lean=10, twist=14, sR=40, eR=40, sL=-16, eL=40, hL=24, hR=-16, kL=22, kR=12)), 14, False, "The hit lands on frame 3."),
    "hurt": (lambda: keys(dict(lean=-20, head=-20, sL=54, sR=46, oL=54, oR=56, eL=30, eR=34, hL=22, hR=-8, kL=14, kR=26, blink=1, mouth=1.0, wind=-1.0), dict(lean=-26, head=-16, sL=70, sR=60, oL=60, oR=62, hL=32, hR=-4, kL=20, kR=34, blink=1, mouth=1.0, wind=-0.7), dict(lean=-8, head=4, sL=24, sR=20, oL=30, oR=32, hL=14, hR=-6, kL=16, kR=22, blink=1, mouth=0.4)), 12, False, ""),
    "skate": (lambda: [dict(REST, lean=20 + 2 * q, hL=46, hR=-4, kL=44, kR=42, fL=0, fR=0, sL=52 + 6 * q, sR=-46 - 6 * q, oL=42, oR=44, eL=18, eR=22, head=-8, mouth=0.7, wind=0.95 + 0.05 * q, squash=1 - 0.012 * q) for q in np.sin(2 * np.pi * np.arange(6) / 6)], 10, True, "Needs a skateboard. The game moves the character."),
    "celebrate": (lambda: [dict(REST, lean=-3, sL=158 + 10 * q, sR=158 - 10 * q, oL=26 + 6 * q, oR=26 - 6 * q, eL=18, eR=18, hL=10 + 14 * j, hR=-8 + 14 * j, kL=16 + 44 * j, kR=18 + 44 * j, fL=-26 * j, fR=-26 * j, lift=0.15 * j, head=-10, mouth=1.0, blink=0.0, wind=0.4 - 0.8 * j) for i in range(8) for q in [np.sin(2 * np.pi * i / 8)] for j in [max(0.0, np.sin(2 * np.pi * i / 8))]], 12, True, ""),
}


def skeleton(d, p):
    """Joint positions in metres, feet on y = 0. Bone lengths come only from the design."""
    H = d["height"]
    u = H / 1.14
    R = 0.205 * u * d["head"]
    leg, torso, arm = 0.315 * u * d["legs"], 0.285 * u, 0.30 * u * d["arms"]
    ankle = 0.072 * u * d["boots"]
    fwd = lambda a, o=0.0, side=1: A(side * np.sin(np.radians(o)), -np.cos(np.radians(o)) * np.cos(np.radians(a)), np.cos(np.radians(o)) * np.sin(np.radians(a)))
    hip = A(0, 0, 0)
    up = A(np.sin(np.radians(p["sway"])), np.cos(np.radians(p["lean"])), np.sin(np.radians(p["lean"])))
    neck = hip + up * torso * p["squash"]
    tw = rot("y", -p["twist"])
    out = 2 + 16 * max(0, d["boots"] - 1)  # big boots need room between the feet
    J = dict(hip=hip, neck=neck, up=up, u=u, R=R, ankle=ankle, leg=leg, arm=arm, twist=tw)
    for s, e in (("L", 1), ("R", -1)):
        sh = neck - up * 0.055 * u + tw @ A(e * 0.118 * u * d["width"], 0, 0)
        el = sh + tw @ fwd(p["s" + s], p["o" + s], e) * arm * 0.5
        wr = el + tw @ fwd(p["s" + s] + p["e" + s], p["o" + s] * 0.6, e) * arm * 0.5
        hp = hip + tw.T @ A(e * 0.066 * u * d["width"], -0.01 * u, 0) * 0.999
        kn = hp + fwd(p["h" + s], out, e) * leg * 0.5
        an = kn + fwd(p["h" + s] - p["k" + s], out, e) * leg * 0.5
        toe = unit(A(0, np.sin(np.radians(p["f" + s])), np.cos(np.radians(p["f" + s]))))
        J.update({"sh" + s: sh, "el" + s: el, "wr" + s: wr, "hp" + s: hp, "kn" + s: kn, "an" + s: an, "toe" + s: toe})
    head = neck + unit(up + A(0, 0.9, 0)) * (R * 0.93 + 0.012 * u)
    J["head"] = head
    J["headR"] = rot("y", 0.5 * -p["twist"]) @ rot("x", p["head"] + 0.25 * p["lean"])
    # stand on the ground: the lowest foot touches it, or a fixed hip height while spinning
    low = min((J["an" + s] + A(0, -ankle * np.cos(np.radians(p["f" + s])), 0) + min(0, J["toe" + s][1]) * A(0, 0.15 * u * d["boots"], 0))[1] for s in "LR")
    stand = leg + ankle
    J["rise"] = p["lift"] + (-low if p["lock"] else stand)
    if p["lock"] == 0 and p["look"] == 180:
        J["rise"] = p["lift"] + stand * 0.97
    J["center"] = neck * 0.35  # what a flip turns around
    return J


def clay(c):
    """The second, slightly deeper shade that makes a surface look kneaded by hand."""
    return tuple(np.array(rgb(c) if isinstance(c, str) else c) * A(0.80, 0.78, 0.80))


def mats(s, d):
    M = lambda n, c, **k: s.mat(n, rgb(c) if isinstance(c, str) else c, **{"rough": 0.72, "scale": 9, "bump": 0.045, "contrast": 1.6, **k}, b=clay(c))
    M("skin", d["skin"], rough=0.6), M("hair", d["hair_color"], rough=0.5), M("top", d["top_color"]), M("shirt", d["shirt_color"]), M("legs", d["legs_color"]), M("boot", d["boots_color"], rough=0.38), M("sole", d["sole_color"])
    M("glove", d["gloves"] if d["gloves"] != "none" else d["skin"], rough=0.6), M("belt", d["belt"] if d["belt"] != "none" else "brown", rough=0.5), M("hat", d["hat_color"]), M("scarf", d["scarf"] if d["scarf"] != "none" else "red"), M("bag", d["bag"] if d["bag"] != "none" else "brown"), M("cape", d["cape"] if d["cape"] != "none" else "red")
    M("badge", d["badge_color"], rough=0.3), M("metal", "brass", rough=0.25, bump=0), M("glass", "#8fd3e0", rough=0.1), M("white", "#fbfaf5", rough=0.35, scale=0), M("iris", d["eyes"], rough=0.25, scale=0), M("dark", "#251a24", rough=0.25, scale=0), M("mouth", "#8a2f35"), M("blush", "#f0876f"), M("freckle", "#b06a45"), M("glint", (1, 1, 1), scale=0, e=(1.6, 1.6, 1.6))
    sk = np.array(rgb(d["skin"]))
    M("blush", tuple(sk * A(1.0, 0.62, 0.60))), M("freckle", tuple(sk * A(0.62, 0.45, 0.38))), M("lid", tuple(sk * A(0.86, 0.74, 0.70)))
    M("top2", tuple(np.array(rgb(d["top_color"])) * 0.55)), M("bag2", tuple(np.array(rgb(d["bag"] if d["bag"] != "none" else "brown")) * 0.55)), M("hair2", tuple(np.minimum(1, np.array(rgb(d["hair_color"])) * 1.5 + 0.01)))


LOOKS = {  # words people use for a move, and the move
    "idle": "idle stand standing breathe", "walk": "walk walking walks stroll", "run": "run running runs sprint sprinting", "jump": "jump jumping jumps leap hop", "fall": "fall falling falls", "land": "land landing lands",
    "backflip": "backflip backflips flip flips somersault", "climb": "climb climbing climbs", "crouch": "crouch crouching crouches duck sneak", "attack": "attack attacking attacks hit punch swing fight", "hurt": "hurt damage damaged", "skate": "skate skating skates ride riding", "celebrate": "celebrate celebrating celebrates cheer victory win dance",
}


def build_head(s, d, J, p):
    """Head at the origin facing forward, then turned and placed."""
    o = s.sub()
    R = J["R"]
    q = np.random.default_rng(d["seed"])

    def skull(v):
        v = v.copy()
        t = np.clip(-v[..., 1], 0, 1)
        v[..., 0] *= 1 - 0.20 * t**1.7
        v[..., 2] = v[..., 2] * (1 - 0.14 * t**1.5) + 0.05 * t
        return v * A(1.0, 0.95, 0.94)

    on = lambda az, el, k=1.0: skull(A(np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el))[None])[0] * R * k
    out = lambda az, el: rot("y", np.degrees(az)) @ rot("x", -np.degrees(el))
    ball(o, (0, 0, 0), R, "skin", n=26, shape=skull)
    robot, fur = d["kind"] == "robot", d["ears"] != "none"
    for e in (-1, 1):
        az, el = e * 0.40, -0.06
        F = out(az * 0.92, el)
        c = on(az, el, 0.965)
        if p["blink"] > 0.5:
            limb(o, [on(az - 0.15, el - 0.02, 1.01), on(az, el - 0.09, 1.015), on(az + 0.15, el - 0.02, 1.01)], 0.022 * R, "dark", n=9, seg=8)
        else:
            ball(o, c, (0.215 * R, 0.285 * R, 0.085 * R), "white", F, 16)
            a2 = az - e * 0.055 + 0.03
            ball(o, on(a2, el - 0.012, 1.0) , (0.155 * R, 0.215 * R, 0.070 * R), "iris", F, 14)
            ball(o, on(a2, el - 0.005, 1.018), (0.105 * R, 0.150 * R, 0.066 * R), "dark", F, 12)
            ball(o, on(a2 - 0.055, el + 0.085, 1.10), 0.050 * R, "glint", None, 8)
            ball(o, on(a2 + 0.05, el - 0.085, 1.09), 0.028 * R, "glint", None, 6)
            limb(o, [on(az - 0.20, el + 0.15, 1.02), on(az, el + 0.255, 1.045), on(az + 0.20, el + 0.15, 1.02)], 0.026 * R, "dark", n=9, seg=8)
        up = 0.05 * p["mouth"] - (0.07 if p["blink"] > 0.5 else 0)
        limb(o, [on(az - 0.20, el + 0.39 + up + (0.06 if e > 0 else -0.03), 1.02), on(az, el + 0.47 + up, 1.05), on(az + 0.20, el + 0.39 + up + (0.06 if e < 0 else -0.03), 1.02)], [0.026 * R, 0.042 * R, 0.022 * R], "hair", n=9, seg=8)
        ball(o, on(e * 0.66, -0.36, 0.975), (0.135 * R, 0.085 * R, 0.04 * R), "blush", out(e * 0.66, -0.36), 10)
        if d["freckles"]:
            for a, b in ((0.50, -0.27), (0.60, -0.24), (0.55, -0.34)):
                ball(o, on(e * a, b, 1.0), 0.017 * R, "freckle", None, 6)
        if not fur and not robot:
            ball(o, (e * R * 0.985, -0.06 * R, -0.05 * R), (0.10 * R, 0.19 * R, 0.14 * R), "skin", rot("y", e * -18), 12)
        if d["ears"] in ("cat", "fox", "bunny"):
            long = dict(cat=0.62, fox=0.78, bunny=1.35)[d["ears"]]
            base, tip = A(e * 0.56, 0.66, 0) * R, A(e * (0.80 if d["ears"] != "bunny" else 0.62), 0.66 + long, -0.05) * R
            limb(o, [base, (base + tip) / 2 + A(e * 0.04 * R, 0, 0), tip], [0.30 * R, 0.24 * R, 0.05 * R], "hair", n=10, flat=0.45)
            limb(o, [base + A(0, 0.1, 0.09) * R, tip * 0.94 + A(0, -0.02, 0.06) * R], [0.15 * R, 0.02 * R], "blush", n=8, flat=0.4)
    ball(o, on(0, -0.19, 1.02), (0.070 * R, 0.060 * R, 0.085 * R), "dark" if fur else "blush", None, 10)
    m = p["mouth"]
    if m > 0.45:
        ball(o, on(0, -0.47, 0.965), ((0.17 + 0.03 * m) * R, 0.15 * m * R, 0.085 * R), "mouth", out(0, -0.47), 12)
    else:
        limb(o, [on(-0.22, -0.40, 1.01), on(0, -0.54, 1.015), on(0.22, -0.40, 1.01)], 0.020 * R, "mouth", n=9, seg=8)
    h, w = d["hair"], p["wind"]
    hat = d["hat"]
    if h != "none" and not robot:
        cap = lambda v: np.where((v[..., 1:2] < 0.24 + 0.34 * np.clip(v[..., 2:3], 0, 1) - 0.72 * np.clip(-v[..., 2:3], 0, 1)), v * 0.93, v * 1.065) * A(1, 0.97, 0.96)
        ball(o, (0, 0.012 * R, -0.012 * R), R, "hair", n=26, shape=cap)
    if h == "curly" and not robot:
        pts = []
        for _ in range(400):
            v = unit(q.normal(size=3))
            if v[1] > 0.20 + 0.42 * max(0, v[2]) - 0.78 * max(0, -v[2]) and all(np.linalg.norm(v - b) > 0.36 for b in pts):
                pts.append(v)
        for v in pts:
            ball(o, v * R * A(1.0, 0.99, 0.97) * 1.03, R * q.uniform(0.19, 0.27), "hair" if q.random() > 0.22 else "hair2", None, 11)
        for a, b in ((-0.30, 0.66), (0.02, 0.60), (0.33, 0.68)):
            ball(o, on(a, b, 1.08), R * 0.20, "hair", None, 11)
    if h in ("tufts", "short", "ponytail") and not robot:
        for i in range(9 if h != "short" else 5):
            a = (i - (4 if h != "short" else 2)) * (0.26 if h != "short" else 0.34)
            b = on(a, 0.80, 1.0)
            limb(o, [b, on(a + 0.10, 0.52, 1.10), on(a + 0.22, 0.30 if h != "short" else 0.42, 1.07)], [0.17 * R, 0.14 * R, 0.02 * R], "hair" if i % 3 else "hair2", n=10, seg=10)
        for a, l in ((-0.5, 0.34), (0.0, 0.48), (0.5, 0.36)) if h == "tufts" else ():
            b = A(a * 0.5, 0.92, -0.10) * R
            limb(o, [b, b + A(a * 0.3, l * 0.7, -0.06 - 0.1 * w) * R, b + A(a * 0.5 + 0.05, l, -0.20 - 0.2 * w) * R], [0.17 * R, 0.11 * R, 0.02 * R], "hair", n=10, seg=10)
    if h == "bob" and not robot:
        for i in range(13):
            a = np.pi * (0.30 + 1.40 * i / 12)
            b = A(np.sin(a), 0.25, np.cos(a)) * R
            limb(o, [A(np.sin(a) * 0.6, 0.78, np.cos(a) * 0.6) * R, b * A(1.10, 1, 1.10), A(np.sin(a) * 1.06, -0.62, np.cos(a) * 1.02 - 0.06 * w) * R], [0.16 * R, 0.24 * R, 0.10 * R], "hair" if i % 4 else "hair2", n=11, seg=10)
        for i in range(6):
            a = (i - 2.5) * 0.27
            limb(o, [on(a * 0.7, 0.95, 1.02), on(a, 0.55, 1.09), on(a * 1.12, 0.31, 1.06)], [0.15 * R, 0.17 * R, 0.07 * R], "hair", n=10, seg=10)
    if h == "ponytail" and not robot:
        b = A(0, 0.42, -0.98) * R
        ball(o, b, 0.15 * R, "scarf" if d["scarf"] != "none" else "badge", None, 10)
        limb(o, [b, b + A(0, 0.06 - 0.1 * w, -0.50 - 0.1 * abs(w)) * R, b + A(0, -0.55 + 0.45 * w, -0.72 - 0.25 * w) * R, b + A(0, -0.95 + 0.85 * w, -0.66 - 0.55 * w) * R], [0.16 * R, 0.27 * R, 0.22 * R, 0.03 * R], "hair", n=14)
    if robot:
        ball(o, (0, 1.24 * R, 0), 0.13 * R, "badge", None, 12), limb(o, [A(0, 0.9, 0) * R, A(0, 1.2, 0) * R], 0.045 * R, "metal", n=4)
        for e in (-1, 1):
            limb(o, [A(e * 0.93, 0, 0) * R, A(e * 1.12, 0, 0) * R], [0.22 * R, 0.19 * R], "metal", n=4)
    if hat in ("cap", "beanie", "explorer", "wizard", "helmet"):
        dome = lambda v: np.where(v[..., 1:2] < 0.18, v * 0.5, v * 1.16)
        if hat != "wizard":
            ball(o, (0, 0.10 * R, -0.03 * R), R, "metal" if hat == "helmet" else "hat", n=26, shape=dome)
        ring = [(1.17 * np.sin(a) * R, 0.30 * R, 1.13 * np.cos(a) * R - 0.03 * R) for a in np.linspace(0, 2 * np.pi, 33)]
        if hat == "beanie":
            limb(o, ring, 0.11 * R, "hat", n=33, seg=10), ball(o, (0, 1.30 * R, -0.03 * R), 0.19 * R, "badge", None, 12)
        if hat == "cap":
            loft(o, [(0, 0.34 * R, 0.55 * R), (0, 0.31 * R, 1.25 * R), (0, 0.24 * R, 1.62 * R)], [(1.0 * R, 0.05 * R), (0.95 * R, 0.05 * R), (0.55 * R, 0.03 * R)], "hat", front=(0, 1, 0))
        if hat in ("explorer", "wizard"):
            loft(o, [(0, 0.27 * R, 0), (0, 0.33 * R, 0), (0, 0.38 * R, 0)], [(1.75 * R, 1.65 * R), (1.82 * R, 1.72 * R), (1.45 * R, 1.35 * R)], "hat", power=2)
            limb(o, [(x * 1.0, y + 0.13 * R, z * 1.0) for x, y, z in ring], 0.07 * R, "belt", n=33, seg=8)
        if hat == "wizard":
            limb(o, [(0, 0.30 * R, 0), (0, 1.1 * R, -0.05 * R), (0.10 * R, 1.75 * R, -0.25 * R), (0.25 * R, 2.05 * R, -0.60 * R)], [1.10 * R, 0.66 * R, 0.30 * R, 0.06 * R], "hat", n=18, seg=22)
    if d["goggles"] != "none":
        y, z = (0.60 if h != "none" or hat != "none" else 0.42), 0.97
        limb(o, [(1.10 * np.sin(a) * R, y * R, (1.08 * np.cos(a)) * R) for a in np.linspace(0, 2 * np.pi, 33)], 0.055 * R, "belt", n=33, seg=8)
        for e in (-1, 1):
            c = A(e * 0.34, y + 0.02, z + 0.12) * R
            F = rot("y", e * 18) @ rot("x", -22)
            limb(o, [c, c + F @ A(0, 0, 0.13 * R)], 0.225 * R, "metal", n=3, seg=20), ball(o, c + F @ A(0, 0, 0.30 * R), (0.185 * R, 0.185 * R, 0.085 * R), "glass", F, 14)
    return o


def build(s, d, pose="idle", p=None, gear=()):
    """Adds the character to scene s in pose p, facing forward (+z), feet on y = 0."""
    p = dict(REST, **(p or {}))
    o = s.sub()
    J = skeleton(d, p)
    u, W, B = J["u"], d["width"], d["boots"]
    up, tw = J["up"], J["twist"]
    fr = unit(np.cross(A(1, 0, 0), up))
    side = tw @ A(1, 0, 0)
    front = unit(np.cross(side, up))
    C = lambda t: J["hip"] + (J["neck"] - J["hip"]) * t
    for S, e in (("L", 1), ("R", -1)):  # legs and boots
        limb(o, [J["hp" + S], J["kn" + S], J["an" + S]], [0.082 * u * W, 0.068 * u * W, 0.060 * u * W], "legs", n=15)
        an, toe = J["an" + S], J["toe" + S]
        nrm = unit(np.cross(toe, A(1, 0, 0)))
        b = 0.072 * u * B
        drop = J["ankle"]
        sole = an - nrm * drop
        shin = (J["kn" + S] - an) * 0.52
        limb(o, [an + shin, an + nrm * 0.005], [0.074 * u * (0.7 + 0.3 * B), b * 0.86], "boot", n=6), limb(o, [an + shin * 1.02, an + shin * 0.84], 0.082 * u * (0.7 + 0.3 * B), "sole", n=3)
        cen = [sole + nrm * (b * 0.72) + toe * q * u * B for q in (-0.070, -0.02, 0.05, 0.115, 0.150)]
        loft(o, cen, [(b * 0.70, b * 0.62), (b * 0.98, b * 0.82), (b * 1.00, b * 0.76), (b * 1.02, b * 0.68), (b * 0.66, b * 0.46)], "boot", side=(1, 0, 0), front=nrm, power=2.2)
        cs = [sole + nrm * (b * 0.10) + toe * q * u * B for q in (-0.080, -0.03, 0.05, 0.115, 0.150)]
        loft(o, cs, [(b * 0.72, b * 0.16), (b * 1.06, b * 0.19), (b * 1.06, b * 0.19), (b * 1.10, b * 0.19), (b * 0.70, b * 0.16)], "sole", side=(1, 0, 0), front=nrm, power=3)
    ts = [(-0.10, 0.108, 0.088), (0.0, 0.128, 0.104), (0.30, 0.130, 0.108), (0.65, 0.128, 0.102), (0.90, 0.108, 0.086), (1.02, 0.060, 0.056)]
    loft(o, [C(t) for t, *_ in ts], [(a * u * W, b * u * W) for _, a, b in ts], "shirt" if d["top"] in ("none", "vest") else "top", side=side, front=front)
    if d["kind"] == "robot":
        ball(o, C(0.55) + front * 0.105 * u * W, 0.045 * u, "glass", None, 12)
    if d["top"] in ("jacket", "vest", "coat", "hoodie"):
        lo = -0.42 if d["top"] == "coat" else -0.07
        k = 1.10
        hs = [(lo, 0.150 if d["top"] == "coat" else 0.134, 0.122), (0.10, 0.134, 0.110), (0.5, 0.131, 0.108), (0.88, 0.112, 0.090)]
        if d["top"] in ("vest", "coat"):
            loft(o, [C(t) for t, *_ in hs], [(a * u * W * k, b * u * W * k) for _, a, b in hs], "top", side=side, front=front)
        hem = C(lo + 0.06)
        ell = lambda c, a, b, r, m: limb(o, [c + side * a * np.cos(g) + front * b * np.sin(g) for g in np.linspace(0, 2 * np.pi, 29)], r, m, n=29, seg=8)
        ell(hem, 0.132 * u * W, 0.110 * u * W, 0.022 * u, "top2")
        limb(o, [C(t) + front * (0.110 + 0.004 * np.sin(3 * t)) * u * W for t in (lo + 0.08, 0.3, 0.6, 0.88)], 0.010 * u, "metal", n=10, seg=8)
        for e in (-1, 1):  # collar
            limb(o, [C(1.0) + side * e * 0.10 * u * W - front * 0.03 * u, C(0.97) + side * e * 0.085 * u * W + front * 0.055 * u, C(0.86) + side * e * 0.022 * u + front * 0.104 * u], [0.032 * u, 0.034 * u, 0.016 * u], "top2", n=10, seg=10)
            block(o, C(0.26) + side * e * 0.070 * u * W + front * 0.102 * u * W, (0.032 * u, 0.026 * u, 0.012 * u), "top2", None, 0.4)
        if d["top"] == "hoodie":
            ell(C(0.98) - front * 0.05 * u, 0.10 * u, 0.085 * u, 0.045 * u, "top")
        c = C(0.64) + side * 0.072 * u * W + front * 0.104 * u * W  # a small badge, the same on every frame
        n = dict(star=5, leaf=2, sun=8, drop=1)[d["badge"]]
        ball(o, c, 0.019 * u, "badge", None, 10)
        for i in range(n):
            g = 2 * np.pi * i / n + np.pi / 2
            v = side * np.cos(g) + up * np.sin(g)
            limb(o, [c, c + v * 0.036 * u], [0.014 * u, 0.003 * u], "badge", n=5, seg=8)
    if d["belt"] != "none":
        c = C(-0.03) if d["top"] in ("none", "vest") else C(0.10)
        q = 1.0 if d["top"] in ("none", "vest") else 1.03
        limb(o, [c + side * 0.130 * q * u * W * np.cos(g) + front * 0.106 * q * u * W * np.sin(g) for g in np.linspace(0, 2 * np.pi, 29)], 0.018 * u, "belt", n=29, seg=8), block(o, c + front * 0.122 * q * u * W, (0.026 * u, 0.022 * u, 0.010 * u), "metal", None, 0.3)
    for S in "LR":  # arms
        sh, el, wr = J["sh" + S], J["el" + S], J["wr" + S]
        sleeve = "shirt" if d["top"] in ("none", "vest") else "top"
        limb(o, [sh, el, wr], [0.060 * u, 0.053 * u, 0.050 * u], sleeve, n=15)
        v = unit(wr - el)
        limb(o, [wr - v * 0.016 * u, wr + v * 0.008 * u], 0.058 * u, "top2" if sleeve == "top" else "shirt", n=3)
        h = wr + v * 0.046 * u
        ball(o, h, (0.056 * u, 0.060 * u, 0.056 * u), "glove", None, 14)
        t = unit(front * 0.7 + up * 0.5 - v * 0.2)
        limb(o, [h, h + t * 0.050 * u], [0.022 * u, 0.018 * u], "glove", n=5, seg=10)
        J["hand" + S], J["reach" + S] = h, v
    if d["tail"] != "none":
        b = C(0.0) - front * 0.09 * u
        w = p["wind"]
        limb(o, [b, b - front * 0.16 * u + A(0, 0.02, 0), b - front * (0.26 + 0.05 * w) * u + A(0, 0.16 * u, 0), b - front * 0.22 * u + A(0, 0.34 * u, 0)], [0.035 * u, 0.065 * u, 0.085 * u, 0.02 * u] if d["tail"] == "fox" else 0.028 * u, "hair", n=16)
    if d["bag"] != "none":
        bp = C(0.55) - front * 0.185 * u
        R3 = np.stack([side, up, front], 1)
        block(o, bp, A(0.120, 0.150, 0.085) * u, "bag", R3, 0.55), block(o, bp - up * 0.045 * u - front * 0.075 * u, A(0.080, 0.070, 0.035) * u, "bag2", R3, 0.5)
        block(o, bp + up * 0.085 * u - front * 0.012 * u, A(0.126, 0.055, 0.092) * u, "bag2", R3, 0.5), block(o, bp + up * 0.045 * u - front * 0.105 * u, A(0.018, 0.022, 0.010) * u, "metal", R3, 0.3)
        limb(o, [bp - up * 0.185 * u - side * 0.120 * u, bp - up * 0.185 * u + side * 0.120 * u], 0.047 * u, "shirt", n=6), [limb(o, [bp - up * 0.185 * u + side * e * 0.062 * u, bp - up * 0.185 * u + side * e * 0.078 * u], 0.053 * u, "belt", n=3) for e in (-1, 1)]
        for e in (-1, 1):
            limb(o, [C(0.95) + side * e * 0.080 * u * W - front * 0.06 * u, C(1.0) + side * e * 0.082 * u * W + front * 0.02 * u, C(0.82) + side * e * 0.088 * u * W + front * 0.104 * u, C(0.42) + side * e * 0.100 * u * W + front * 0.100 * u, C(0.25) + side * e * 0.128 * u * W + front * 0.02 * u], 0.016 * u, "bag2", n=16, seg=8)
    if d["cape"] != "none":
        w = p["wind"]
        a = C(0.95) - front * 0.085 * u
        rows = [(a, 0.105), (C(0.5) - front * (0.15 + 0.06 * w) * u, 0.15), (C(0.0) - front * (0.19 + 0.20 * w) * u, 0.18), (C(-0.45) - front * (0.20 + 0.42 * w) * u + A(0, 0.14 * abs(w) * u, 0), 0.20)]
        loft(o, [r for r, _ in rows], [(q * u, 0.014 * u) for _, q in rows], "cape", side=side, front=front, power=5)
    if d["scarf"] != "none":
        c = C(1.02)
        limb(o, [c + side * 0.082 * u * np.cos(g) + front * 0.078 * u * np.sin(g) + up * 0.008 * u * np.sin(2 * g) for g in np.linspace(0, 2 * np.pi, 25)], 0.042 * u, "scarf", n=25, seg=10)
        w = p["wind"]
        b = c - front * 0.085 * u + side * 0.045 * u
        for k, l in ((0, 1.0), (1, 0.78)):
            z = side * (0.02 - 0.055 * k) * u
            flow = lambda t: b + z - front * (0.04 + 0.30 * w * t if w > 0 else 0.04 + 0.04 * t) * l * u - up * (0.27 * (1 - min(1, abs(w)) * 0.85) * t * (1 if w >= 0 else -0.9)) * l * u + up * (0.20 * t * max(0, -w)) * u + up * 0.022 * np.sin(5 * t + 2.2 * k + 5 * w) * t * u
            limb(o, [flow(t) for t in np.linspace(0, 1, 16)], [0.034 * u, 0.046 * u, 0.050 * u], "scarf", n=16, flat=0.38, seg=12)
    hd = build_head(s, d, J, p)
    o.add(hd, J["head"], R=J["headR"])
    if "skateboard" in gear:
        J["rise"] += 0.105
    from .things import gear_on

    for g in gear:
        gear_on(o, g, J, dict(side=side, front=front, up=up, C=C), d, p)
    # spin around the middle, then stand on the ground
    c = J["center"]
    R = rot("x", p["spin"])
    s.add(o, A(0, J["rise"], 0) + c - R @ c, R=R)
    return J


TURN = 56  # how far characters are turned to the right, so the face still shows


def scene(d, p, gear=(), turn=None):
    s = Scene()
    s.smooth = True
    mats(s, d)
    o = s.sub()
    build(o, d, p=p, gear=gear)
    look = p.get("look", 0)
    s.add(o, yaw=(TURN if turn is None else turn) if not look else 180)
    return s
