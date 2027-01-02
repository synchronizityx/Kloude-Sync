"""Small test scene: a few shapes, a light and a sky. Renders in seconds in any style."""
from kloudray2 import *


def build(s):
    s.mat("floor", (0.62, 0.55, 0.42), (0.52, 0.47, 0.38), rough=0.8, scale=0.6, tex="flagstone", tscale=3)
    s.mat("red", (0.75, 0.12, 0.06), rough=0.4, tex="paint", tscale=2)
    s.mat("blue", (0.05, 0.25, 0.6), rough=0.2)
    s.mat("stone", (0.4, 0.4, 0.42), rough=0.9, tex="concrete", tscale=2)
    s.mat("lamp", (0, 0, 0), e=(9, 6, 2))
    s.box((0, -0.1, 0), (7, 0.1, 7), "floor")
    s.box((-1.6, 0.7, 0.3), (0.7, 0.7, 0.7), "red", rot("y", 28), bev=0.05)
    ball(s, (0.4, 0.9, 0.2), 0.9, "blue", 40)
    s.lathe([(0.5, 0), (0.42, 0.2), (0.3, 1.6), (0.45, 1.9), (0, 1.9)], (2.2, 0, -0.2), "stone", 32)
    ball(s, (2.2, 2.25, -0.2), 0.32, "lamp", 24)
    E, _ = sky((0.9, 0.75, 0.6), (0.2, 0.4, 0.85), (0.5, 0.6, 0.5), cloud=0.6)
    return dict(cam=(0.6, 2.4, 7.5), tgt=(0.2, 0.9, 0), fov=36, env=E, sun=(0.6, 0.7, 0.5), sunc=(4.5, 3.8, 3.0), sunr=0.02)
