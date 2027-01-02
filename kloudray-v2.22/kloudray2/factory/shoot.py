"""Photographs a small scene straight on, without random light, and hands it to a style. One unit = one metre."""

import os, subprocess, tempfile
import numpy as np
from .. import engine
from ..plugin import Frame

SUN = (-0.45, 0.72, 0.62)


def frame(scene, w, h, unit, pivot, k=3, sun=SUN, aosz=0.35, rays=20):
    """w x h: final pixels. unit: pixels per metre. pivot: where the point (0, 0, 0) lands, in pixels from the top left.
    k: how many times finer it is drawn before shrinking. Returns the frame, k times larger than asked."""
    exe = os.path.join(engine.ROOT, "build", "render2" + (".exe" if os.name == "nt" else ""))
    if not os.path.exists(exe):
        raise SystemExit("The renderer is not built yet. Run build.sh in the kloudray-v2.22 folder first.")
    cx, cy = (w / 2 - pivot[0]) / unit, (pivot[1] - h / 2) / unit
    shot = dict(cam=(cx, cy, 60), tgt=(cx, cy, 0), fov=20, ortho=h / unit, sun=sun, sunc=(1, 1, 1), sunr=0.01, aosz=aosz, depth=rays)
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, "s.scn"), os.path.join(d, "s.raw")
        scene.write(a, w * k, h * k, 0, **shot)
        r = subprocess.run([exe, a, b], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit("The renderer stopped: " + r.stderr[-300:])
        f = Frame(open(b, "rb").read(), scene, {**shot, "paint": "linear"}, 1)
    return f
