"""PLAY IT: turns whatever is in a project into a small playable platform level, as one web page that runs anywhere.
It uses the current version of every asset, so a new style or filter shows up in the game at once."""

import base64, json, os
import cv2
import numpy as np
from ..factory.project import Problem, load, read

HERE = os.path.dirname(os.path.abspath(__file__))
M = 128  # the game's pixels for one metre


def web(im, k=1.0):
    if abs(k - 1) > 0.01:
        im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    a = (np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)
    a = cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA if a.shape[2] == 4 else cv2.COLOR_RGB2BGR)
    return "data:image/webp;base64," + base64.b64encode(cv2.imencode(".webp", a, [cv2.IMWRITE_WEBP_QUALITY, 88])[1].tobytes()).decode()


def sprite(p, a):
    m = read(p.path(a["meta"]))
    im = load(p.path(a["folder"], m.get("sheet") or m["frames"][0]))
    w, h = m["frame_size"]
    f = im[:h, :w, 3] > 0.3  # the solid part of the first picture, in metres around the pivot: what you can bump into
    y, x = np.where(f) if f.any() else (np.array([0, h]), np.array([0, w]))
    u, (px, py) = m["pixels_per_metre"], m["pivot"]
    flat = any(m.get(k) in ("pixel16", "blocks", "dots") for k in ("style", "filter")) or m.get("pixel_art")
    d = dict(src=web(im), w=w, h=h, n=m.get("frame_count", 1), cols=m.get("columns", 1), fps=m.get("fps") or 0, loop=bool(m.get("loop")), pivot=[px, py], u=u, box=[round(float(v), 3) for v in ((x.min() - px) / u, (py - y.max() - 1) / u, (x.max() + 1 - px) / u, (py - y.min()) / u)], crisp=bool(flat))
    if "about" in m.get("note", ""):
        d["step"] = float(m["note"].split("about ")[1].split(" ")[0])
    if "nine_patch_margin" in m:
        d["edge"] = m["nine_patch_margin"]
    return d


def build(p):
    now = p.current()
    cast, world = {}, dict(stages=[], tiles={}, objects={}, items={}, effects={}, menus={}, font=None)
    for a in now:
        m = None
        if a["kind"] == "animation":
            m = read(p.path(a["meta"]))
            cast.setdefault(m["character"], {})[m["animation"]] = sprite(p, a)
        elif a["kind"] in ("object", "item", "effect", "menu"):
            world[a["kind"] + "s"][a["id"].split("/")[1]] = sprite(p, a)
        elif a["kind"] == "scene":
            m = read(p.path(a["meta"]))
            world["stages"].append(dict(title=m["title"], place=m["place"], order=m["stage"], ground=m["ground_line"], tall=m["canvas"][1] / m["pixels_per_metre"], wide=m["canvas"][0] / m["pixels_per_metre"], layers=[dict(src=web(load(p.path(a["folder"], l["file"])), 1440 / m["canvas"][0]), speed=l["scroll_speed"], front=l["in_front_of_player"]) for l in m["layers"]]))
        elif a["kind"] == "tiles":
            m = read(p.path(a["meta"]))
            world["tiles"][a["id"].split("/")[1]] = dict(src=web(load(p.path(a["folder"], m["sheet"]))), size=m["tile_size"], at={k: v["cell"] for k, v in m["tiles"].items()})
        elif a["kind"] == "font":
            m = read(p.path(a["meta"]))
            world["font"] = dict(src=web(load(p.path(a["folder"], m["sheet"]))), line=m["line_height"], chars={c["char"]: [c[k] for k in ("x", "y", "width", "height", "xoffset", "yoffset", "xadvance")] for c in m["characters"]})
    people, beasts = [], []
    for c in p.d["characters"]:
        q = p.who(c)
        if c in cast:
            (beasts if q.get("recipe") else people).append(dict(name=q["name"], flies=bool((q.get("recipe") or {}).get("flies")), moves=cast[c]))
    people.sort(key=lambda c: -sum(k in c["moves"] for k in ("run", "walk", "jump", "idle")))  # the one who can do most is you
    if not people and beasts:
        people = [beasts.pop(0)]
    if not people or not world["stages"]:
        raise Problem("To play, a game needs somebody with a move and a place. Try: a girl named Pip who can run and jump, in a cave.")
    world["stages"].sort(key=lambda s: (s["order"], s["title"]))
    data = json.dumps(dict(name=p.d["name"], you=people[0], friends=people[1:4], beasts=beasts[:8], **world), separators=(",", ":")).replace("<", "\\u003c")
    return open(os.path.join(HERE, "play.html"), encoding="utf-8").read().replace("/*GAME*/null", data)
