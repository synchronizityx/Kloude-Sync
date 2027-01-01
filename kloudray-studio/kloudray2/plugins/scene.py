"""SCENE. Empty stages for games: soft, painted light and misty distance. The asset factory (factory.py) uses it to draw a
stage as separate see-through layers. On a normal scene it gives the same look in one picture."""

import numpy as np, cv2
from ..plugin import Lever
from .sprite import Sprite, blur, srgb, lin, shrink


class SceneStyle(Sprite):
    name = "scene"
    title = "Scene"
    about = "Empty, painted-looking stages with misty depth, drawn as separate layers for parallax scrolling."
    levers = {
        "mist": Lever(1.0, 0, 2, "How much far things fade into the air"),
        "soft": Lever(0.5, 0, 1, "Brush softness"),
        "bands": Lever(0.25, 0, 1, "0 = soft shading, 1 = flat cartoon steps"),
        "outline": Lever(0.0, 0, 2, "Dark outline. Usually off, so characters stand out from the stage"),
        "inner": Lever(0.25, 0, 1, "Lines between parts inside the shapes"),
        "rim": Lever(0.55, 0, 1.5, "Light edge from behind"),
        "shade": Lever(0.55, 0, 1, "How dark the shadow side is"),
        "bright": Lever(1.0, 0.3, 3, "Overall brightness"),
        "contrast": Lever(1.0, 0.5, 2, "Difference between light and dark"),
        "color": Lever(1.05, 0, 2, "Colour strength"),
        "glow": Lever(0.8, 0, 2, "Halo around things that give light"),
    }
    presets = {"stage": {}, "crisp": dict(soft=0.0, bands=0.6, inner=0.6, outline=0.6), "dreamy": dict(soft=0.9, mist=1.4, glow=1.2, inner=0.1)}
    default = "stage"

    def layer(self, f, v, k, air, fade, tint=1.0, low=0.0):
        """One see-through layer. air: colour of the distance (0 to 1). fade: how much of it, 0 to 1. tint: darkens the
        layer. low: extra mist near the bottom, 0 to 1."""
        q = self.cutout(f, {**v, "look": "painted", "shine": 0.25}, k)
        a = q[..., 3:]
        rgb = q[..., :3] * tint
        air = np.float32(air)
        m = np.clip(fade * v["mist"], 0, 0.95)
        y = np.linspace(0, 1, rgb.shape[0])[:, None, None].astype(np.float32)
        m = np.clip(m + low * v["mist"] * np.clip((y - 0.35) / 0.6, 0, 1) ** 1.6, 0, 0.97)
        rgb = rgb * (1 - m) + air * m
        if v["soft"] > 0:  # a light brush: colours run together a little, edges stay
            r = 1 + int(3 * v["soft"])
            p = np.clip(rgb * a + air * (1 - a), 0, 1).astype(np.float32)
            p = cv2.bilateralFilter(p, 2 * r + 1, 0.09, r)
            rgb = np.where(a > 0.98, p, rgb)
        return np.dstack([np.clip(rgb, 0, 1), a]).astype(np.float32)

    def develop(self, f, v):
        q = self.cutout(f, {**v, "look": "painted", "shine": 0.25})
        y = np.linspace(0, 1, f.h)[:, None, None]
        sky = np.float32([0.55, 0.74, 0.88]) * (1 - y) + np.float32([0.97, 0.90, 0.78]) * y
        z = np.where(f.depth > 0, f.depth, np.inf)
        near = np.percentile(f.depth[f.depth > 0], 5) if (f.depth > 0).any() else 1
        m = np.clip(0.55 * v["mist"] * (1 - np.exp(-np.maximum(z - near, 0) / (6 * near))), 0, 0.9)[..., None]
        rgb = q[..., :3] * (1 - m) + sky * m
        return (rgb * q[..., 3:] + sky * (1 - q[..., 3:])).astype(np.float32)
