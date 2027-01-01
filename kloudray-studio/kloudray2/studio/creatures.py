"""Things sculpted from a recipe: a short list of clay shapes with sizes and colours. A recipe is only numbers and words,
never code, so it is safe to get one from an AI or a friend. The same recipe always makes the same thing.

A recipe: {"name", "kind": creature | object | item, "flies": bool, "shapes": [...]}. Metres, y = 0 is the ground, the thing
looks toward +x, +z is the side nearest to us. Shape keys:
  kind    ball | limb | block | spike | ring
  at      [x, y, z]            the middle (ball, block, ring)
  points  [x,y,z, x,y,z, ...]  the line to follow (limb, spike), 2 to 8 points
  size    ball, block: [x, y, z] half sizes.  limb: radii along it.  spike: [radius at the start].  ring: [radius, thickness]
  turn    [x, y, z] degrees
  color   "#rrggbb" or a colour name.   glow: true = gives light.   shine: 0 to 1
  part    body, head, jaw, tail, wing, leg, arm, or any of those with a number (leg2). Parts of a creature move on their own.
  mirror  true = also on the other side (z flipped): legs, wings, eyes, ears"""

import numpy as np
from ..kit.scene import Scene, rot
from ..factory.hero import COLORS, rgb, clay
from ..factory.shapes import A, ball, limb, block, unit

PARTS = ("body", "head", "jaw", "tail", "wing", "leg", "arm")
KINDS = ("ball", "limb", "block", "spike", "ring")
MOVES = {"idle": (8, 8, True), "move": (8, 12, True), "attack": (6, 12, False), "hurt": (4, 12, False)}
RIG = 1  # raise only if old recipes would come out looking different
TURN = -34  # turned a little toward us, so the face shows


class Bad(ValueError):
    pass


def color(c):
    c = str(c).strip().lower()
    if c in COLORS:
        return COLORS[c]
    if len(c) == 7 and c[0] == "#" and all(q in "0123456789abcdef" for q in c[1:]):
        return c
    raise Bad(f"'{c}' is not a colour")


