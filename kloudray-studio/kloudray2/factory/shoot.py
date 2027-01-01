"""Photographs a small scene straight on, without random light, and hands it to a style. One unit = one metre."""

import os, subprocess, sys, tempfile
import numpy as np
from .. import engine
from ..plugin import Frame

SUN = (-0.45, 0.72, 0.62)


def renderer():
    """The one built on this computer, otherwise the ready-made one for Windows or for Macs with an Apple chip."""
    nt = os.name == "nt"
    exe = os.path.join(engine.ROOT, "build", "render2" + (".exe" if nt else ""))
    if os.path.exists(exe):
        return exe
    if nt:
        try:
            from numpy._core._multiarray_umath import __cpu_features__ as cpu
        except ImportError:
            cpu = {}
        for name in ("render2-avx2.exe",) * bool(cpu.get("AVX2") and cpu.get("FMA3")) + ("render2.exe",):
            if os.path.exists(os.path.join(engine.ROOT, "bin", "windows", name)):
                return os.path.join(engine.ROOT, "bin", "windows", name)
    mac = os.path.join(engine.ROOT, "bin", "mac", "render2")
    if sys.platform == "darwin" and os.path.exists(mac):
        return mac
    raise SystemExit("The renderer is missing. Run build.sh in the kloudray-studio folder first.")


def frame(scene, w, h, unit, pivot, k=3, sun=SUN, aosz=0.35, rays=20):
    """w x h: final pixels. unit: pixels per metre. pivot: where the point (0, 0, 0) lands, in pixels from the top left.
    k: how many times finer it is drawn before shrinking. Returns the frame, k times larger than asked."""
    exe = renderer()
    cx, cy = (w / 2 - pivot[0]) / unit, (pivot[1] - h / 2) / unit
    shot = dict(cam=(cx, cy, 60), tgt=(cx, cy, 0), fov=20, ortho=h / unit, sun=sun, sunc=(1, 1, 1), sunr=0.01, aosz=aosz, depth=rays)
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, "s.scn"), os.path.join(d, "s.raw")
        scene.write(a, w * k, h * k, 0, **shot)
        r = subprocess.run([exe, "s.scn", "s.raw"], cwd=d, capture_output=True, text=True, stdin=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if r.returncode:
            raise SystemExit("The renderer stopped: " + r.stderr[-300:])
        f = Frame(open(b, "rb").read(), scene, {**shot, "paint": "linear"}, 1)
    return f
