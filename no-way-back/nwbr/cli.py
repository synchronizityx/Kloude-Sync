"""Shared command line for the scene scripts."""

import argparse, os
from .engine import ROOT


def options(name, spp):
    p = argparse.ArgumentParser(description=name)
    p.add_argument("--scale", type=float, default=1.0, help="1 = 2560x1440, 0.3 = quick preview")
    p.add_argument("--spp", type=int, default=spp, help="path-tracer samples per pixel (unused by 01)")
    p.add_argument("--out", default=os.path.join(ROOT, "build", name + ".png"))
    p.add_argument(
        "--regrade", action="store_true", help="reuse the last render, redo only the grade (scenes 06 onward)"
    )
    return p.parse_args()
