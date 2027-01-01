"""Projects: a folder that remembers a game's look, its characters and every asset made for it. Nothing is ever replaced:
making something again saves a new version next to the old one."""

import contextlib, hashlib, json, os, re, shutil, time, zipfile
import numpy as np, cv2
from .. import engine
from ..kit.scene import Scene
from ..plugins.sprite import Sprite
from ..plugins.scene import SceneStyle
from . import hero, menus, shoot, stage, things
from ..studio import creatures, restyle

def _home():
    docs = os.path.join(os.path.expanduser("~"), "Documents")
    return os.path.join(docs if os.path.isdir(docs) else os.path.expanduser("~"), "Kloudray")


HOME = os.path.abspath(os.environ.get("KLOUDRAY_PROJECTS") or _home())  # your own folder, so a new app version never touches it
QUALITY = dict(draft=dict(unit=64, fine=2, stage=(640, 360), sfine=1), standard=dict(unit=128, fine=3, stage=(1920, 1080), sfine=2), high=dict(unit=256, fine=3, stage=(2560, 1440), sfine=2))
PIXEL = dict(draft=24, standard=48, high=64)  # pixels per metre for real pixel art
SPRITE, STAGE = Sprite(), SceneStyle()


def slug(t):
    """A name as a folder name that every computer accepts."""
    n = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:48].strip("-") or ("x" + hashlib.sha256(t.encode()).hexdigest()[:8] if t.strip() else "")
    return n + "-1" if re.fullmatch(r"con|prn|aux|nul|com\d|lpt\d", n) else n



class Problem(SystemExit):
    """Something to tell the person in plain words."""


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise Problem(f"Missing file: {path}")
    except ValueError:
        raise Problem(f"Damaged file, not readable: {path}. Restore it from a copy; nothing was changed.")


def write(path, what):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".new", "w", encoding="utf-8") as f:
        json.dump(what, f, indent=1)
    for i in range(40):
        try:
            return os.replace(path + ".new", path)
        except PermissionError:  # Windows: a virus scanner or a reader holds it for a moment
            if i == 39:
                raise
            time.sleep(0.05)


