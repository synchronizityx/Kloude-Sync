"""Loads a scene file, renders it, runs the style plugin and the filter chain, saves the picture."""

import copy, hashlib, importlib.util, os, subprocess, sys, time
import numpy as np, cv2
from .plugin import Plugin, Filter, Frame, find
from .kit.scene import Scene
from .look import tone, glow

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.abspath(os.environ.get("KLOUDRAY2_WORK", os.path.join(ROOT, "build")))
OUT = (2560, 1440)
NOTES = ("focus_on", "mood")  # scene hints that only the styles read
report = None  # the look desk sets this to a function(stage, part) to follow along
running = None  # the renderer process while it works, so the look desk can stop it


def step(stage, part=0.0):
    if report:
        report(stage, part)


def renderer():
    """The one built on this computer if there is one, otherwise the ready-made Windows version."""
    nt = os.name == "nt"
    exe = os.path.join(ROOT, "build", "render2" + (".exe" if nt else ""))
    if os.path.exists(exe):
        return exe
    if nt:
        try:
            from numpy._core._multiarray_umath import __cpu_features__ as cpu
        except ImportError:
            cpu = {}
        for name in ("render2-avx2.exe",) * bool(cpu.get("AVX2") and cpu.get("FMA3")) + ("render2.exe",):
            if os.path.exists(os.path.join(ROOT, "bin", "windows", name)):
                return os.path.join(ROOT, "bin", "windows", name)
    raise SystemExit("The renderer is not built yet. Run build.sh in the kloudray-v2.1 folder first.")


class Plain(Plugin):
    """Built in, for checking a scene: the clean 3D render with no style."""

    name, title, about = "none", "No style", "The plain 3D render, for checking a scene."

    def develop(s, f, v):
        return tone(glow(f.color))


def styles():
    return {"none": Plain(), **find(Plugin)}


def filters():
    return find(Filter)


def load_scene(path):
    spec = importlib.util.spec_from_file_location("scene_file", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    if not hasattr(m, "build"):
        raise SystemExit(f"{path} has no build(s) function")
    return m


def render(scene, shot, name, w, h, spp, textures=(), seed=1):
    """Path-trace, or reuse the saved light if nothing that matters has changed."""
    global running
    exe = renderer()
    os.makedirs(os.path.join(WORK, "cache"), exist_ok=True)
    scn = os.path.join(WORK, "cache", name + ".scn")
    scene.write(scn, w, h, spp, seed=seed, textures=textures, **{k: q for k, q in shot.items() if k not in NOTES})
    raw = os.path.join(WORK, "cache", f"{name}-{hashlib.sha1(open(scn, 'rb').read() + open(exe, 'rb').read()).hexdigest()[:12]}.raw")
    if not os.path.exists(raw):
        t = time.time()
        step("light")
        running = subprocess.Popen([exe, scn, raw + ".part"], stdin=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), env={**os.environ, "KLOUDRAY_PROGRESS": "1" if report else ""})
        for line in running.stderr:
            if line.startswith("progress "):
                step("light", float(line.split()[1]))
            else:
                sys.stderr.write(line)
        code, running = running.wait(), None
        if code:
            raise SystemExit(f"The renderer stopped with code {code}.")
        os.replace(raw + ".part", raw)
        print(f"  light: {time.time() - t:.0f}s")
    else:
        print("  light: reused")
        os.utime(raw)
        step("reused")
    os.remove(scn)
    return Frame(open(raw, "rb").read(), scene, shot, seed)


def fit(img, pixels=False):
    h, w = img.shape[:2]
    if (w, h) == OUT:
        return img
    if pixels:  # keep hard square pixels: whole-number zoom, then centre
        k = min(OUT[0] // w, OUT[1] // h)
        img = np.repeat(np.repeat(img, k, 0), k, 1)
        o = np.zeros((OUT[1], OUT[0], 3), np.float32)
        y, x = (OUT[1] - img.shape[0]) // 2, (OUT[0] - img.shape[1]) // 2
        o[y : y + img.shape[0], x : x + img.shape[1]] = img
        return o
    return cv2.resize(img, OUT, interpolation=cv2.INTER_AREA if w > OUT[0] else cv2.INTER_CUBIC)


def make(path, look, quality="good", out=None, seed=1, spp=None):
    """look = {"style", "preset", "levers": {}, "filters": [{"name", "preset", "levers"}]}"""
    S, F = styles(), filters()
    if look["style"] not in S:
        raise SystemExit(f"no style '{look['style']}'. There is: {', '.join(S)}")
    st = S[look["style"]]
    v = st.values(look.get("preset"), look.get("levers", {}))
    chain = []
    for q in look.get("filters", []):
        if q["name"] not in F:
            raise SystemExit(f"no filter '{q['name']}'. There is: {', '.join(F) or 'none yet'}")
        chain.append((F[q["name"]], F[q["name"]].values(q.get("preset"), q.get("levers", {}))))
    t0 = time.time()
    step("scene")
    m = load_scene(path)
    name = os.path.splitext(os.path.basename(path))[0]
    s = Scene()
    shot = m.build(s)
    shot = st.prepare(s, dict(shot), v)
    tex = shot.pop("textures", ())
    w, h, n = st.size(v, quality)
    spp = spp or n
    print(f"{name}: {st.title}, {quality}, {w}x{h}, {spp} samples")
    f = render(s, shot, name, w, h, spp, tex, seed)
    step("style")
    img = np.clip(fit(np.clip(st.develop(f, v), 0, 1).astype(np.float32), getattr(st, "pixels", False)), 0, 1)
    for flt, fv in chain:
        img = np.clip(flt.apply(img, f, fv), 0, 1).astype(np.float32)
    out = out or os.path.join(WORK, f"{name}-{st.name}-{look.get('preset') or st.default or 'plain'}.png")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    cv2.imwrite(out, (img[..., ::-1] * 255 + 0.5).astype(np.uint8))
    print(f"  wrote {out} ({time.time() - t0:.0f}s total)")
    return out
