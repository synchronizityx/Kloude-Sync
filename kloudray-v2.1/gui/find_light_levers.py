#!/usr/bin/env python3
"""Works out which sliders need the scene lit again and which only redraw, and writes gui/light_levers.json.
Run it after adding or changing a style. Sliders it has never seen are shown as slow, which is the safe guess.

It hands each style the same scene twice, once with a slider moved, and looks at whether the renderer's input changed."""
import copy, hashlib, json, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from kloudray2 import engine
from kloudray2.kit.scene import Scene

TRY = ("t00_test_shapes", "r04_forest_escalator", "p06_umbrella_street")  # plain shapes, then leaves, glass and fog, then rain and lamps


def main():
    built = []
    for n in TRY:
        s = Scene()
        if n == TRY[0]:  # so sliders about metal have something to act on
            s.mat("tried_metal", (0.6, 0.5, 0.3), metal=1, rough=0.3)
            s.box((0, 0.5, 2), (0.2, 0.2, 0.2), "tried_metal")
        built.append((s, engine.load_scene(os.path.join(ROOT, "scenes", n + ".py")).build(s)))

    def mark(st, v, i, tmp):
        s, shot = copy.deepcopy(built[i])
        shot = st.prepare(s, dict(shot), v)
        tex = shot.pop("textures", ())
        w, h, spp = st.size(v, "draft")
        s.write(tmp, w, h, spp, seed=1, textures=tex, **{k: q for k, q in shot.items() if k not in engine.NOTES})
        return hashlib.sha1(open(tmp, "rb").read()).hexdigest()

    res = {}
    with tempfile.TemporaryDirectory() as d:
        tmp = os.path.join(d, "x.scn")
        for n, st in engine.styles().items():
            if n == "none":
                continue
            base, found = st.values(), set()
            for i in range(1 if n.startswith("clay") else len(TRY)):  # clay re-cuts every shape, and one scene already shows all its sliders
                was = mark(st, base, i, tmp)
                for k, l in st.levers.items():
                    if k in found:
                        continue
                    for v in [not l.default] if isinstance(l.default, bool) else l.choices or [l.lo, l.hi]:
                        if v != base[k] and mark(st, {**base, k: v}, i, tmp) != was:
                            found.add(k)
                            break
            res[n] = [k for k in st.levers if k in found]
            print(f"{n}: {', '.join(res[n]) or 'none'}", flush=True)
    json.dump(res, open(os.path.join(HERE, "light_levers.json"), "w"), indent=1)


main()