def clean(r):
    """Checks a recipe and brings every number into a sensible range. Raises Bad with a reason."""
    num = lambda v, lo, hi: float(np.clip(float(v), lo, hi)) if np.isfinite(float(v)) else lo
    shapes = []
    for s in list(r.get("shapes") or [])[:90]:
        k = s.get("kind")
        if k not in KINDS:
            raise Bad(f"unknown shape '{k}'")
        size = [num(v, 0.002, 3) for v in (s.get("size") or [0.1])][:8]
        at = ([num(v, -4, 4) for v in (s.get("at") or [])] + [0, 0, 0])[:3]
        pts = [num(v, -4, 4) for v in (s.get("points") or [])]
        pts = pts[: len(pts) // 3 * 3][:24]
        if k in ("limb", "spike") and len(pts) < 6:
            continue
        if k in ("ball", "block"):
            size = (size * 3)[:3] if len(size) < 3 else size[:3]
        if k == "ring":
            size = (size + [size[0] * 0.25])[:2]
        part = str(s.get("part") or "body").lower()
        part = part if part.rstrip("0123456789") in PARTS else "body"
        shapes.append(dict(kind=k, at=at, points=pts, size=size, turn=([num(v, -360, 360) for v in (s.get("turn") or [])] + [0, 0, 0])[:3], color=color(s.get("color", "grey")), glow=bool(s.get("glow")), shine=num(s.get("shine") or 0.2, 0, 1), part=part, mirror=bool(s.get("mirror"))))
    if not shapes:
        raise Bad("there are no shapes in it")
    kind = r.get("kind") if r.get("kind") in ("creature", "object", "item") else "object"
    return dict(name=str(r.get("name") or "Thing")[:40], kind=kind, flies=bool(r.get("flies")), shapes=shapes)


def _add(o, s, flip, mats):
    key = (s["color"], s["glow"], round(s["shine"], 1))
    if key not in mats:
        n = f"r{len(mats)}"
        c = rgb(s["color"])
        if s["glow"]:
            o.mat(n, c, e=tuple(1.5 * np.array(c) + 0.10))
        else:
            o.mat(n, c, clay(c), rough=0.75 - 0.6 * s["shine"], scale=7 if s["shine"] < 0.7 else 0, bump=0.05 if s["shine"] < 0.7 else 0, contrast=1.6)
        mats[key] = n
    m, f = mats[key], A(1, 1, -1 if flip else 1)
    R = rot("z", s["turn"][2]) @ rot("y", s["turn"][1]) @ rot("x", s["turn"][0])
    if flip:
        M = np.diag(f)
        R = M @ R @ M
    at, k = A(*s["at"]) * f, s["kind"]
    P = np.array(s["points"]).reshape(-1, 3) * f if s["points"] else None
    if k == "ball":
        ball(o, at, s["size"], m, R)
    elif k == "block":
        block(o, at, s["size"], m, R, 0.35)
    elif k == "ring":
        a = np.linspace(0, 2 * np.pi, 33)
        limb(o, (np.stack([np.cos(a), np.sin(a), 0 * a], 1) * s["size"][0]) @ R.T + at, s["size"][1], m, n=33, seg=10)
    else:
        limb(o, P, s["size"] if k == "limb" else [s["size"][0], s["size"][0] * 0.55, 0.004], m, n=18, seg=14)


def _center(shapes, pick):
    q = [np.mean(np.array(s["points"]).reshape(-1, 3), 0) if s["points"] else A(*s["at"]) for s in shapes if pick(s)]
    return np.mean(q, 0) if q else A(0, 0.3, 0)


def scene(r, move="idle", i=0):
    """The scene for frame i of a move. Objects and items only have the still one."""
    sc = Scene()
    sc.smooth = True
    mats, S = {}, r["shapes"]
    o = sc.sub()
    if r["kind"] != "creature":
        for s in S:
            _add(o, s, False, mats), s["mirror"] and _add(o, s, True, mats)
        sc.add(o, yaw=-24 if r["kind"] == "object" else -14)
        if r["kind"] == "object":  # stands flat on the ground, nothing pokes through it
            sc.t = [np.maximum(v.reshape(-1, 3), [-99, 0, -99]).reshape(v.shape).astype(v.dtype) for v in sc.t]
        return sc
    n = MOVES[move][0]
    t = i / n if MOVES[move][2] else i / max(1, n - 1)
    w = lambda ph=0.0, k=1: np.sin(2 * np.pi * (k * t + ph))
    body = _center(S, lambda s: s["part"].startswith("body"))
    body[2] = 0
    has = lambda p: any(s["part"].startswith(p) for s in S)
    hops = move == "move" and not has("leg") and not r["flies"]
    squash, lift, lean, push = 1.0, 0.0, 0.0, 0.0
    hit = np.interp(t, [0, 0.25, 0.5, 0.75, 1], [0, -0.5, 1, 0.8, 0])
    if move == "idle":
        squash, lift = 1 + 0.030 * w(), 0.05 * w() if r["flies"] else 0
    if move == "move":
        squash, lift = (1 + 0.16 * w(0.05), 0.22 * max(0, w())) if hops else (1 + 0.02 * w(0, 2), 0.06 * w() if r["flies"] else 0.022 * abs(w()))
        lean = 7 if r["flies"] else 2
    if move == "attack":
        lean, push, squash = 14 * hit, 0.16 * hit, 1 - 0.05 * hit
    if move == "hurt":
        k = np.interp(t, [0, 0.3, 1], [0.6, 1, 0])
        lean, push, squash = -16 * k, -0.07 * k, 1 - 0.10 * k
    groups = {}
    for s in S:
        for side in (1, -1) if s["mirror"] else (1,):
            groups.setdefault((s["part"], side), []).append(s)
    for (part, side), G in groups.items():
        g = o.sub()
        for s in G:
            _add(g, s, side < 0, mats)
        base = part.rstrip("0123456789")
        ph = 0.5 * (side < 0) + 0.37 * (int(part[len(base) :] or 1) - 1)
        ax = A(0, 0, 0)
        if base == "leg":
            ax[2] = (30 * w(ph) if move == "move" else -14 * hit if move == "attack" else 0) * 1.0
        if base == "arm":
            ax[2] = -24 * w(ph) if move == "move" else 62 * hit if move == "attack" else 4 * w(ph)
        if base == "wing":
            ax[0] = -side * (38 * w(0, 2) if move == "move" else 16 * w() if move == "idle" and not r["flies"] else 30 * w(0, 2) if move == "idle" else 30 * abs(hit))
        if base == "tail":
            ax[1], ax[2] = 13 * w(0.1), 5 * w(0.3) - 12 * (hit if move == "attack" else 0)
        if base == "head":
            ax[2] = 3.5 * w(0.2) if move in ("idle", "move") else -10 * hit if move == "attack" else 12
        if base == "jaw":
            ax[2] = -24 * max(0, hit) if move == "attack" else -2.5 - 2.5 * w(0.2) if move != "hurt" else -14
        pts = np.concatenate([np.array(s["points"]).reshape(-1, 3) if s["points"] else A(*s["at"])[None] for s in G]) * A(1, 1, side)
        target = _center(S, lambda s: s["part"].startswith("head")) if base == "jaw" and has("head") else body
        j = pts[np.argmin(np.linalg.norm(pts - target, axis=1))]  # where the part is attached
        if base == "arm" and move == "attack":
            tip = pts[np.argmax(np.linalg.norm(pts - j, axis=1))]
            ax[2] = (-82 if tip[1] > j[1] + 0.15 else 62) * hit  # something held up comes down on the target, a fist goes up
        R = rot("y", ax[1]) @ rot("x", ax[0]) @ rot("z", ax[2])
        o.add(g, j - R @ j, R=R) if base != "body" else o.add(g)
    R = rot("z", -lean)
    c = A(body[0], 0 if not r["flies"] else body[1], 0)
    sq = A(1 / np.sqrt(squash), squash, 1 / np.sqrt(squash))
    b = sc.sub()
    b.add(o, scale=sq), sc.add(b, rot("y", TURN) @ (c - R @ c + A(push, lift, 0)), R=rot("y", TURN) @ R)
    return sc


def box(r):
    """(width, height above the ground, depth below it) in metres that hold every frame of every move."""
    lo, hi = A(9, 9, 9), A(-9, -9, -9)
    for m, (n, *_) in MOVES.items() if r["kind"] == "creature" else [("idle", (1,))]:
        for i in range(n):
            v = np.concatenate(scene(r, m, i).t).reshape(-1, 3)
            lo, hi = np.minimum(lo, v.min(0)), np.maximum(hi, v.max(0))
    return 2 * max(abs(lo[0]), abs(hi[0])) + 0.16, hi[1] + 0.10, max(0.06, 0.06 - lo[1])


# ---- a few ready-made ones, so there are enemies without an AI too
B = lambda at, size, color, part="body", **k: dict(kind="ball", at=at, size=size, color=color, part=part, **k)
L = lambda points, size, color, part="body", **k: dict(kind="limb", points=points, size=size, color=color, part=part, **k)
K = lambda points, size, color, part="body", **k: dict(kind="spike", points=points, size=size, color=color, part=part, **k)


def eyes(x, y, z, r, part="head", iris="#3a2430"):
    return [B([x, y, z], [r * 0.7, r, r * 0.8], "#fbfaf5", part, mirror=True, shine=0.6), B([x + r * 0.45, y, z + r * 0.12], [r * 0.45, r * 0.62, r * 0.5], iris, part, mirror=True, shine=0.8), B([x + r * 0.82, y + r * 0.34, z + r * 0.18], [r * 0.16] * 3, "#ffffff", part, mirror=True, glow=True)]


READY = {
    "slime": dict(name="Slime", kind="creature", shapes=[B([0, 0.20, 0], [0.34, 0.25, 0.31], "#58b89a", shine=0.75), B([0, 0.06, 0], [0.355, 0.10, 0.325], "#3f9a80", shine=0.7), B([-0.10, 0.36, 0.14], [0.06, 0.035, 0.03], "#e9fff6", glow=True, turn=[0, 0, 25]), L([0, 0.42, 0, 0.02, 0.55, 0, 0.12, 0.60, 0], [0.018, 0.012], "#3f9a80"), B([0.14, 0.60, 0], [0.045] * 3, "#ffd98a", glow=True), *eyes(0.27, 0.24, 0.13, 0.065, "body"), L([0.345, 0.13, 0.05, 0.36, 0.115, 0, 0.345, 0.13, -0.05], [0.012], "#22574a")]),
    "bat": dict(name="Bat", kind="creature", flies=True, shapes=[B([0, 0.62, 0], [0.17, 0.18, 0.16], "#6b4a8c"), B([0.05, 0.56, 0], [0.13, 0.11, 0.11], "#b9a3e0"), *eyes(0.14, 0.67, 0.065, 0.048, "body"), K([0.0, 0.76, 0.08, -0.02, 0.92, 0.12], [0.06], "#6b4a8c", mirror=True), K([0.15, 0.565, 0.03, 0.165, 0.52, 0.03], [0.014], "#fbfaf5", mirror=True), L([-0.02, 0.66, 0.13, -0.05, 0.84, 0.34, -0.08, 0.72, 0.62], [0.030, 0.022, 0.008], "#4b3466", "wing", mirror=True), dict(kind="ball", at=[-0.05, 0.69, 0.33], size=[0.018, 0.12, 0.24], color="#8d5fb5", part="wing", mirror=True, turn=[8, 0, 0]), L([0, 0.46, 0.05, 0.01, 0.40, 0.05], [0.022, 0.014], "#4b3466", "leg", mirror=True)]),
    "beetle": dict(name="Beetle", kind="creature", shapes=[B([-0.05, 0.26, 0], [0.32, 0.20, 0.25], "#c2552e", shine=0.8), B([-0.03, 0.17, 0], [0.33, 0.10, 0.24], "#3a2a34"), L([-0.34, 0.30, 0, -0.05, 0.465, 0, 0.22, 0.34, 0], [0.010], "#3a2a34"), *[B([x, y, 0.15], [0.05, 0.05, 0.03], "#f1e2c0", mirror=True) for x, y in ((-0.18, 0.36), (0.04, 0.37), (-0.08, 0.27))], B([0.32, 0.22, 0], [0.13, 0.12, 0.14], "#3a2a34", "head", shine=0.6), *eyes(0.40, 0.26, 0.075, 0.046), K([0.40, 0.24, 0, 0.54, 0.34, 0, 0.56, 0.48, 0], [0.045], "#d39b2a", "head"), *[L([x, 0.18, 0.18, x + 0.02, 0.19, 0.33, x + 0.03, 0.02, 0.38], [0.028, 0.022, 0.018], "#3a2a34", f"leg{i + 1}", mirror=True) for i, x in enumerate((-0.20, 0.02, 0.20))]]),
    "dragon": dict(name="Dragon", kind="creature", shapes=[B([0, 0.55, 0], [0.38, 0.30, 0.28], "#3f8f7a"), B([0.10, 0.47, 0], [0.30, 0.24, 0.22], "#f1d9a0"), L([0.24, 0.66, 0, 0.42, 0.86, 0, 0.50, 1.02, 0], [0.17, 0.12, 0.11], "#3f8f7a"), L([0.31, 0.58, 0, 0.50, 0.80, 0, 0.58, 0.96, 0], [0.12, 0.085, 0.07], "#f1d9a0"), B([0.58, 1.12, 0], [0.19, 0.15, 0.155], "#3f8f7a", "head"), B([0.75, 1.07, 0], [0.13, 0.085, 0.11], "#4fa58e", "head"), B([0.85, 1.11, 0.045], [0.018, 0.014, 0.014], "#2b2430", "head", mirror=True), L([0.60, 1.00, 0, 0.82, 0.98, 0], [0.065, 0.05], "#f1d9a0", "jaw"), *eyes(0.69, 1.19, 0.085, 0.055, iris="#b5421f"), K([0.50, 1.22, 0.07, 0.40, 1.38, 0.10, 0.30, 1.44, 0.10], [0.045], "#f1e2c0", "head", mirror=True), *[K([x, y, 0, x - 0.05, y + 0.12, 0], [0.05], "#e27a2c") for x, y in ((0.20, 0.83), (0.04, 0.85), (-0.12, 0.83), (-0.26, 0.75))],
        L([-0.28, 0.52, 0, -0.58, 0.36, 0, -0.86, 0.36, 0, -1.02, 0.52, 0], [0.19, 0.12, 0.07, 0.03], "#3f8f7a", "tail"), K([-1.00, 0.50, 0, -1.12, 0.66, 0], [0.075], "#e27a2c", "tail"), L([0.20, 0.42, 0.18, 0.26, 0.20, 0.21, 0.26, 0.05, 0.21], [0.10, 0.08, 0.08], "#3f8f7a", "leg1", mirror=True), B([0.31, 0.045, 0.21], [0.11, 0.05, 0.085], "#4fa58e", "leg1", mirror=True), L([-0.20, 0.42, 0.18, -0.22, 0.20, 0.22, -0.24, 0.05, 0.22], [0.13, 0.09, 0.08], "#3f8f7a", "leg2", mirror=True), B([-0.19, 0.045, 0.22], [0.11, 0.05, 0.085], "#4fa58e", "leg2", mirror=True),
        L([-0.02, 0.78, 0.16, -0.16, 1.12, 0.34, -0.38, 1.26, 0.56], [0.040, 0.032, 0.012], "#2f6f60", "wing", mirror=True), L([-0.04, 0.78, 0.17, -0.34, 0.98, 0.34, -0.52, 1.06, 0.52], [0.04, 0.10, 0.03], "#e9a24a", "wing", mirror=True), L([-0.06, 0.80, 0.17, -0.22, 1.02, 0.33, -0.44, 1.16, 0.54], [0.04, 0.09, 0.03], "#e27a2c", "wing", mirror=True)]),
}
