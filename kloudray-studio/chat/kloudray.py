#!/usr/bin/env python3
"""KLOUDRAY IN A CHAT. The tool Claude uses to draw game art in its own workspace. No API key, no internet.

  guide                     how to write a plan, and everything that can be made (read this first)
  new "NAME" [--look LOOK] [--theme THEME]      start a game          open NAME      games
  make plan.json            makes what the plan asks for              go             continues if time ran out
  list                      everybody and everything in this game
  show ID [ID ...]          one picture of these, to look at          gif ID         a moving picture of an animation
  looks                     all styles and filters
  try ID --style S --filter F [--amount 0-1]     one picture of it in another look, saves nothing
  apply ID ... --style S --filter F              keeps that look as a new version (ID can be: all, or a character's name)
  use ID VERSION            go back to an older version               hide ID        take it out of the game
  play                      the game as one web page to play          pack           game pack ZIP with Godot importer
  save                      the whole game as one ZIP, to continue in another chat      load FILE.zip

Options: --quality draft|standard|high      --minutes 1.5 (how long make, go and apply work before they pause)"""
import argparse, json, os, platform, re, shutil, stat, sys, time, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/mnt/user-data/outputs" if os.path.isdir("/mnt/user-data/outputs") else os.path.join(HERE, "finished")
os.environ.setdefault("KLOUDRAY_PROJECTS", os.path.join(HERE, "games"))
sys.path.insert(0, HERE)


def ready():
    """Picks the renderer for this computer."""
    exe = os.path.join(HERE, "build", "render2")
    if os.path.exists(exe):
        return
    os.makedirs(os.path.dirname(exe), exist_ok=True)
    if platform.machine() in ("x86_64", "AMD64"):
        cpu = open("/proc/cpuinfo").read() if os.path.exists("/proc/cpuinfo") else ""
        shutil.copy(os.path.join(HERE, "bin", "linux", "render2-avx2" if " avx2" in cpu and " fma" in cpu else "render2"), exe)
        os.chmod(exe, 0o755)
    elif os.system(f'g++ -O3 -ffast-math -std=c++17 "{HERE}/src/render.cpp" -o "{exe}" -lpthread'):
        sys.exit("This computer needs its own renderer and has no g++ to build it with.")


ready()
try:
    import cv2, numpy as np
    from kloudray2.factory import hero, menus, project, stage, things
    from kloudray2.factory.project import Problem, Project, grid, load, read, save, write
    from kloudray2.studio import brain, creatures, play, restyle
except ImportError as e:
    sys.exit(f"A Python package is missing: {e.name}. Install it: pip install numpy scipy scikit-image opencv-python-headless numba --break-system-packages")


def game():
    return Project.last() or sys.exit('No game is open. Start one: python3 kloudray.py new "My Game"')


def todo(p, jobs=None):
    f = p.path("todo.json")
    if jobs is not None:
        write(f, jobs) if jobs else os.path.exists(f) and os.remove(f)
    return read(f) if os.path.exists(f) else []


def label(j):
    return " ".join(str(v) for k, v in j.items() if k in ("do", "name", "move", "what", "place", "add", "drop", "items")) + (f" stage {j['stage'] + 1}" if "stage" in j else "")


def one(p, j, q):
    """Makes one thing, returns its id."""
    k = j["do"]
    if k == "character":
        return p.create(j["name"], j.get("described", ""), **j["design"])["name"]
    if k == "sculpt":
        r = j["recipe"]
        if r["kind"] == "creature":
            return p.sculpt(r, j.get("described", ""))["name"]
        m = p.sculpt_thing(r, q)
        return f"{m['type']}/{m['asset']}"
    if k in ("move", "gear"):
        c = p.who(j["name"])
        if not c:
            raise Problem(f"I don't know {j['name']}.")
        if k == "gear":
            return p.equip(c, j.get("add", ()), j.get("drop", ()))["name"]
        p.animate(c, j["move"], q)
        return f"{c['id']}-{j['move']}"
    if k == "scene":
        return "scene/" + p.scene(j["place"], j["stage"], q, time_of_day=j.get("time"))["asset"]
    if k == "tiles":
        p.tiles(j["place"], q)
        return f"tiles/{j['place']}"
    if k == "font":
        p.font(q)
        return "font/clay-letters"
    if k == "atlas":
        cur = {a["id"]: a for a in p.current()}
        p.atlas([read(p.path(cur["item/" + i]["meta"])) for i in j["items"] if "item/" + i in cur], "inventory")
        return "atlas/inventory"
    if k == "look":
        p.apply(j["id"], j["style"], j["filter"], j["amount"], j["fine"])
        return j["id"]
    return f"{k}/{p.thing(k, j['what'], q)['asset']}"


