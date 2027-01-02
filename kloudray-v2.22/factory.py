#!/usr/bin/env python3
"""KLOUDRAY V2.22 ASSET FACTORY: characters, objects and stages for games.

Say it in plain English:
  python3 factory.py new "Milo's Adventure"
  python3 factory.py "Create a little explorer named Milo who can run and jump, with a red jacket and oversized boots"
  python3 factory.py "Make Milo perform a backflip"
  python3 factory.py "A three stage forest with some coins, a door and a treasure chest" --quality draft

Or ask for exactly one thing:
  new NAME [--theme storybook] [--look storybook]    open NAME    projects    list    export
  character NAME key=value ...      move NAME MOVE ...      gear NAME THING ... (or -THING to remove)      check NAME
  object|item|effect|menu WHAT ...  scene PLACE [STAGE 1-3]  tiles PLACE  font  again ASSET  words (everything it can make)

--project NAME   another project than the last one      --quality draft|standard|high (default standard)
--size 1280x720  for scenes                            --plan  only say what it would make"""
import argparse, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kloudray2.factory import hero, menus, stage, things, words
from kloudray2.factory.project import Project, Problem, read


def say(*a):
    print(*a, flush=True)


def do(p, j, o):
    k = j["do"]
    if k == "character":
        c = p.create(j["name"], j.get("described", ""), **j["design"])
        say(f"  {c['name']} exists now. I chose: {', '.join(f'{q} {c["design"][q]}' for q in c['chosen_for_you'] if q in ('skin', 'hair', 'hair_color', 'top', 'top_color', 'legs_color', 'boots_color', 'badge')) or 'nothing'}")
        return
    if k in ("move", "gear"):
        c = p.who(j["name"])
        if not c:
            raise Problem(f"I don't know anyone called {j['name']} in this project. Known: {', '.join(p.d['characters']) or 'nobody yet'}")
        if k == "gear":
            c = p.equip(c, j.get("add", ()), j.get("drop", ()))
            return say(f"  {c['name']} now has: {', '.join(c['gear']) or 'no gear'} (revision {c['revision']})")
        m = p.animate(c, j["move"], o.quality)
        return say(f"  {c['name']}, {m['animation']}: {m['frame_count']} frames of {m['frame_size'][0]} x {m['frame_size'][1]}")
    if k == "scene":
        m = p.scene(j["place"], j["stage"], o.quality, o.size, time_of_day=j.get("time"))
        return say(f"  {m['title']}: {len(m['layers'])} layers of {m['canvas'][0]} x {m['canvas'][1]}, " + ("repeats sideways" if all(q["repeats_sideways"] for q in m["layers"]) else "FIXED background: does not repeat cleanly"))
    if k == "tiles":
        return say(f"  {j['place']} tiles: {len(p.tiles(j['place'], o.quality)['tiles'])} pieces")
    if k == "font":
        return say(f"  clay letters: {len(p.font(o.quality)['characters'])} characters")
    if k == "atlas":
        cur = {a["id"]: a for a in p.current()}
        return say(f"  atlas of {len(p.atlas([read(p.path(cur['item/' + i]['meta'])) for i in j['items']], 'inventory')['regions'])} items")
    if k == "export":
        return say(f"  pack ready: {p.export()}.zip")
    m = p.thing(k, j["what"], o.quality)
    say(f"  {k} {m['asset']}: {m['frame_count']} picture{'s' * (m['frame_count'] > 1)} of {m['frame_size'][0]} x {m['frame_size'][1]}")


