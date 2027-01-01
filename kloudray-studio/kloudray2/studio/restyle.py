"""Draws an asset in any of the engine's styles, still cut out with a see-through background, and runs filters over it."""

import os, subprocess, tempfile
import numpy as np, cv2
from .. import engine
from ..kit.props import sky
from ..plugin import Frame
from ..factory import shoot

SPRITE_LOOKS = ("storybook", "ink", "soft", "pixel16")  # these come straight from the SPRITE style and are quick
NAMES = {"storybook": "Storybook clay", "ink": "Bold cartoon", "soft": "Soft, no lines", "pixel16": "Real pixel art"}
CALM = {  # settings that suit one thing on an empty background instead of a whole scene
    "pixel-enhanced": dict(haze=0, far_blur=0, motes=0, glow=0.15), "pixel-pro": dict(haze=0, shafts=0, tilt=0, motes=0, glow=0.2), "santa": dict(flakes=0, glow=0.05, memory=0.1, focus=0, bright=0.8), "anime-basic": dict(beams=0, motes=0, sky_wash=0.05, glow=0.1, backdrop=0), "comic": dict(border=False, paper=0.1),
    "clay-pro": dict(focus=0), "clay-enhanced": dict(focus=0), "photoreal-pro": dict(lens=0, bright=1.25), "photoreal": dict(bright=1.25), "abstract": dict(anchor=0.97, recolor=0.45, dissolve=0.25, apart=0.15, bright=2.4, veil=0.0, states=2, particles=0.3),
}
LINES = {"comic": 3, "anime-basic": 2, "pixel": 1, "pixel-enhanced": 1, "pixel-pro": 1}  # how far a style draws outside the shape


def styles():
    """{name: (title, about, quick?)} in the order the app shows them."""
    out = {n: (NAMES[n], "", True) for n in SPRITE_LOOKS}
    E = engine.styles()
    for n in "clay-basic clay-enhanced clay-pro photoreal photoreal-pro comic anime-basic pixel pixel-enhanced pixel-pro santa abstract".split():
        if n in E:
            out[n] = (E[n].title.replace("Photorealistic", "PhotoReal").replace(", Hand Drawn", "").replace("PhotoReal, Basic", "PhotoReal"), E[n].about, False)
    return out


def heavy(name, scene, w, h, unit, pivot, quality="draft"):
    """One picture in an engine style, w x h pixels with transparency."""
    st = engine.styles()[name]
    v = st.values(None, {k: q for k, q in CALM.get(name, {}).items() if k in st.levers})
    tall = max(h, w * 9 / 16) / unit  # the engine draws 16:9, so the asset sits in the middle of a wider picture
    cx, cy = (w / 2 - pivot[0]) / unit, (pivot[1] - h / 2) / unit
    env, _ = sky((0.86, 0.88, 0.92), (0.40, 0.56, 0.86), (-0.45, 0.72, 0.62))
    shot = dict(cam=(cx, cy, 12), tgt=(cx, cy, 0), fov=20, ortho=tall, env=env, sun=shoot.SUN, sunc=(3.3, 3.0, 2.5), sunr=0.03, aosz=0.35, envcam=0.45)
    shot = st.prepare(scene, shot, v)
    tex = shot.pop("textures", ())
    W, H, spp = st.size(v, "draft" if quality == "draft" else "good")
    if W > 1280 and quality == "draft":
        W, H = 1280, 720
    exe = shoot.renderer()
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, "s.scn"), os.path.join(d, "s.raw")
        scene.write(a, W, H, min(spp, 48), textures=tex, **{k: q for k, q in shot.items() if k not in engine.NOTES})
        r = subprocess.run([exe, "s.scn", "s.raw"], cwd=d, capture_output=True, text=True, stdin=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if r.returncode:
            raise SystemExit("The renderer stopped: " + r.stderr[-200:])
        f = Frame(open(b, "rb").read(), scene, shot, 1)
    img = np.clip(st.develop(f, v), 0, 1).astype(np.float32)
    solid = (f.obj >= 0).astype(np.uint8)
    if img.shape[:2] != solid.shape:  # pixel styles hand back a smaller or larger picture
        solid = cv2.resize(solid, img.shape[1::-1], interpolation=cv2.INTER_AREA if img.shape[0] < solid.shape[0] else cv2.INTER_NEAREST)
    grow = int(round(LINES.get(name, 0) * img.shape[0] / 540))
    a = cv2.dilate(solid, np.ones((2 * grow + 1,) * 2, np.uint8)) if grow else solid
    if not grow:  # the last pixels at the edge have sky mixed in: take their colour from just inside
        core = cv2.erode(solid, np.ones((3, 3), np.uint8))
        if core.any():
            _, near = cv2.distanceTransformWithLabels(1 - core, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
            ys, xs = np.nonzero(core)
            at = np.zeros(near.max() + 1, int)
            at[near[ys, xs]] = np.arange(len(ys))
            img = np.where(core[..., None] > 0, img, img[ys, xs][at[near]])
    q = np.dstack([img * a[..., None], a]).astype(np.float32)
    k = tall * unit / img.shape[0]  # final pixels per drawn pixel
    size = (max(1, round(img.shape[1] * k)), max(1, round(img.shape[0] * k)))
    hard = name.startswith("pixel")
    q = cv2.resize(q, size, interpolation=cv2.INTER_NEAREST if hard and k > 1 else cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    y, x = (size[1] - h) // 2, (size[0] - w) // 2
    q = np.pad(q, ((max(0, -y),) * 2, (max(0, -x),) * 2, (0, 0)))[max(0, y) :, max(0, x) :][:h, :w]
    alpha = np.clip(q[..., 3:], 0, 1)
    return np.dstack([np.clip(q[..., :3] / np.maximum(alpha, 1e-3), 0, 1), alpha]).astype(np.float32)


# ------------------------------------------------------------- filters
def filters():
    return engine.filters()


def finish(img, name, amount=1.0, wraps=False):
    """Runs one filter over an RGBA picture. The outline stays as it is. wraps: the picture repeats sideways and must still."""
    f = filters()[name]
    v = f.values()
    v["amount"] = float(np.clip(amount, 0, 1))
    rgb, a = img[..., :3].astype(np.float32), img[..., 3:]
    pad = 48 if wraps else 0
    if pad:
        rgb = np.concatenate([rgb[:, -pad:], rgb, rgb[:, :pad]], 1)
        a = np.concatenate([a[:, -pad:], a, a[:, :pad]], 1)
    soft = f.spreads and a.min() < 0.99  # a filter that smears colour must not pull in the empty part
    if soft:
        k = cv2.GaussianBlur(a, (0, 0), 3)[..., None]
        fill = cv2.GaussianBlur(rgb * a, (0, 0), 3) / np.maximum(k, 1e-3)
        rgb = np.where(a > 0.5, rgb, fill).astype(np.float32)
    out = np.clip(f.apply(rgb, None, v), 0, 1)
    return np.dstack([out, a])[:, pad : out.shape[1] - pad or None].astype(np.float32)
