#!/usr/bin/env python3
"""Self-test. Checks that V1, V2, V2.1 and V2.2 are unchanged, that every plugin, preset and filter loads, and that small renders work.
python3 tools/check.py [--fast]    (--fast skips the renders)"""
import glob, hashlib, os, sys, tempfile
import numpy as np, cv2

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
bad = 0


def say(ok, what):
    global bad
    bad += not ok
    print(("ok    " if ok else "FAIL  ") + what)


v1 = os.path.join(HERE, "..", "kloudray")
if os.path.isdir(v1):
    rows = [l.split(maxsplit=1) for l in open(os.path.join(HERE, "tools", "v1.sha256"))]
    diff = [p.strip() for h, p in rows if not os.path.exists(os.path.join(v1, p.strip())) or hashlib.sha256(open(os.path.join(v1, p.strip()), "rb").read()).hexdigest() != h]
    say(not diff, f"V1 unchanged ({len(rows)} files)" + (f": {diff}" if diff else ""))
else:
    print("skip  V1 folder not here (this is a V2.22-only copy)")
v2 = os.path.join(HERE, "..", "kloudray-v2")
if os.path.isdir(v2):
    rows = [l.split(maxsplit=1) for l in open(os.path.join(HERE, "tools", "v2.sha256"))]
    diff = [p.strip() for h, p in rows if not os.path.exists(os.path.join(v2, p.strip())) or hashlib.sha256(open(os.path.join(v2, p.strip()), "rb").read()).hexdigest() != h]
    say(not diff, f"V2 unchanged ({len(rows)} files)" + (f": {diff}" if diff else ""))
else:
    print("skip  V2 folder not here")
v21 = os.path.join(HERE, "..", "kloudray-v2.1")
if os.path.isdir(v21):
    rows = [l.split(maxsplit=1) for l in open(os.path.join(HERE, "tools", "v2.1.sha256"))]
    diff = [p.strip() for h, p in rows if not os.path.exists(os.path.join(v21, p.strip())) or hashlib.sha256(open(os.path.join(v21, p.strip()), "rb").read()).hexdigest() != h]
    say(not diff, f"V2.1 unchanged ({len(rows)} files)" + (f": {diff}" if diff else ""))
else:
    print("skip  V2.1 folder not here")
v22 = os.path.join(HERE, "..", "kloudray-v2.2")
if os.path.isdir(v22):
    rows = [l.split(maxsplit=1) for l in open(os.path.join(HERE, "tools", "v2.2.sha256"))]
    diff = [p.strip() for h, p in rows if not os.path.exists(os.path.join(v22, p.strip())) or hashlib.sha256(open(os.path.join(v22, p.strip()), "rb").read()).hexdigest() != h]
    say(not diff, f"V2.2 unchanged ({len(rows)} files)" + (f": {diff}" if diff else ""))
else:
    print("skip  V2.2 folder not here")

from kloudray2 import engine
from kloudray2.plugin import Filter, Lever

words = open(os.path.join(HERE, "docs", "COMMANDS.md")).read()
for n, p in engine.styles().items():
    miss = [k for k in p.levers if f"`{k}" not in words] + [k for k in p.presets if f"--preset {k}`" not in words]
    say(not miss, f"{n}: every lever and preset is in docs/COMMANDS.md" + (f", missing {miss}" if miss else ""))

for kind, group in (("style", engine.styles()), ("filter", engine.filters())):
    for n, p in group.items():
        for q in [None, *p.presets]:
            v = p.values(q)
            for k, l in p.levers.items():
                l.read(k, v[k])
        say(True, f"{kind} {n}: {len(p.presets)} presets, {len(p.levers)} levers, all in range")

for f in sorted(glob.glob(os.path.join(HERE, "scenes", "*.py"))):
    say(hasattr(engine.load_scene(f), "build"), "scene loads: " + os.path.basename(f))
for f in sorted(glob.glob(os.path.join(HERE, "scenes", "showcase", "[a-z][0-9]_*.py"))):
    m = engine.load_scene(f)
    say(hasattr(m, "build") and m.LOOK["style"] in engine.styles(), "showcase scene loads: " + os.path.basename(f))


class Flip(Filter):  # a throwaway filter, only to prove the slot works
    name = "flip"
    levers = {"on": Lever(True, help="")}

    def apply(s, img, f, v):
        return img[:, ::-1] if v["on"] else img


if "--fast" not in sys.argv:
    t00 = os.path.join(HERE, "scenes", "t00_test_shapes.py")
    with tempfile.TemporaryDirectory() as d:
        for n, p in engine.styles().items():
            a, b = d + "/a.png", d + "/b.png"
            engine.make(t00, {"style": n}, "draft", a)
            engine.make(t00, {"style": n}, "draft", b)
            A, B = cv2.imread(a), cv2.imread(b)
            say(A.shape == (1440, 2560, 3) and A.std() > 10, f"{n}: renders a real picture")
            say(np.array_equal(A, B), f"{n}: same settings give the same picture")
        F = engine.filters
        engine.filters = lambda: {**F(), "flip": Flip()}
        engine.make(t00, {"style": "none", "filters": [{"name": "flip"}, {"name": "flip"}, {"name": "flip"}]}, "draft", b)
        engine.make(t00, {"style": "none"}, "draft", a)
        say(np.array_equal(cv2.imread(a)[:, ::-1], cv2.imread(b)), "filter chain: runs in order on top of a style")
print("\nALL GOOD" if not bad else f"\n{bad} PROBLEM(S)")
sys.exit(bool(bad))