def title(j):
    return " ".join(str(v) for k, v in j.items() if k in ("do", "name", "move", "what", "place", "add", "drop", "items")) + (f" {j['stage'] + 1}" if "stage" in j else "")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("ask", nargs="+"), a.add_argument("--project"), a.add_argument("--quality", choices=["draft", "standard", "high"], default="standard"), a.add_argument("--size"), a.add_argument("--theme", default="storybook"), a.add_argument("--look", default="storybook"), a.add_argument("--plan", action="store_true")
    o = a.parse_args(["gear"] + [x.replace("-", "no:", 1) if x.startswith("-") and not x.startswith("--") else x for x in sys.argv[2:]] if sys.argv[1:2] == ["gear"] else None)
    if o.size:
        try:
            o.size = tuple(int(x) for x in o.size.lower().split("x"))
            assert len(o.size) == 2
        except (ValueError, AssertionError):
            raise Problem("Write a size like 1280x720.")
    w, r = o.ask[0].lower(), o.ask[1:]
    if w == "words":
        for n, l in (("moves", hero.MOVES), ("gear", things.GEAR), ("objects", things.OBJECTS), ("items", things.ITEMS), ("effects", things.EFFECTS), ("menu parts", menus.MENUS), ("places", stage.STAGES), ("times of day", stage.TIMES), ("themes", things.THEMES), ("colours", hero.COLORS), ("character settings", hero.design("x"))):
            say(f"{n}: {', '.join(l)}")
        return
    if w == "projects":
        return say("\n".join(Project.names()) or "No projects yet.")
    if w == "new" and len(r) == 1:
        p = Project.new(r[0], o.theme, o.look)
        return say(f"Project '{p.d['name']}' is ready and open.")
    if w == "open" and len(r) == 1:
        p = Project(r[0])
        p.remember()
        return say(f"Opened '{p.d['name']}': {len(p.d['characters'])} characters, {len(p.current())} assets.")
    p = Project(o.project) if o.project else Project.last()
    if not p:
        p = Project.new("My Game")
        say("No project was open, so I started 'My Game'.")
    if w == "list":
        for c in p.d["characters"]:
            q = p.who(c)
            say(f"{q['name']} (revision {q['revision']}): {', '.join(q['animations']) or 'no moves yet'}" + (f", carries {', '.join(q['gear'])}" if q["gear"] else ""))
        return say("\n".join(f"{x['id']}  v{x['version']}" for x in p.current()))
    lost = []
    if w == "check" and len(r) == 1:
        c = p.who(r[0]) or a.error(f"nobody called {r[0]} here")
        q = p.check(c)
        say(f"{c['name']}: " + ("still exactly the same person" if q["same"] else "WOULD LOOK DIFFERENT") + f". Shape match {q['shape']}%, colour difference {q['colour']} of 255.")
        sys.exit(not q["same"])
    elif w == "character" and r:
        d = dict(x.split("=", 1) for x in r[1:])
        for k, v in d.items():
            d[k] = float(v) if k in ("height", "head", "width", "legs", "arms", "boots") else v == "yes" if k == "freckles" else v
        jobs = [dict(do="character", name=r[0], design=d)]
    elif w == "move" and len(r) > 1:
        jobs = [dict(do="move", name=r[0], move=m) for m in r[1:]]
    elif w == "gear" and len(r) > 1:
        jobs = [dict(do="gear", name=r[0], add=[g for g in r[1:] if not g.startswith("no:")], drop=[g[3:] for g in r[1:] if g.startswith("no:")])]
    elif w in ("object", "item", "effect", "menu") and r:
        jobs = [dict(do=w, what=x) for x in r]
    elif w == "scene" and r:
        jobs = [dict(do="scene", place=r[0], stage=int(r[1]) - 1 if len(r) > 1 else 0)]
    elif w == "tiles" and r:
        jobs = [dict(do="tiles", place=r[0])]
    elif w in ("font", "export") and not r:
        jobs = [dict(do=w)]
    elif w == "again" and len(r) == 1:
        x = next((q for q in p.current() if q["id"] == r[0]), None)
        if not x:
            raise Problem(f"No asset '{r[0]}'. Use: factory.py list")
        m = read(p.path(x["meta"]))
        jobs = [dict(do="move", name=m["character"], move=m["animation"]) if x["kind"] == "animation" else dict(do="scene", place=m["place"], stage=m["stage"] - 1, time=m["time_of_day"]) if x["kind"] == "scene" else dict(do="tiles", place=r[0].split("/")[1]) if x["kind"] == "tiles" else dict(do="font") if x["kind"] == "font" else dict(do=x["kind"], what=m["asset"])]
    else:
        jobs, lost = words.understand(" ".join(o.ask), [read(p.path("characters", c, "character.json"))["name"] for c in p.d["characters"]])
    if lost:
        say(f"Words I don't know, so nothing was made for them: {', '.join(lost)}")
    if not jobs:
        raise Problem("I did not find anything I can make in that. Try: factory.py words")
    say(f"{p.d['name']}, {o.quality} quality:")
    for j in jobs:
        if o.plan:
            say("  would make:", title(j))
            continue
        t = time.time()
        do(p, j, o)
        say(f"    {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
