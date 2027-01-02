"""Copy this to plugins/my_style.py, rename things, and it appears in `render.py --list`."""

import numpy as np
from ..look import tone
from ..plugin import Plugin, Lever


class MyStyle(Plugin):
    name = "mystyle"
    title = "My Style"
    about = "One sentence saying what it looks like."
    levers = {"strength": Lever(0.5, 0, 1, "What this lever does, in plain words")}
    presets = {"normal": {}, "strong": {"strength": 1.0}}
    default = "normal"

    def develop(self, f, v):
        img = tone(f.color)  # light -> screen colours, 0 to 1
        grey = img.mean(-1, keepdims=True)
        return img * (1 - v["strength"]) + grey * v["strength"]
