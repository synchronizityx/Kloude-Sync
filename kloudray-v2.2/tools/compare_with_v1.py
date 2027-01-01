#!/usr/bin/env python3
"""How close is Claymation Basic to the real V1? Takes a scene file that V1 wrote, renders it with the V2.1 renderer and
the clay-basic finish, and compares with V1's own picture.
python3 tools/compare_with_v1.py file.scn v1_picture.png scale spp [bright glow contrast color edges grain]"""
import os, struct, subprocess, sys
import numpy as np, cv2

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from kloudray2.plugins.clay_basic import ClayBasic
from kloudray2.plugin import Frame

scn, png, scale, spp = sys.argv[1:5]
b = open(scn, "rb").read()
W, H, _, depth, nt, nm, eW, eH = struct.unpack("<8i", b[:32])
head = 32 + 4 * (12 + 7 + 7 + 12) + 20 + 28 + 4
p = head
m = np.frombuffer(b, np.float32, nm * 17, p).reshape(nm, 17)
p += nm * 68
t = np.frombuffer(b, np.float32, nt * 18, p).reshape(nt, 18)
p += nt * 72
rest = b[p:]
out = b[:head] + struct.pack("<fiif6f", 0, 0, 0, 1, *[0] * 6) + np.hstack([m, np.tile(np.float32([0, 2, 1, 0, 0, 0, 0, 0]), (nm, 1))]).astype(np.float32).tobytes()
out += np.hstack([t, t[:, :9]]).tobytes() + rest[: nt * 4] + np.arange(nt, dtype=np.int32).tobytes() + rest[nt * 4 :]
open("/tmp/v1as21.scn", "wb").write(out)
subprocess.run([os.path.join(HERE, "build", "render2"), "/tmp/v1as21.scn", "/tmp/v1as21.raw", scale, spp], check=True)


class S:
    m = [list(q) for q in m]
    names = {}


f = Frame(open("/tmp/v1as21.raw", "rb").read(), S, {})
c = ClayBasic()
look = dict(zip(("bright", "glow", "contrast", "color", "edges", "grain"), sys.argv[5:]))
a = (c.develop(f, c.values(None, look))[..., ::-1] * 255 + 0.5).astype(np.uint8).astype(int)
v = cv2.imread(png).astype(int)
d = abs(a - v)
print(f"size {a.shape[1]}x{a.shape[0]}  identical {(d.max(-1) == 0).mean():.3%}  average difference {d.mean():.4f} of 255  largest {d.max()}")
