"""Locates and runs the two compiled programs, reads their output."""

import os, struct, subprocess
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, "build")


def _exe(name):
    p = os.path.join(WORK, name + (".exe" if os.name == "nt" else ""))
    if not os.path.exists(p):
        raise SystemExit(f"{p} not found - build first (see README)")
    return p


def work(name):
    return os.path.join(WORK, name)


def volume(mode, w, h, name):
    """mode 1 = gas canyon (perspective), 2 = cosmic web (equirect). Cached by size."""
    p = work(f"{name}_{w}x{h}.f32")
    if not os.path.exists(p):
        subprocess.run([_exe("volume"), str(mode), str(w), str(h), p], check=True)
    return np.fromfile(p, np.float32).reshape(h, w, 3)


def render(scn, out, scale=1, spp=None):
    subprocess.run([_exe("pathtracer"), scn, out, str(scale)] + ([str(spp)] if spp else []), check=True)


def load(p):
    b = open(p, "rb").read()
    W, H = struct.unpack("<2i", b[:8])
    a = np.frombuffer(b, np.float32, offset=8)
    n = W * H
    return (
        a[: 3 * n].reshape(H, W, 3).copy(),
        a[3 * n : 4 * n].reshape(H, W).copy(),
        a[4 * n : 7 * n].reshape(H, W, 3).copy(),
    )


def shoot(s, opt, name, ex=1.0, bl=0.13, paintv=0.55, vig=0.25, con=1.06, sat=1.1, fx=None, grain=0.012, **k):
    """Write the scene, path-trace it, then apply the shared grade. fx(colour, depth, k) edits HDR colour first."""
    look = (ex, bl, paintv, vig, con, sat, fx, grain)
    if opt.regrade:
        return grade(opt, name, *look)
    s.write(work(name + ".scn"), 2560, 1440, opt.spp, k.pop("depth", 5), **k)
    render(work(name + ".scn"), work(name + ".raw"), opt.scale)
    grade(opt, name, *look)


def grade(opt, name, ex=1.0, bl=0.13, paintv=0.55, vig=0.25, con=1.06, sat=1.1, fx=None, grain=0.012):
    from .post import bloom, film, paint, usm, finish

    c, d, n = load(work(name + ".raw"))
    k = c.shape[1] / 2560
    if fx:
        c = fx(c, d, k).astype(np.float32)
    im = paint(film(bloom(c, bl, k), ex), max(2, 5 * k), paintv)
    finish(usm(im, 1.3, 0.38), opt.out, vig=vig, con=con, sat=sat, grain=grain)
    print("wrote", opt.out)