def save(path, rgba):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    q = (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)
    if q.shape[2] == 4:
        q[q[..., 3] == 0] = 0
        # colour runs a little past the edge, so engines that smooth pictures show no dark fringe
        solid = q[..., 3] > 0
        if solid.any() and not solid.all():
            near = cv2.dilate(q[..., :3], np.ones((3, 3), np.uint8))
            edge = ~solid & (cv2.dilate(solid.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
            q[edge, :3] = near[edge]
    with open(path, "wb") as f:  # not cv2.imwrite: on Windows that fails silently when a folder name has an accent in it
        f.write(cv2.imencode(".png", q[..., [2, 1, 0, 3][: q.shape[2]]])[1].tobytes())


def load(path):
    q = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_UNCHANGED) if os.path.exists(path) else None
    if q is None:
        raise Problem(f"Missing or damaged picture: {path}")
    q = q if q.ndim == 3 and q.shape[2] == 4 else np.dstack([q[..., :3], np.full(q.shape[:2], 255, np.uint8)])
    return q[..., [2, 1, 0, 3]].astype(np.float32) / 255


def same(a, b):
    """(share of the shape that matches, average colour difference out of 255 inside it)."""
    if a.shape != b.shape:
        return 0.0, 255.0
    x, y = a[..., 3] > 0.5, b[..., 3] > 0.5
    both = x & y
    return float(both.sum() / max(1, (x | y).sum())), float(np.abs(a[both][:, :3] - b[both][:, :3]).mean() * 255) if both.any() else 255.0


def grid(frames, across=8):
    """Frames in reading order on one sheet. Returns (sheet, columns, rows)."""
    n = len(frames)
    c = min(n, across)
    r = -(-n // c)
    h, w = frames[0].shape[:2]
    out = np.zeros((r * h, c * w, 4), np.float32)
    for i, f in enumerate(frames):
        out[i // c * h : i // c * h + h, i % c * w : i % c * w + w] = f
    return out, c, r


class Project:
    def __init__(s, name):
        s.slug = slug(name)
        s.dir = os.path.join(HOME, s.slug)
        s.file = os.path.join(s.dir, "project.json")
        s.d = read(s.file)

    # ---- opening and listing
    @staticmethod
    def new(name, theme="storybook", look="storybook", about=""):
        if theme not in things.THEMES:
            raise Problem(f"No theme '{theme}'. There is: {', '.join(things.THEMES)}")
        if look not in Sprite.presets:
            raise Problem(f"No look '{look}'. There is: {', '.join(Sprite.presets)}")
        d = os.path.join(HOME, slug(name))
        if os.path.exists(os.path.join(d, "project.json")):
            raise Problem(f"A project called '{name}' is already there. Open it instead.")
        pixel = look == "pixel16"
        write(os.path.join(d, "project.json"), dict(
            kloudray="studio-1", name=name, about=about, made=time.strftime("%Y-%m-%d"), seed=int(hashlib.sha256(slug(name).encode()).hexdigest()[:6], 16),
            look=dict(art_style=look, theme=theme, palette=things.THEMES[theme], target_resolution=[1920, 1080], pixels_per_metre=PIXEL if pixel else {k: v["unit"] for k, v in QUALITY.items()}, lighting="sun from the upper left, soft sky light", perspective="side view, no perspective", outline="coloured, one shade darker than each part", texture="hand-kneaded clay", animation="in place, feet on the pivot, facing right"),
            characters=[], assets=[]))
        p = Project(name)
        p.remember()
        return p

    @staticmethod
    def names():
        return sorted(f for f in (os.listdir(HOME) if os.path.isdir(HOME) else []) if os.path.exists(os.path.join(HOME, f, "project.json")))

    @staticmethod
    def last():
        try:
            n = open(os.path.join(HOME, "current.txt"), encoding="utf-8").read().strip()
        except FileNotFoundError:
            n = ""
        all_ = Project.names()
        return Project(n) if n in all_ else Project(all_[0]) if len(all_) == 1 else None

    def remember(s):
        with open(os.path.join(HOME, "current.txt"), "w", encoding="utf-8") as f:
            f.write(s.slug)

    def store(s):
        write(s.file, s.d)

    def path(s, *p):
        return os.path.join(s.dir, *p)

    def version(s, folder):
        """A new, empty version folder. Old ones stay."""
        i = 1
        while os.path.exists(s.path(folder, f"v{i}")):
            i += 1
        os.makedirs(s.path(folder, f"v{i}"))
        return f"{folder}/v{i}", i

    @contextlib.contextmanager
    def change(s):
        """Every change to the project file goes through here: wait your turn, read the newest, change it, save it. So a long
        drawing job can never undo what you clicked meanwhile."""
        lock = s.file + ".lock"
        for _ in range(400):
            try:
                os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
                break
            except OSError:
                with contextlib.suppress(OSError):
                    if time.time() - os.path.getmtime(lock) > 15:
                        os.remove(lock)  # left behind by a crash
                time.sleep(0.05)
        try:
            s.d = read(s.file)
            yield s.d
            write(s.file, s.d)
        finally:
            with contextlib.suppress(OSError):
                os.remove(lock)

    def note(s, kind, id, folder, v, meta):
        write(s.path(folder, meta["asset"] + ".json"), meta)
        with s.change():
            for a in s.d["assets"]:
                if a["id"] == id:
                    a["current"] = False
            s.d["assets"].append(dict(id=id, kind=kind, version=v, current=True, folder=folder, meta=f"{folder}/{meta['asset']}.json", made=time.strftime("%Y-%m-%d %H:%M")))
        return meta

    def current(s):
        return [a for a in s.d["assets"] if a["current"]]

    # ---- drawing
    def unit(s, quality):
        return s.d["look"]["pixels_per_metre"][quality]

    def style(s):
        return SPRITE.values(s.d["look"]["art_style"])

    def draw(s, scene, w, h, pivot, quality, palette=None, unit=None):
        v = s.style()
        k = 4 if v["look"] == "pixel" else QUALITY[quality]["fine"]
        return SPRITE.cutout(shoot.frame(scene, w, h, unit or s.unit(quality), pivot, k), v, k, palette)

    # ---- characters
    def who(s, name):
        for c in s.d["characters"]:
            if c == slug(name):
                return read(s.path("characters", c, "character.json"))
        return None

    def sign(s, c):
        return hashlib.sha256(json.dumps(c.get("recipe") or c["design"], sort_keys=True).encode()).hexdigest()[:16]

    def box(s, c, quality):
        """Frame size and pivot. Fixed for a character, so every move they ever learn lines up with the others."""
        u = s.unit(quality)
        if c.get("recipe"):
            bw, up, low = c["recipe_box"]
            px = lambda m: int(np.ceil(m * u / 16) * 16)
            w, h = px(bw), px(up + low)
            return w, h, (w // 2, h - int(round(low * u)))
        d = c["design"]
        tall = d["height"] / 1.14
        up = 1.80 * tall + (0.30 if d["hat"] == "wizard" else 0) + (0.14 if d["ears"] == "bunny" else 0)
        side = 2.0 * max(tall, 0.9) * max(1, 0.85 + 0.15 * d["width"])
        px = lambda m: int(np.ceil(m * u / 16) * 16)
        w, h = px(side), px(up + 0.22)
        return w, h, (w // 2, h - int(round(0.20 * u)))

    def pose(s, c, p, quality, turn=None, gear=None):
        w, h, piv = s.box(c, quality)
        return s.draw(s.body(c, p, turn, gear), w, h, piv, quality, c.get("colours"))

    def body(s, c, p, turn=None, gear=None):
        if c.get("recipe"):
            return creatures.scene(c["recipe"], *p)
        return hero.scene(c["design"], p, c["gear"] if gear is None else gear, turn)

    def rest(s, c):
        return ("idle", 0) if c.get("recipe") else dict(hero.REST)

    def moves(s, c):
        if c.get("recipe"):
            return {m: ((lambda m=m, n=n: [(m, i) for i in range(n)]), fps, loop, "") for m, (n, fps, loop) in creatures.MOVES.items()}
        return hero.MOVES

    def sculpt(s, recipe, described=""):
        """A new creature from a recipe. It is saved and remembered exactly like a person."""
        r = creatures.clean(recipe)
        if s.who(r["name"]):
            raise Problem(f"{r['name']} already exists in this project. Ask for a new move, or pick another name.")
        c = dict(id=slug(r["name"]), name=r["name"], described=described, made=time.strftime("%Y-%m-%d"), revision=1, gear=[], recipe=r, recipe_rig=creatures.RIG, recipe_box=[round(float(x), 3) for x in creatures.box(r)], style=s.d["look"]["art_style"], animations=[], history=[dict(revision=1, what="created", on=time.strftime("%Y-%m-%d"))])
        c["signature"] = s.sign(c)
        folder = s.path("characters", c["id"])
        ref = s.pose(c, s.rest(c), "standard")
        save(os.path.join(folder, "reference.png"), ref), save(os.path.join(folder, "turnaround.png"), ref)
        W, H, P = s.box(c, "standard")
        c["proportions"] = dict(height_m=c["recipe_box"][1], frame=[W, H], pivot=list(P), pixels_per_metre=s.unit("standard"))
        write(os.path.join(folder, "character.json"), c)
        with s.change():
            s.d["characters"].append(c["id"])
        return c
    def create(s, name, described="", quality="standard", **asked):
        if s.who(name):
            raise Problem(f"{name} already exists in this project. Ask for a new move or some gear instead, or pick another name.")
        d = hero.design(name, **asked)
        c = dict(id=slug(name), name=name, described=described, made=time.strftime("%Y-%m-%d"), revision=1, gear=[], design=d, style=s.d["look"]["art_style"], chosen_for_you=sorted(k for k in d if k not in asked and k not in ("rig", "seed")), animations=[], history=[dict(revision=1, what="created", on=time.strftime("%Y-%m-%d"))])
        c["signature"] = s.sign(c)
        folder = s.path("characters", c["id"])
        ref = s.pose(c, dict(hero.REST), "standard", gear=())
        if s.style()["look"] == "pixel":  # a fixed set of colours, picked once from the reference
            px = ref[ref[..., 3] > 0.5][:, :3]
            cv2.setRNGSeed(7)
            _, _, cen = cv2.kmeans(px.astype(np.float32), 24, None, (3, 60, 1e-4), 3, cv2.KMEANS_PP_CENTERS)
            c["colours"] = [[round(float(q), 4) for q in row] for row in cen[np.argsort(cen.sum(1))]]
            ref = s.pose(c, dict(hero.REST), "standard", gear=())
        save(os.path.join(folder, "reference.png"), ref)
        save(os.path.join(folder, "turnaround.png"), np.hstack([s.pose(c, dict(hero.REST), "standard", t, ()) for t in (0, hero.TURN, 90, 180)]))
        W, H, P = s.box(c, "standard")
        c["proportions"] = dict(height_m=d["height"], frame=[W, H], pivot=list(P), pixels_per_metre=s.unit("standard"))
        write(os.path.join(folder, "character.json"), c)
        with s.change():
            s.d["characters"].append(c["id"])
        return c

    def check(s, c):
        """Draws the character again from the saved design and compares with the saved reference picture."""
        if s.sign(c) != c["signature"]:
            raise Problem(f"{c['name']}'s saved design was changed by hand or damaged, so new art would not match. Restore characters/{c['id']}/character.json from a copy.")
        rig, now = (c["recipe_rig"], creatures.RIG) if c.get("recipe") else (c["design"]["rig"], hero.RIG)
        if rig != now:
            raise Problem(f"{c['name']} was made with an older puppet (version {rig}, this is {now}). Use the Kloudray version that made them.")
        shape, colour = same(s.pose(c, s.rest(c), "standard", gear=()), load(s.path("characters", c["id"], "reference.png")))
        return dict(shape=round(shape * 100, 2), colour=round(colour, 3), same=bool(shape > 0.995 and colour < 1.5))

    def equip(s, c, add=(), drop=()):
        if c.get("recipe"):
            raise Problem(f"{c['name']} has no hands. Only people can hold gear.")
        for g in add:
            if g not in things.GEAR:
                raise Problem(f"No gear called '{g}'. There is: {', '.join(things.GEAR)}")
        gear = [g for g in c["gear"] if g not in drop] + [g for g in add if g not in c["gear"]]
        if gear == c["gear"]:
            return c
        c["gear"], c["revision"] = gear, c["revision"] + 1
        c["history"].append(dict(revision=c["revision"], what=", ".join([f"added {g}" for g in add] + [f"removed {g}" for g in drop]), on=time.strftime("%Y-%m-%d")))
        write(s.path("characters", c["id"], "character.json"), c)
        save(s.path("characters", c["id"], f"reference-rev{c['revision']}.png"), s.pose(c, dict(hero.REST), "standard"))
        return c

    def animate(s, c, move, quality="standard", trusted=False):
        known = s.moves(c)
        if move not in known:
            raise Problem(f"{c['name']} has no move called '{move}'. There is: {', '.join(known)}")
        if move == "skate" and "skateboard" not in c["gear"]:
            s.equip(c, ["skateboard"])
        if not trusted:
            r = s.check(c)
            if not r["same"]:
                raise Problem(f"Stopped: {c['name']} would not look the same any more (shape match {r['shape']}%, colour off by {r['colour']} of 255). Nothing was made or replaced.")
        make, fps, loop, hint = known[move]
        poses = make()
        frames = [s.pose(c, p, quality) for p in poses]
        for i, f in enumerate(frames):
            edge = max(f[0, :, 3].max(), f[-1, :, 3].max(), f[:, 0, 3].max(), f[:, -1, 3].max())
            if f[..., 3].max() < 0.5 or edge > 0.02:
                raise Problem(f"Stopped: frame {i + 1} of {move} is " + ("empty." if f[..., 3].max() < 0.5 else "cut off at the edge of its frame.") + " Nothing was saved.")
        folder, v = s.version(f"characters/{c['id']}/{move}")
        w, h, piv = s.box(c, quality)
        names = [f"{c['id']}-{move}-{i + 1:02d}.png" for i in range(len(frames))]
        for n, f in zip(names, frames):
            save(s.path(folder, "frames", n), f)
        sheet, cols, rows = grid(frames)
        save(s.path(folder, f"{c['id']}-{move}-sheet.png"), sheet)
        meta = dict(asset=f"{c['id']}-{move}", type="animation", character=c["id"], character_revision=c["revision"], gear=c["gear"], animation=move, frame_count=len(frames), frame_size=[w, h], order=list(range(len(frames))), fps=fps, loop=loop, pivot=list(piv), pixels_per_metre=s.unit(quality), sheet=f"{c['id']}-{move}-sheet.png", columns=cols, rows=rows, frames=["frames/" + n for n in names], faces="right", pixel_art=s.style()["look"] == "pixel", quality=quality, note=hint)
        s.note("animation", meta["asset"], folder, v, meta)
        if move not in c["animations"]:
            c["animations"].append(move)
            write(s.path("characters", c["id"], "character.json"), c)
        f = c.get("finish")
        return s.apply(meta["asset"], f.get("style"), f.get("filter"), f.get("amount", 1), quality) if f else meta

    # ---- things
    def plan(s, kind, name, quality="standard", variant=0):
        """How a thing is made: a function for each picture and everything about its size."""
        r = s.d.get("recipes", {}).get(name) if kind in ("object", "item") else None
        if r:
            u = s.unit(quality)
            px = lambda m: int(np.ceil(m * u / 8) * 8)
            bw, up, low = r["box"]
            w, h = px(bw), px(up + low)
            return dict(id=name, scene=lambda t: creatures.scene(r["recipe"]), ts=[0], w=w, h=h, piv=(w // 2, h - int(round(low * u))), u=u, loop=False, fps=10, note="", patch=None, states=None, n=1)
        table = dict(object=things.OBJECTS, item=things.ITEMS, effect=things.EFFECTS, menu=menus.MENUS)[kind]
        if name not in table:
            raise Problem(f"No {kind} called '{name}'. There is: {', '.join(table)}")
        u, e = s.unit(quality), table[name]
        fn, yaw, loop, fps, note, patch, states = e[0], 0, False, 10, "", None, None
        px = lambda m: int(np.ceil(m * u / 8) * 8)
        if kind == "object":
            w, h, yaw, n = px(e[1]), px(e[2]), e[3], e[4]
            piv = (w // 2, h - max(2, int(0.06 * u)))
            loop = name == "machine"
            note = {"door": "Frame 1 is closed, the last is open.", "chest": "Frame 1 is closed, the last is open.", "switch": "Frame 1 is off, the last is on.", "ladder": "Stack copies: one ladder is exactly 1 metre high."}.get(name, "")
            ts = [i / (n if loop else max(1, n - 1)) for i in range(n)]
        elif kind == "item":
            w = h = px(0.56)
            piv, n, loop = (w // 2, h // 2), e[1], e[1] > 1
            ts = [i / n for i in range(n)]
        elif kind == "effect":
            w = h = px(1.5)
            piv, n, loop, fps = (w // 2, h // 2), e[1], e[2], 14
            ts = [(i if loop else i + 0.35) / n for i in range(n)]
        else:
            w, h, n, m = px(e[1]), px(e[2]), e[3], e[4]
            piv, loop, patch = (w // 2, h // 2), name == "cursor", m and int(m * u / 128)
            states = dict(button=["normal", "hover", "pressed"], slot=["empty", "selected"]).get(name)
            ts = [i / (n if loop else max(1, n - 1)) for i in range(n)]
        q = lambda: np.random.default_rng(s.d["seed"] + 977 * variant + sum(map(ord, name)))

        def scene(t):
            sc = Scene()
            sc.smooth = True
            things.paints(sc, s.d["look"]["palette"])
            o = sc.sub()
            fn(o, t, q())
            sc.add(o, yaw=yaw)
            return sc

        return dict(id=f"{name}" + (f"-{variant + 1}" if variant else ""), scene=scene, ts=ts, w=w, h=h, piv=piv, u=u, loop=loop, fps=fps, note=note, patch=patch, states=states, n=n)

    def thing(s, kind, name, quality="standard", variant=0):
        """An object, item, effect or menu part. Something with states or a spin comes as an animation."""
        q = s.plan(kind, name, quality, variant)
        id, scene, w, h, piv, u, loop, fps, note, patch, states, n = (q[k] for k in "id scene w h piv u loop fps note patch states n".split())
        frames = [s.draw(scene(t), w, h, piv, quality) for t in q["ts"]]
        folder, v = s.version(f"{kind}s/{id}")
        names = [f"{id}.png"] if n == 1 else [f"{id}-{(states or [f'{i + 1:02d}' for i in range(n)])[i]}.png" for i in range(n)]
        for nm, f in zip(names, frames):
            save(s.path(folder, nm), f)
        meta = dict(asset=id, type=kind, frame_count=n, frame_size=[w, h], order=list(range(n)), fps=fps if n > 1 and not states else 0, loop=loop, pivot=list(piv), pixels_per_metre=u, frames=names, pixel_art=s.style()["look"] == "pixel", quality=quality, note=note)
        if states:
            meta["states"] = states
        if patch:
            meta["nine_patch_margin"] = patch
        if n > 1:
            sheet, cols, rows = grid(frames)
            meta.update(sheet=f"{id}-sheet.png", columns=cols, rows=rows)
            save(s.path(folder, meta["sheet"]), sheet)
        if kind == "item":  # a bigger still for inventory slots
            save(s.path(folder, f"{id}-icon.png"), s.draw(scene(0), 2 * w, 2 * h, (w, h), quality, unit=2 * u))
            meta["icon"] = f"{id}-icon.png"
        return s.note(kind, f"{kind}/{id}", folder, v, meta)

    def sculpt_thing(s, recipe, quality="standard"):
        """A new object or item from a recipe. The recipe is kept, so it can be drawn again in any style."""
        r = creatures.clean(recipe)
        kind, id = ("item" if r["kind"] == "item" else "object"), slug(r["name"])
        table = things.ITEMS if kind == "item" else things.OBJECTS
        if id in table:
            id += "-custom"
        w, up, low = creatures.box(r)
        if kind == "item":  # items float around their middle
            m = (up - low) / 2
            for q in r["shapes"]:
                q["at"][1] -= m
                q["points"] = [v - m if i % 3 == 1 else v for i, v in enumerate(q["points"])]
            w, up, low = creatures.box(r)
        with s.change():
            s.d.setdefault("recipes", {})[id] = dict(recipe=r, box=[round(float(x), 3) for x in (w, up, low)])
        return s.thing(kind, id, quality)

    # ---- versions
    def find(s, id, version=None):
        for a in s.d["assets"]:
            if a["id"] == id and (a["current"] if version is None else a["version"] == version):
                return a
        raise Problem(f"There is no '{id}' in this project.")

    def use(s, id, version):
        """Makes an older or newer version the one the game gets."""
        s.find(id, version)
        with s.change():
            for a in s.d["assets"]:
                if a["id"] == id:
                    a["current"] = a["version"] == version

    def hide(s, id):
        """Takes an asset out of the game. Its files stay in the folder."""
        with s.change():
            for a in s.d["assets"]:
                if a["id"] == id:
                    a["current"] = False

    # ---- styles and filters
    def sketch(s, id, style, quality="draft", only=None):
        """An asset's pictures in another style, not saved. only: a list of picture numbers."""
        a = s.find(id)
        m = read(s.path(a["meta"]))
        q = m.get("quality", "standard")
        if a["kind"] == "animation":
            c = s.who(m["character"])
            P = s.moves(c)[m["animation"]][0]()
            (w, h), piv, u, scene, T = m["frame_size"], m["pivot"], m["pixels_per_metre"], lambda p: s.body(c, p, gear=m.get("gear", ())), P
        elif a["kind"] in ("object", "item", "effect", "menu"):
            k = s.plan(a["kind"], m["asset"], q)
            w, h, piv, u, scene, T = k["w"], k["h"], k["piv"], k["u"], k["scene"], k["ts"]
        else:
            raise Problem("Styles work on characters, creatures, objects, items, effects and menu parts.")
        T = T if only is None else [T[i] for i in only]
        if style in restyle.SPRITE_LOOKS:
            v = SPRITE.values(style)
            k = 1 if v["look"] != "pixel" else max(1, round(h / (h / u * 48)))  # real pixels keep the same size on screen
            out = []
            for t in T:
                f = shoot.frame(scene(t), w // k, h // k, u / k, (piv[0] / k, piv[1] / k), 3)
                p = SPRITE.cutout(f, v, 3)
                if k > 1:
                    p = np.pad(p.repeat(k, 0).repeat(k, 1), ((0, h - h // k * k), (0, w - w // k * k), (0, 0)))
                out.append(p)
            return out
        if style not in restyle.styles():
            raise Problem(f"No style '{style}'. There is: {', '.join(restyle.styles())}")
        return [restyle.heavy(style, scene(t), w, h, u, piv, quality) for t in T]

    def files(s, a, m):
        """The picture files of one version, in order."""
        return m.get("frames") or ([l["file"] for l in m["layers"]] if "layers" in m else [q["file"] for q in m["tiles"].values()] if "tiles" in m else [m["sheet"]])

    def apply(s, id, style=None, filter=None, amount=1.0, quality="draft", say=lambda i, n: None):
        """Saves an asset in another style, with a filter, or both, as a new version. Older versions stay."""
        a = s.find(id)
        m = read(s.path(a["meta"]))
        if style and a["kind"] == "scene":
            m2 = s.scene(m["place"], m["stage"] - 1, m.get("quality", "standard"), m["canvas"], m["asset"], style)
            return s.apply(id, None, filter, amount, quality, say) if filter else m2
        names = s.files(a, m)
        src = a if style else s.find(id, m.get("plain", a["version"]))
        if style:
            pics = []
            for i in range(len(names)):
                say(i, len(names))
                pics += s.sketch(id, style, quality, [i])
        else:
            pics = [load(s.path(src["folder"], f)) for f in names]
            style = m.get("style")
        if filter and filter not in restyle.filters():
            raise Problem(f"No filter '{filter}'. There is: {', '.join(restyle.filters())}")
        wraps = a["kind"] == "scene"
        folder = os.path.dirname(a["folder"])
        for step in ([None, filter] if filter and pics and style != m.get("style") else [filter]):
            done = [restyle.finish(p, step, amount, wraps) for p in pics] if step else pics
            to, v = s.version(folder)
            q = {k: x for k, x in m.items() if k not in ("plain", "filter", "amount", "style")}
            if style:
                q["style"] = style
            if step:
                q.update(filter=step, amount=round(float(amount), 2), plain=plain if style != m.get("style") else src["version"])
            else:
                plain = v
            for f, p in zip(names, done):
                save(s.path(to, f), p[..., :3] if "layers" in m and f == m["layers"][0]["file"] else p)
            if "sheet" in m and m["sheet"] not in names:
                save(s.path(to, m["sheet"]), grid(done, 5 if "tiles" in m else 8)[0])
            if "icon" in m:
                save(s.path(to, m["icon"]), cv2.resize(done[0], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC).clip(0, 1))
            if "bmfont" in m:
                shutil.copy(s.path(a["folder"], m["bmfont"]), s.path(to))
            if "preview" in m:
                save(s.path(to, m["preview"]), stage.stack(dict(zip([l["name"] for l in m["layers"]], done))))
            s.note(a["kind"], id, to, v, q)
        return q

    def atlas(s, metas, name):
        """One picture holding the icons of several items, with a list of where each one is."""
        pics = [load(s.path(a["folder"], m["icon"])) for m in metas for a in s.current() if a["id"] == f"item/{m['asset']}"]
        sheet, cols, rows = grid(pics, 5)
        h, w = pics[0].shape[:2]
        folder, v = s.version(f"atlases/{name}")
        save(s.path(folder, f"{name}.png"), sheet)
        meta = dict(asset=name, type="atlas", sheet=f"{name}.png", columns=cols, rows=rows, frame_size=[w, h], regions={m["asset"]: [i % cols * w, i // cols * h, w, h] for i, m in enumerate(metas)})
        return s.note("atlas", f"atlas/{name}", folder, v, meta)

    def font(s, quality="standard", colour="paper"):
        """Clay letters as a bitmap font: one picture, a BMFont .fnt file (Godot, Unity and others read it) and JSON."""
        size = max(12, int(round(0.40 * s.unit(quality))))
        small, r, rows, x, y, line = 0.78, 0.075, [], 0, 0, int(size * 1.5)
        cells, W = {}, 512 if size < 80 else 1024
        todo = [(l[0], l[2:], 1.0) for l in menus.GLYPHS.split("\n")]
        todo += [(c.lower(), g, small) for c, g, _ in todo if c.isalpha()]
        for c, strokes, k in todo:
            xs = [float(p.split(",")[0]) for st in strokes.split(";") for p in st.strip().lstrip("~").split()]
            wide = (max(xs) - min(0, min(xs))) * k
            sc = Scene()
            sc.smooth = True
            things.paints(sc, s.d["look"]["palette"])
            menus.glyph(sc, strokes, k, r * (0.5 + 0.5 * k) * 1.25, colour)
            pad = 0.17
            w, h = int(np.ceil((wide + 2 * pad) * size)), line
            base = int(round(size * 1.20))
            v = {**s.style(), "outline": 1.6, "look": "painted"}
            img = SPRITE.cutout(shoot.frame(sc, w, h, size, (pad * size + max(0, -min(xs)) * k * size, base), 3), v, 3)
            cells[c] = (img, wide * size)
            if x + w > W:
                x, y = 0, y + h
            rows.append((c, x, y, w, h, wide * size))
            x += w
        H = int(2 ** np.ceil(np.log2(y + line)))
        at = np.zeros((H, W, 4), np.float32)
        for c, x, y, w, h, _ in rows:
            at[y : y + h, x : x + w] = cells[c][0]
        folder, v = s.version("fonts/clay-letters")
        save(s.path(folder, "clay-letters.png"), at)
        gap, pad = int(round(size * 0.20)), int(round(0.17 * size))
        chars = [dict(char=" ", id=32, x=0, y=0, width=0, height=0, xoffset=0, yoffset=0, xadvance=int(size * 0.42))] + [dict(char=c, id=ord(c), x=x, y=y, width=w, height=h, xoffset=-pad, yoffset=0, xadvance=int(round(a)) + gap) for c, x, y, w, h, a in rows]
        with open(s.path(folder, "clay-letters.fnt"), "w", encoding="utf-8") as f:
            f.write(f'info face="Clay Letters" size={size} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=1 aa=1 padding=0,0,0,0 spacing=0,0 outline=0\ncommon lineHeight={line} base={int(round(size * 1.2))} scaleW={W} scaleH={H} pages=1 packed=0 alphaChnl=0 redChnl=0 greenChnl=0 blueChnl=0\npage id=0 file="clay-letters.png"\nchars count={len(chars)}\n')
            f.writelines("char id={id} x={x} y={y} width={width} height={height} xoffset={xoffset} yoffset={yoffset} xadvance={xadvance} page=0 chnl=15\n".format(**c) for c in chars)
        return s.note("font", "font/clay-letters", folder, v, dict(asset="clay-letters", type="bitmap_font", sheet="clay-letters.png", bmfont="clay-letters.fnt", size=size, line_height=line, characters=chars, note="Lower case is drawn as small capitals. This is a picture font, not a TTF."))

    # ---- stages
    def scene(s, place, k=0, quality="standard", size=None, name=None, time_of_day=None):
        if place not in stage.STAGES:
            raise Problem(f"No place called '{place}'. There is: {', '.join(stage.STAGES)}")
        w, h = size or QUALITY[quality]["stage"]
        if not (320 <= w <= 3840 and 180 <= h <= 2160):
            raise Problem("A stage can be 320 x 180 up to 3840 x 2160 pixels.")
        title, t, _ = stage.STAGES[place][k]
        t = time_of_day or t
        theme = None if s.d["look"]["theme"] == "storybook" or stage.THEME_OF[place] == s.d["look"]["theme"] else s.d["look"]["theme"] if place == "forest" else None
        L = stage.render(place, k, w, h, s.d["seed"], STAGE, STAGE.values("stage"), QUALITY[quality]["sfine"], theme, t)
        id = name or f"{place}-{k + 1}"
        folder, v = s.version(f"scenes/{id}")
        layers = []
        for i, (n, _, speed, *_) in enumerate(stage.LAYERS):
            q = L[n]
            if n == "sky":
                q = q[..., :3]
            save(s.path(folder, f"{id}-{i + 1}-{n}.png"), q)
            j = stage.seam(L[n])
            layers.append(dict(name=n, order=i, file=f"{id}-{i + 1}-{n}.png", size=[w, h], scroll_speed=speed, repeats_sideways=j < 2.0, joint=round(j, 2), transparent=n != "sky", in_front_of_player=n == "front"))
        save(s.path(folder, f"{id}-preview.png"), stage.stack(L))
        return s.note("scene", f"scene/{id}", folder, v, dict(asset=id, type="scene", title=title, place=place, stage=k + 1, time_of_day=t, canvas=[w, h], quality=quality, layers=layers, ground_line=round(1 - 1.02 / 8.44, 3), pixels_per_metre=round(h / 8.44, 1), preview=f"{id}-preview.png", empty=True, note="Scroll speeds are suggestions: 1 moves with the ground. ground_line is where feet stand, as a share of the height from the top."))

    def tiles(s, place, quality="standard"):
        u = s.unit(quality)
        T = stage.tiles(place, u, SPRITE, SPRITE.values("storybook"), s.d["seed"])
        folder, v = s.version(f"tiles/{place}")
        for n, q in T.items():
            save(s.path(folder, f"{place}-{n}.png"), q)
        sheet, cols, rows = grid(list(T.values()), 5)
        save(s.path(folder, f"{place}-tiles.png"), sheet)
        return s.note("tiles", f"tiles/{place}", folder, v, dict(asset=f"{place}-tiles", type="tiles", tile_size=u, sheet=f"{place}-tiles.png", columns=cols, rows=rows, tiles={n: dict(file=f"{place}-{n}.png", cell=[i % cols, i // cols]) for i, n in enumerate(T)}, note="One tile is one metre. Tops go over fill. ground_mid, fill and platform_mid repeat."))

    # ---- handing over
    def export(s):
        """Everything current, in one folder and one ZIP that needs no Kloudray to understand."""
        i = 1
        while os.path.exists(s.path("export", f"{s.slug}-pack-{i}.zip")):
            i += 1
        out = s.path("export", f"{s.slug}-pack-{i}")
        items = []
        for a in s.current():
            m = read(s.path(a["meta"]))
            to = re.sub(r"/v\d+$", "", a["folder"])
            shutil.copytree(s.path(a["folder"]), os.path.join(out, to))
            items.append(dict(id=a["id"], kind=a["kind"], folder=to, data=m))
        people = []
        for c in s.d["characters"]:
            q = read(s.path("characters", c, "character.json"))
            os.makedirs(os.path.join(out, "characters", c), exist_ok=True)
            for f in ("reference.png", "turnaround.png", "character.json"):
                shutil.copy(s.path("characters", c, f), os.path.join(out, "characters", c))
            people.append({k: q[k] for k in ("id", "name", "described", "revision", "gear", "animations", "proportions")})
        write(os.path.join(out, "manifest.json"), dict(format="kloudray-pack", format_version=1, project=s.d["name"], look=s.d["look"], characters=people, assets=items))
        from ..studio import play

        try:
            page = play.build(s)
            open(os.path.join(out, "play.html"), "w", encoding="utf-8").write(page)
        except Problem:
            pass  # nothing to play yet
        here = os.path.join(engine.ROOT, "godot")
        shutil.copy(os.path.join(here, "kloudray_pack.gd"), out), shutil.copy(os.path.join(here, "README.md"), os.path.join(out, "README.md"))
        with zipfile.ZipFile(out + ".zip", "w", zipfile.ZIP_DEFLATED) as z:
            for d, _, fs in os.walk(out):
                for f in sorted(fs):
                    p = os.path.join(d, f)
                    z.write(p, os.path.join(s.slug, os.path.relpath(p, out)).replace(os.sep, "/"))
        return out
