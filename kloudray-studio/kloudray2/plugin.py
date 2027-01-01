"""What a style plugin and a filter look like, and how they are found.

Drop a .py file in plugins/ or filters/ with one Plugin or Filter subclass in it and it shows up by itself.
Files whose name starts with an underscore are skipped."""

import importlib, pkgutil
import numpy as np


class Lever:
    """One adjustable setting: a number with limits, a choice from a list, or on/off."""

    def __init__(s, default, lo=None, hi=None, help="", choices=None):
        s.default, s.lo, s.hi, s.help, s.choices = default, lo, hi, help, choices

    def read(s, name, raw):
        if isinstance(s.default, bool):
            if str(raw).lower() in ("1", "true", "yes", "on"):
                return True
            if str(raw).lower() in ("0", "false", "no", "off"):
                return False
            raise SystemExit(f"{name}: use on or off, not '{raw}'")
        if s.choices:
            if str(raw) not in s.choices:
                raise SystemExit(f"{name}: '{raw}' is not one of {', '.join(s.choices)}")
            return str(raw)
        try:
            v = type(s.default)(float(raw))
        except ValueError:
            raise SystemExit(f"{name}: '{raw}' is not a number")
        if not s.lo <= v <= s.hi:
            raise SystemExit(f"{name}: {raw} is outside {s.lo} to {s.hi}")
        return v

    def range(s):
        return "on / off" if isinstance(s.default, bool) else " / ".join(s.choices) if s.choices else f"{s.lo} to {s.hi}"


class _Part:
    name = title = about = ""
    levers = {}  # name -> Lever
    presets = {}  # name -> {lever: value}
    default = None  # preset used when none is asked for

    def values(s, preset=None, changes=()):
        """Lever defaults, then the preset, then single changes. Unknown names stop with a clear message."""
        v = {k: l.default for k, l in s.levers.items()}
        preset = preset or s.default
        if preset:
            if preset not in s.presets:
                raise SystemExit(f"{s.name} has no preset '{preset}'. It has: {', '.join(s.presets) or 'none'}")
            v.update(s.presets[preset])
        for k, raw in dict(changes).items():
            if k not in s.levers:
                raise SystemExit(f"{s.name} has no lever '{k}'. It has: {', '.join(s.levers)}")
            v[k] = s.levers[k].read(f"{s.name}.{k}", raw)
        return v


class Plugin(_Part):
    """An art style. The engine calls size(), then prepare(), renders, then calls develop()."""

    def size(s, v, quality):
        """(width, height, samples per pixel) to render at. quality is draft, good or best."""
        return {"draft": (960, 540, 12), "good": (1920, 1080, 48), "best": (2560, 1440, 96)}[quality]

    def prepare(s, scene, shot, v):
        """Change materials, lights or camera before rendering. shot is the dict the scene returned."""
        return shot

    def develop(s, f, v):
        """Turn a Frame into the finished picture: float RGB, 0 to 1, any size (the engine fits it to the output)."""
        raise NotImplementedError


class Filter(_Part):
    """A change on top of any finished style. Filters run in the order they are given."""

    spreads = False  # True: colour moves to neighbouring pixels (glow, blocks), which cut-out pictures need to know

    def apply(s, img, f, v):
        """img: finished float RGB picture, 0 to 1. f: the Frame it came from (depth, shapes, ...)."""
        raise NotImplementedError


class Frame:
    """Everything the renderer hands to a style. All arrays are H x W (x 3), in metres where that applies."""

    def __init__(s, raw, scene, shot, seed=0):
        h = np.frombuffer(raw, np.int32, 4)
        if h[0] != 0x3252444B:
            raise SystemExit("not a Kloudray V2.2 render")
        s.w, s.h = int(h[1]), int(h[2])
        n = s.w * s.h
        a = np.frombuffer(raw, np.float32, offset=16)
        k = [0]

        def take(c):
            q = a[k[0] * n : (k[0] + c) * n]
            k[0] += c
            return q.reshape((s.h, s.w, 3) if c == 3 else (s.h, s.w)).copy()

        s.color = take(3)  # finished light, HDR
        s.depth = take(1)  # distance from the camera, 0 = sky
        s.normal = take(3)  # which way the surface faces
        s.base = take(3)  # paint colour without light
        s.mat = take(1).astype(np.int32)  # material number, -1 = sky
        s.obj = take(1).astype(np.int32)  # part number, -1 = sky
        s.sun = take(1)  # direct sun, 0 = in shadow
        s.open = take(1)  # 1 = open, 0 = tucked in a corner
        s.glow = np.array([max(m[6:9]) > 0 for m in scene.m] + [False])[s.mat]  # lights and screens
        s.names = {v: k for k, v in scene.names.items()}
        s.shot, s.seed, s.scene = shot, seed, scene


def find(kind):
    """{name: instance} for every plugin or filter in its folder."""
    pkg = importlib.import_module(f".{'plugins' if kind is Plugin else 'filters'}", __package__)
    out = {}
    for m in sorted(x.name for x in pkgutil.iter_modules(pkg.__path__) if not x.name.startswith("_")):
        mod = importlib.import_module(f"{pkg.__name__}.{m}")
        for c in vars(mod).values():
            if isinstance(c, type) and issubclass(c, kind) and c is not kind and c.__module__ == mod.__name__:
                out[c.name] = c()
    return out
