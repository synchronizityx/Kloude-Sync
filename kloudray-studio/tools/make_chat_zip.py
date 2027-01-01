#!/usr/bin/env python3
"""Packs Kloudray for use inside a Claude chat.   python3 tools/make_chat_zip.py out-folder"""
import json, os, sys, zipfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEEP = {"milo-idle", "milo-walk", "milo-run", "milo-jump", "milo-fall", "milo-land", "flit-idle", "flit-move", "gloop-idle", "gloop-move", "tock-idle", "ember-idle", "bolete-idle", "bolete-move", "object/chest", "object/door", "item/coin", "item/gem", "tiles/forest"}
top, out = "Kloudray-for-Claude", os.path.join(sys.argv[1], "Kloudray-for-Claude.zip")
at = lambda *p: os.path.join(HERE, *p)
n = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:

    def add(f, to, run=False):
        global n
        i = zipfile.ZipInfo(f"{top}/{to}", (2027, 1, 1, 0, 0, 0))
        i.create_system, i.external_attr, i.compress_type = 3, (0o100755 if run else 0o100644) << 16, zipfile.ZIP_DEFLATED
        z.writestr(i, f if isinstance(f, bytes) else open(f, "rb").read())
        n += 1

    def tree(d, to, ok=lambda f: True):
        for a, ds, fs in os.walk(d):
            ds[:] = sorted(x for x in ds if x != "__pycache__")
            for f in sorted(fs):
                r = os.path.relpath(os.path.join(a, f), d).replace(os.sep, "/")
                if ok(r) and not f.endswith((".pyc", ".lock")):
                    add(os.path.join(a, f), f"{to}/{r}", to == "bin/linux")

    for f in ("READ-ME-FIRST-CLAUDE.md", "HOW-TO-USE.txt", "kloudray.py"):
        add(at("chat", f), f, f.endswith(".py"))
    tree(at("kloudray2"), "kloudray2")
    tree(at("bin", "linux"), "bin/linux")
    tree(at("src"), "src")
    tree(at("godot"), "godot")
    milo = at("game-assets", "milo-s-adventure")
    d = json.load(open(os.path.join(milo, "project.json"), encoding="utf-8"))
    d["assets"] = [a for a in d["assets"] if a["current"] and a["id"] in KEEP]
    assert len(d["assets"]) == len(KEEP)
    good = [a["folder"] + "/" for a in d["assets"]]
    add(json.dumps(d, indent=1).encode(), "games/milo-s-adventure/project.json")
    for c in d["characters"]:  # only the moves that are really in here
        q = json.load(open(os.path.join(milo, "characters", c, "character.json"), encoding="utf-8"))
        q["animations"] = [m for m in q["animations"] if f"{c}-{m}" in KEEP]
        add(json.dumps(q, indent=1).encode(), f"games/milo-s-adventure/characters/{c}/character.json")
    tree(milo, "games/milo-s-adventure", lambda r: r != "project.json" and not r.endswith("/character.json") and (any(r.startswith(g) for g in good) or r.startswith("characters/") and r.count("/") == 2))
    add(b"milo-s-adventure", "games/current.txt")
    if len(sys.argv) > 2:
        add(sys.argv[2], "Milos-Adventure-playable.html")
print(f"{out}: {n} files, {os.path.getsize(out) / 1e6:.1f} MB")