def work(p, o):
    """Makes what is waiting. Pauses in time, because a chat stops commands that run too long."""
    end, n = time.time() + o.minutes * 60, 0
    while jobs := todo(p):
        if n and time.time() > end:
            return print(f"PAUSED, {len(jobs)} still to make. Continue with: python3 kloudray.py go")
        j, t = jobs[0], time.time()
        todo(p, jobs[1:])  # off the list first: one that fails must not come back for ever
        try:
            print(f"  made {one(p, {k: v for k, v in j.items() if k != 'quality'}, j['quality'])}  ({time.time() - t:.0f} s)", flush=True)
        except SystemExit as e:
            print(f"  NOT made, {label(j)}: {e}", flush=True)
        p, n = Project(p.slug), n + 1
    print("ALL DONE. Look at it with show, before telling anybody it is good.")


def picture(p, id):
    """One flat picture of an asset."""
    c = p.who(id)
    if c:
        return load(p.path("characters", c["id"], f"reference-rev{c['revision']}.png" if c["gear"] else "reference.png"))
    a = p.find(id)
    m = read(p.path(a["meta"]))
    return load(p.path(a["folder"], m.get("preview") or m.get("sheet") or m["frames"][0]))


def flat(x, w=1100, back=(0.36, 0.37, 0.39)):
    """On grey, not too big, so it is easy to look at."""
    x = np.asarray(x, np.float32)
    if x.shape[2] == 4:
        x = x[..., :3] * x[..., 3:] + np.array(back, np.float32) * (1 - x[..., 3:])
    return x if x.shape[1] <= w else cv2.resize(x, (w, round(x.shape[0] * w / x.shape[1])), interpolation=cv2.INTER_AREA)


def out(name):
    os.makedirs(OUT, exist_ok=True)
    return os.path.join(OUT, name)


def frames(p, id):
    a = p.find(id)
    m = read(p.path(a["meta"]))
    return a, m, [load(p.path(a["folder"], f)) for f in p.files(a, m)]


def guide():
    p = Project.last()
    if not p:
        return print('Start a game first: python3 kloudray.py new "NAME". Then run guide again.')
    print("YOU are the planner. Write the JSON below to a file yourself, then: python3 kloudray.py make plan.json\n")
    print(brain.manual(p))
    print('\nTHE FILE\n{"say": "", "jobs": [{"do": "character", "name": "Juno", "what": ["kind=human", "height=1.2", "hair=bob", "top=coat", "top_color=#d9a441"]}, {"do": "move", "name": "Juno", "what": ["idle", "walk", "run"]}, {"do": "scene", "what": ["forest"], "stage": 1, "time": ""}, {"do": "sculpt", "name": "Puffin", "sculpt_kind": "creature", "flies": false, "shapes": [{"kind": "ball", "at": [0, 0.3, 0], "size": [0.16, 0.18, 0.15], "turn": [0, 0, 0], "points": [], "color": "#22252b", "part": "body", "mirror": false, "glow": false, "shine": 0.2}]}]}\nKeys you do not need can be left out. Kinds of shape: ' + ", ".join(creatures.KINDS) + ".")


