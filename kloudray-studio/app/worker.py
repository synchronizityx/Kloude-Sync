"""Makes what the app asks for, one job after another, and reports as it goes. It runs as its own process so the window
never freezes. When its line to the app closes it stops at once."""

import json, os, queue, socket, sys, threading, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from kloudray2.factory.project import Problem, Project, grid, load, read, save
from kloudray2.studio import restyle

for f in (sys.stdout, sys.stderr):
    f and hasattr(f, "reconfigure") and f.reconfigure(errors="replace")
port, word = os.environ.pop("KLOUDRAY_DESK").split()
line = socket.create_connection(("127.0.0.1", int(port)))
desk = line.makefile("rw", encoding="utf-8", newline="\n")


def tell(**m):
    desk.write(json.dumps(m) + "\n")
    desk.flush()


desk.write(word + "\n")
desk.flush()
jobs = queue.Queue()


def listen():
    try:
        for q in line.makefile("r", encoding="utf-8"):
            jobs.put(json.loads(q))
    except OSError:
        pass
    os._exit(0)


def label(j):
    k = j["do"]
    if k == "move":
        return f"{j['name']}: {j['move']}"
    if k in ("character", "sculpt"):
        return ("Sculpting " if k == "sculpt" else "Meeting ") + j["name"]
    if k == "gear":
        return f"{j['name']}'s gear"
    return {"scene": f"{j.get('place', '')} stage {j.get('stage', 0) + 1}", "tiles": f"{j.get('place', '')} tiles", "export": "The game pack", "font": "Clay letters", "atlas": "Item sheet"}.get(k) or str(j.get("what", "")).replace("_", " ").capitalize()


def make(p, j, quality):
    k = j["do"]
    if k == "character":
        return "person", p.create(j["name"], j.get("described", ""), **j["design"])["id"]
    if k == "sculpt":
        if j["recipe"]["kind"] == "creature":
            return "person", p.sculpt(j["recipe"], j.get("described", ""))["id"]
        m = p.sculpt_thing(j["recipe"], quality)
        return "asset", f"{m['type']}/{m['asset']}"
    if k in ("move", "gear"):
        c = p.who(j["name"])
        if not c:
            raise Problem(f"I don't know {j['name']}.")
        if k == "gear":
            return "person", p.equip(c, j.get("add", ()), j.get("drop", ()))["id"]
        p.animate(c, j["move"], quality)
        return "asset", f"{c['id']}-{j['move']}"
    if k == "scene":
        return "asset", "scene/" + p.scene(j["place"], j["stage"], quality, time_of_day=j.get("time"))["asset"]
    if k == "tiles":
        p.tiles(j["place"], quality)
        return "asset", f"tiles/{j['place']}"
    if k == "export":
        return "pack", f"Game pack saved: {p.export()}.zip"
    if k == "font":
        p.font(quality)
        return "asset", "font/clay-letters"
    if k == "atlas":
        cur = {a["id"]: a for a in p.current()}
        p.atlas([read(p.path(cur["item/" + i]["meta"])) for i in j["items"] if "item/" + i in cur], "inventory")
        return "asset", "atlas/inventory"
    return "asset", f"{k}/{p.thing(k, j['what'], quality)['asset']}"