def make(o):
    p = game()
    try:
        plan = json.load(sys.stdin if o.rest[0] == "-" else open(o.rest[0], encoding="utf-8"))
        assert isinstance(plan, dict) and plan.get("jobs")
    except (OSError, ValueError, AssertionError, IndexError) as e:
        sys.exit(f"That plan could not be read: {e or 'it needs a list called jobs'}")
    for j in plan["jobs"]:  # the same defaults the app gives
        for s in j.get("shapes") or [] if isinstance(j, dict) else []:
            for k, v in dict(at=[0, 0, 0], points=[], size=[], turn=[0, 0, 0], color="#888888", glow=False, shine=0.2, part="body", mirror=False).items():
                s.setdefault(k, v)
    plan["asked"] = str(plan.get("asked") or plan.get("say") or "")[:500]
    jobs, lost = brain.tidy(plan, p)
    for x in lost:
        print("  LEFT OUT:", x)
    jobs = [dict(j, quality=o.quality) for j in brain.ground(jobs, p)]
    print(f"{len(jobs)} to make: " + "; ".join(label(j) for j in jobs), flush=True)
    todo(p, todo(p) + jobs)
    work(p, o)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("do"), a.add_argument("rest", nargs="*"), a.add_argument("--quality", choices=list(project.QUALITY), default="standard"), a.add_argument("--minutes", type=float, default=1.5)
    a.add_argument("--style"), a.add_argument("--filter"), a.add_argument("--amount", type=float, default=1.0), a.add_argument("--look", default="storybook"), a.add_argument("--theme", default="storybook")
    o = a.parse_args()
    r = o.rest
    need = lambda n, what: len(r) >= n or sys.exit(f"{o.do} needs {what}.")
    if o.do == "guide":
        return guide()
    if o.do == "new":
        need(1, "a name")
        p = Project.new(" ".join(r), o.theme, o.look)
        return print(f"{p.d['name']} is open and empty. Next: python3 kloudray.py guide")
    if o.do == "games":
        return print("\n".join(Project.names()) or "No games yet.")
    if o.do == "open":
        need(1, "a name")
        p = Project(" ".join(r))
        p.remember()
        return print(p.d["name"], "is open.")
    if o.do == "looks":
        print("STYLES (quick)\n" + "\n".join(f"  {n}: {t}. {s}" for n, (t, s, q) in restyle.styles().items() if q) + "\nSTYLES (slow, lit again)\n" + "\n".join(f"  {n}: {t}. {s}" for n, (t, s, q) in restyle.styles().items() if not q))
        return print("FILTERS (quick)\n" + "\n".join(f"  {n}: {f.title}. {f.about}" for n, f in restyle.filters().items()) + "\nFor a scene, --style is a time of day: " + ", ".join(stage.TIMES))
    if o.do == "load":
        need(1, "a file")
        with zipfile.ZipFile(r[0]) as z:
            home = os.path.realpath(project.HOME)
            top = {n.split("/")[0] for n in z.namelist()}
            if len(top) != 1 or f"{min(top)}/project.json" not in z.namelist() or any(not os.path.realpath(os.path.join(home, n)).startswith(home + os.sep) for n in z.namelist()):
                sys.exit("That is not a game saved with save.")
            if os.path.exists(os.path.join(home, min(top))):
                sys.exit(f"A game called {min(top)} is already here. Open it instead.")
            z.extractall(home)
        p = Project(min(top))
        p.remember()
        return print(f"{p.d['name']} is back: {len(p.d['characters'])} characters, {len(p.current())} assets.")
    p = game()
    if o.do == "make":
        need(1, "a plan file")
        return make(o)
    if o.do == "go":
        return work(p, o)
    if o.do == "list":
        print(p.d["name"])
        for c in p.d["characters"]:
            q = p.who(c)
            print(f"  {q['name']}: {', '.join(q['animations']) or 'no moves'}" + (f"; holds {', '.join(q['gear'])}" if q["gear"] else ""))
        for x in p.current():
            m = read(p.path(x["meta"]))
            print(f"  {x['id']}  version {x['version']}" + "".join(f", {m[k]}" for k in ("style", "filter") if m.get(k)))
        return todo(p) and print(f"  {len(todo(p))} still waiting: run go")
    if o.do == "show":
        need(1, "an ID from list")
        P = [flat(picture(p, i), 1100 if len(r) == 1 else 540) for i in r]
        if len(P) > 1:
            h, w = max(x.shape[0] for x in P), max(x.shape[1] for x in P)
            P = [np.pad(x, ((h - x.shape[0], 0), ((w - x.shape[1]) // 2, w - x.shape[1] - (w - x.shape[1]) // 2), (0, 0)), constant_values=0.37) for x in P]
            c = max(1, min(len(P), 1600 // w))
            P += [np.full_like(P[0], 0.37)] * (-len(P) % c)
            P = [np.vstack([np.hstack(P[i : i + c]) for i in range(0, len(P), c)])]
        save(out("show.png"), P[0][..., :3])
        return print(out("show.png"))
    if o.do == "gif":
        need(1, "an ID from list")
        from PIL import Image

        x, m, F = frames(p, r[0])
        if len(F) < 2:
            sys.exit("That does not move. Use show.")
        k = max(1, round(320 / F[0].shape[0]))
        I = [Image.fromarray((flat(f.repeat(k, 0).repeat(k, 1) if m.get("pixel_art") else cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)).clip(0, 1) * 255).astype(np.uint8)) for f in F]
        f = out(re.sub(r"\W+", "-", r[0]) + ".gif")
        I[0].save(f, save_all=True, append_images=I[1:], duration=max(20, round(1000 / m.get("fps", 12))), loop=0)
        return print(f)
    if o.do in ("try", "apply"):
        need(1, "an ID from list")
        if not (o.style or o.filter):
            sys.exit("Say which --style or --filter. looks lists them.")
        ids = []
        for i in r:
            ids += [x["id"] for x in p.current() if x["kind"] not in ("font", "atlas", "tiles") or not o.style] if i == "all" else [x["id"] for x in p.current() if x["kind"] == "animation" and x["id"].startswith(p.who(i)["id"] + "-")] if p.who(i) else [p.find(i)["id"]]
        for i in list(ids):
            scene = i.startswith("scene/")
            if o.style and o.style not in (stage.TIMES if scene else restyle.styles()):
                if len(ids) == 1:
                    sys.exit(f"{o.style} is not for {i}. There is: {', '.join(stage.TIMES if scene else restyle.styles())}")
                ids.remove(i)
        if o.filter and o.filter not in restyle.filters():
            sys.exit(f"No filter {o.filter}. There is: {', '.join(restyle.filters())}")
        amount = min(max(o.amount, 0), 1)
        if o.do == "apply":
            todo(p, todo(p) + [dict(do="look", id=i, style=o.style, filter=o.filter, amount=amount, quality=o.quality, fine="draft" if o.quality == "standard" else o.quality) for i in ids])
            return work(p, o)
        x, m, F = frames(p, ids[0])
        if x["kind"] == "scene":
            sys.exit("For a place use apply: the old version stays, and use brings it back.")
        f = p.sketch(ids[0], o.style, "draft", [min(1, len(F) - 1)])[0] if o.style else F[min(1, len(F) - 1)]
        f = restyle.finish(f, o.filter, amount) if o.filter else f
        save(out("try.png"), flat(f))
        return print(out("try.png"))
    if o.do == "use":
        need(2, "an ID and a version")
        p.use(r[0], int(re.sub(r"\D", "", r[1]) or 0))
        return print("Done.")
    if o.do == "hide":
        need(1, "an ID")
        p.find(r[0]), p.hide(r[0])
        return print("Hidden. Its files are still there.")
    if o.do == "play":
        f = out(f"{p.slug}-play.html")
        page = play.build(p)
        open(f, "w", encoding="utf-8").write(page)
        return print(f)
    if o.do == "pack":
        z = p.export() + ".zip"
        return print(shutil.copy(z, out(os.path.basename(z))))
    if o.do == "save":
        f = out(f"{p.slug}-save.zip")
        keep = {x["folder"] for x in p.current()}
        d = dict(p.d, assets=p.current())
        with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(f"{p.slug}/project.json", json.dumps(d, indent=1))
            for top, _, fs in os.walk(p.dir):
                q = os.path.relpath(top, p.dir).replace(os.sep, "/")
                old = re.search(r"(^|/)v\d+(/|$)", q) and not any(q == k or q.startswith(k + "/") for k in keep)
                if old or q.split("/")[0] == "export":
                    continue
                for n in fs:
                    if (q, n) != (".", "project.json") and not n.endswith(".lock"):
                        z.write(os.path.join(top, n), f"{p.slug}/{q}/{n}".replace("/./", "/"))
        return print(f"{f}  ({os.path.getsize(f) / 1e6:.1f} MB, newest versions only)")
    sys.exit(f"No command called {o.do}. python3 kloudray.py --help lists them.")


if __name__ == "__main__":
    main()