def try_out(p, q):
    """A picture of an asset in another style or filter, saved nowhere but in the temporary folder."""
    a = p.find(q["id"])
    m = read(p.path(a["meta"]))
    n = m.get("frame_count", 1)
    out = {}
    if a["kind"] == "scene":
        from kloudray2.factory import stage
        from kloudray2.factory.project import STAGE

        if q.get("style"):
            w, h = 960, 540
            L = stage.render(m["place"], m["stage"] - 1, w, h, p.d["seed"], STAGE, STAGE.values("stage"), 1, None, q["style"])
            L = [L[l["name"]] for l in m["layers"]]
        else:
            src = p.find(q["id"], m.get("plain", a["version"]))
            import cv2

            L = [cv2.resize(load(p.path(src["folder"], l["file"])), (960, 540), interpolation=cv2.INTER_AREA) for l in m["layers"]]
        if q.get("filter"):
            L = [restyle.finish(x, q["filter"], q["amount"], True) for x in L]
        im = stage.stack(dict(zip([l["name"] for l in m["layers"]], L)))
    else:
        if q.get("style"):
            quick = q["style"] in restyle.SPRITE_LOOKS
            pics = p.sketch(q["id"], q["style"], "draft", None if quick else [min(1, n - 1)])
        else:
            src = p.find(q["id"], m.get("plain", a["version"]))
            pics = [load(p.path(src["folder"], f)) for f in p.files(a, m)]
        if q.get("filter"):
            pics = [restyle.finish(x, q["filter"], q["amount"]) for x in pics]
        if "frame_size" in m and a["kind"] != "atlas":
            im, c, r = grid(pics)
            out = dict(columns=c, rows=r, frame_count=len(pics), frame_size=m["frame_size"])
        else:
            im = pics[0] if len({x.shape for x in pics}) > 1 or len(pics) == 1 else grid(pics, 5)[0]
    save(q["to"], im)
    return out


def group(p, q):
    """Which assets "save" is for."""
    if q["scope"] == "person":
        who = read(p.path(p.find(q["id"])["meta"])).get("character")
        return [a["id"] for a in p.current() if a["kind"] == "animation" and a["id"].startswith(who + "-")], who
    if q["scope"] == "all":
        return [a["id"] for a in p.current() if a["kind"] not in ("font", "atlas") or not q.get("style")], None
    return [q["id"]], None


def run(q):
    p = Project(q["project"])
    if q["ask"] == "make":
        J = q["jobs"]
        for i, j in enumerate(J):
            tell(say=label(j), pct=round(100 * i / len(J)), step=f"{i + 1} of {len(J)}")
            try:
                kind, id = make(p, j, q["quality"])
                tell(made=id, kind=kind)
            except SystemExit as e:
                tell(trouble=str(e))
            p = Project(q["project"])
        return tell(done=True)
    if q["ask"] == "try":
        tell(say="Trying it on", pct=30, step="")
        return tell(done=True, **{"try": try_out(p, q)})
    if q["ask"] == "apply":
        ids, who = group(p, q)
        style, flt = q.get("style"), q.get("filter")
        todo = [i for i in ids if not (style and (p.find(i)["kind"] in ("tiles", "atlas", "font") or (p.find(i)["kind"] == "scene") != q["stage"]))]
        for i, id in enumerate(todo):
            say = lambda k, n: tell(say=f"{id.split('/')[-1]}, picture {k + 1} of {n}", pct=round(100 * (i + k / n) / len(todo)), step=f"{i + 1} of {len(todo)}")
            say(0, 1)
            try:
                p.apply(id, style, flt, q["amount"], "draft", say)
                tell(made=id, kind="asset")
            except SystemExit as e:
                tell(trouble=str(e))
        if who:  # new moves for this character will come out the same way
            c = p.who(who)
            c["finish"] = {k: v for k, v in dict(style=style or (c.get("finish") or {}).get("style"), filter=flt, amount=q["amount"]).items() if v is not None}
            from kloudray2.factory.project import write

            write(p.path("characters", who, "character.json"), c)
        return tell(done=True)
    if q["ask"] == "export":
        tell(say="Packing the game assets", pct=50, step="")
        return tell(done=True, file=p.export() + ".zip")


threading.Thread(target=listen, daemon=True).start()
while True:
    try:
        q = jobs.get()
        run(q)
    except KeyboardInterrupt:
        os._exit(0)
    except SystemExit as e:
        tell(error=str(e) or "It stopped early.")
    except Exception as e:
        traceback.print_exc()
        tell(error=f"Something went wrong: {type(e).__name__}: {e}")
