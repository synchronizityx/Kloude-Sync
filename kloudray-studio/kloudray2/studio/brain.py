"""Turns what you type into jobs. With a Claude API key it understands anything and can sculpt new things. Without one, or
when Claude cannot be reached, the built-in word list does what it can and says what it did not understand."""

import json, os, re, sys, urllib.error, urllib.request
from ..factory import hero, menus, stage, things, words
from . import creatures

URL = os.environ.get("KLOUDRAY_CLAUDE_URL", "https://api.anthropic.com/v1/messages")
# name: (shown name, dollars per million tokens in, out). Prices from platform.claude.com, January 2027.
MODELS = {"claude-haiku-5-5": ("Haiku 5.5, cheapest", 0.10, 0.50), "claude-sonnet-5-6": ("Sonnet 5.6, better sculptor", 2.0, 10.0), "claude-opus-5-6": ("Opus 5.6, best sculptor", 4.0, 20.0)}
CHOICE = dict(kind=("human", "robot"), hair=("curly", "tufts", "bob", "ponytail", "short", "none"), ears=("none", "cat", "fox", "bunny"), tail=("none", "cat", "fox"), top=("jacket", "coat", "vest", "hoodie", "plain", "none"), hat=("none", "cap", "beanie", "explorer", "wizard", "helmet"), badge=("star", "leaf", "sun", "drop"), goggles=("none", "yes"))
SIZE = dict(height=(0.75, 1.6), head=(0.8, 1.35), width=(0.8, 1.4), legs=(0.8, 1.25), arms=(0.8, 1.2), boots=(0.8, 1.6))
COLOR = "skin hair_color eyes top_color shirt_color legs_color boots_color sole_color hat_color badge_color gloves belt scarf bag cape".split()
OPTIONAL = ("gloves", "belt", "scarf", "bag", "cape")  # a colour, or "none"


class NoAnswer(Exception):
    pass


def house():
    """Where the key lives: a private file in the person's own home folder, never in a project or the program folder."""
    return os.path.join(os.environ.get("KLOUDRAY_HOME") or os.path.join(os.path.expanduser("~"), ".kloudray"), "claude.key")


def _lock(data, lock=True):
    """On Windows the key is encrypted so only this Windows user can read it. Elsewhere the file is private to the user."""
    if os.name != "nt":
        return data
    import ctypes
    from ctypes import wintypes

    class Blob(ctypes.Structure):
        _fields_ = [("n", wintypes.DWORD), ("p", ctypes.POINTER(ctypes.c_char))]

    i, o = Blob(len(data), ctypes.cast(ctypes.create_string_buffer(data, len(data)), ctypes.POINTER(ctypes.c_char))), Blob()
    f = ctypes.windll.crypt32.CryptProtectData if lock else ctypes.windll.crypt32.CryptUnprotectData
    if not f(ctypes.byref(i), None, None, None, None, 0, ctypes.byref(o)):
        raise OSError("Windows could not " + ("lock" if lock else "unlock") + " the key")
    out = ctypes.string_at(o.p, o.n)
    ctypes.windll.kernel32.LocalFree(o.p)
    return out


def key():
    try:
        return _lock(open(house(), "rb").read(), False).decode().strip()
    except (OSError, UnicodeDecodeError):
        return os.environ.get("ANTHROPIC_API_KEY", "").strip()


def keep(k):
    os.makedirs(os.path.dirname(house()), mode=0o700, exist_ok=True)
    fd = os.open(house(), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(_lock(k.strip().encode()))


def forget():
    if os.path.exists(house()):
        os.remove(house())


def ask(body, k, seconds=180):
    """One call to the Claude API. Returns the answer, or raises NoAnswer with a reason a person can act on."""
    r = urllib.request.Request(URL, json.dumps(body).encode(), {"content-type": "application/json", "x-api-key": k, "anthropic-version": "2023-06-01"})
    try:
        with urllib.request.urlopen(r, timeout=seconds) as f:
            return json.load(f)
    except urllib.error.HTTPError as e:
        try:
            m = json.load(e).get("error", {}).get("message", "")
        except ValueError:
            m = ""
        why = {401: "Claude did not accept the key. Paste it again in Connect Claude.", 403: "This key is not allowed to use that model.", 404: "This key cannot use that model. Pick another one in Connect Claude.", 413: "That request was too long.", 429: "Claude says you are going too fast, or the spend limit is reached. Wait a minute.", 529: "Claude is very busy right now. Try again in a moment."}.get(e.code)
        if "credit" in m.lower() or "billing" in m.lower():
            why = "Your API account is out of credit. Add some at platform.claude.com, under Billing."
        raise NoAnswer(why or f"Claude answered with an error ({e.code}). {m[:160]}")
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        raise NoAnswer("Claude could not be reached. Check the internet connection.")


S, N, B = {"type": "string"}, {"type": "number"}, {"type": "boolean"}
L = lambda q: {"type": "array", "items": q}


def thing(**p):
    return {"type": "object", "properties": p, "required": list(p), "additionalProperties": False}


SCHEMA = thing(say=S, jobs=L(thing(do={"type": "string", "enum": ["character", "move", "gear", "drop_gear", "object", "item", "effect", "menu", "scene", "tiles", "font", "atlas", "sculpt"]}, name=S, what=L(S), stage=N, time=S, sculpt_kind={"type": "string", "enum": ["creature", "object", "item", ""]}, flies=B, shapes=L(thing(kind={"type": "string", "enum": list(creatures.KINDS)}, at=L(N), points=L(N), size=L(N), turn=L(N), color=S, glow=B, shine=N, part=S, mirror=B)))))


def manual(p):
    """What Claude needs to know about this program and this project."""
    j = ", ".join
    people = []
    for c in p.d["characters"]:
        q = p.who(c)
        people.append(f"{q['name']} ({'creature, moves: ' + j(creatures.MOVES) if q.get('recipe') else 'person'}; has: {j(q['animations']) or 'no moves yet'}; gear: {j(q['gear']) or 'none'})")
    mine = [f"{k} ({v['recipe']['kind']})" for k, v in p.d.get("recipes", {}).items()]
    return f"""You are the planner inside Kloudray Studio, a program that makes original 2D game art from code: clay puppets, objects and layered stages. Turn the request into jobs. Answer with JSON only. Fill unused keys with "", [], 0 or false.

PROJECT "{p.d['name']}". Characters that exist: {'; '.join(people) or 'none'}. Sculpted things: {j(mine) or 'none'}.

JOBS
- character: a NEW person. name = a fitting short name (invent one if none is given). what = settings as "key=value". Choose everything that matters so the person is distinct. Keys: {j(f"{k} ({'/'.join(v)})" for k, v in CHOICE.items())}; numbers {j(f"{k} {a} to {b}" for k, (a, b) in SIZE.items())}; colours ("#rrggbb" or a name) {j(COLOR)}, where {j(OPTIONAL)} can also be "none"; freckles=yes/no. A child is about height 1.1, an adult 1.35. Give new characters idle, walk and run moves unless asked otherwise.
- move: name = an existing or new character, what = moves. People: {j(hero.MOVES)}. Creatures: {j(creatures.MOVES)}.
- gear / drop_gear: name = a person, what from: {j(things.GEAR)}.
- object: what from: {j(things.OBJECTS)}.   - item: what from: {j(things.ITEMS)}.
- effect: what from: {j(things.EFFECTS)}.   - menu: what from: {j(menus.MENUS)}.
- scene: an empty background. what = [place] from {j(stage.STAGES)}; stage = 1, 2 or 3; time = "" or one of {j(stage.TIMES)}. Three stages = three jobs.
- tiles: what = [place].   - font: nothing else needed.   - atlas: what = items to put on one sheet (also add an item job for each).
- sculpt: anything that is not in the lists above: animals, monsters, vehicles, furniture, food, buildings. name = its name. sculpt_kind = creature (it moves), object (stands on the ground) or item (a pickup, about 0.35 m). Then shapes, 8 to 45 of them.

SCULPTING. Units are metres. y = 0 is the ground, the thing looks toward +x, +z is the side near the viewer. A person is 1.14 m tall. Build it like a clay model: big rounded masses first, overlapping so nothing floats, then face and details. Nothing below y = 0: a round shape standing on the ground has its middle higher than its size. Cute, chunky, readable from far away, 3 to 5 colours.
- ball: at, size [x,y,z half sizes].  block: same, soft edges.  limb: points [x,y,z, ...] as a smooth tube, size = radii along it.  spike: points, size [start radius], ends in a point.  ring: at, size [radius, thickness], lies in the x-y plane.  turn = degrees around x, y, z.
- mirror = true makes the same shape on the far side (z flipped). Use it for legs, arms, wings, ears, eyes, and give those a z above 0. Put things in the middle at z = 0 without mirror.
- part: body, head, jaw, tail, wing, leg1, leg2, arm1 (near), arm2 (far). Whatever a hand holds belongs to that arm. Creatures move by these, each turning where it touches the body, so legs start at the body and go down to y near 0. Eyes belong to the head part, or to body if there is no head.
- Eyes: a white ball, a dark smaller ball pushed slightly toward +x, a tiny glowing white dot. shine 0 to 1. glow only for things that give light.
Example, a bird's head and leg: {{"kind":"ball","at":[0.2,0.5,0],"size":[0.13,0.12,0.12],"part":"head","color":"#e0a93a",...}}, {{"kind":"limb","points":[0,0.25,0.06, 0.02,0.12,0.07, 0.03,0.01,0.07],"size":[0.03,0.02],"part":"leg1","mirror":true,...}}

RULES. Everything must be original: if the request names a character, brand or design that belongs to someone else, make your own different design for the same role, under a new name, and say so. Use an existing character's exact name when the request is about them, and never recreate them. Make only what was asked. say = one short friendly sentence about what you are making, in the user's language."""


def colour(v):
    try:
        return creatures.color(v)
    except creatures.Bad:
        return None


def ready_to_move(jobs):
    """A new person always gets a standing pose, so there is something to see and to play with."""
    for j in [j for j in jobs if j["do"] == "character"]:
        mine = [m["move"] for m in jobs if m["do"] == "move" and m["name"] == j["name"]]
        if "idle" not in mine:
            last = max(i for i, m in enumerate(jobs) if m.get("name") == j["name"] and m["do"] in ("character", "gear"))
            jobs.insert(last + 1, dict(do="move", name=j["name"], move="idle"))
    return jobs


def ground(jobs, p):
    """Every new kind of place also gets its ground and platform pieces, so the game can be played in it."""
    have = {a["id"][6:] for a in p.d["assets"] if a["kind"] == "tiles"} | {j["place"] for j in jobs if j["do"] == "tiles"}
    return jobs + [dict(do="tiles", place=w) for w in dict.fromkeys(j["place"] for j in jobs if j["do"] == "scene") if w not in have]


def whole(v, low, high):
    try:
        return min(max(int(float(v)), low), high)
    except (TypeError, ValueError, OverflowError):
        return low


def tidy(plan, p):
    """Checks every job Claude suggested. Returns (jobs the factory understands, things that were left out and why)."""
    out, lost, new = [], [], set()
    known = {p.who(c)["name"].lower(): p.who(c) for c in p.d["characters"]}
    for j in [j for j in plan.get("jobs") or [] if isinstance(j, dict)][:40]:
        k, name, what = j.get("do"), re.sub(r"[^\w' -]", "", str(j.get("name") or "")).strip()[:30], [str(w).strip()[:60] for w in (j.get("what") if isinstance(j.get("what"), list) else [])][:60]
        if k == "character":
            d = {}
            for w in what:
                a, _, b = w.partition("=")
                a, b = a.strip().lower(), b.strip().lower()
                if a in CHOICE and b in CHOICE[a]:
                    d[a] = "none" if (a, b) == ("top", "plain") else b
                elif a in SIZE and re.fullmatch(r"[\d.]+", b):
                    d[a] = min(max(float(b), SIZE[a][0]), SIZE[a][1])
                elif a in OPTIONAL and b == "none":
                    d[a] = b
                elif a in COLOR and colour(b):
                    d[a] = b if b in hero.COLORS else colour(b)
                elif a == "freckles":
                    d[a] = b in ("yes", "true")
            if name and name.lower() not in known:
                out.append(dict(do="character", name=name, design=d, described=plan.get("asked", "")))
                new.add(name.lower())
        elif k in ("move", "gear", "drop_gear"):
            if name.lower() not in known and name.lower() not in new:
                lost.append(f"I don't know {name or 'who that is for'}")
                continue
            if k == "move":
                c = known.get(name.lower())
                table = creatures.MOVES if (c and c.get("recipe")) or ("c:" + name.lower()) in new else hero.MOVES
                out += [dict(do="move", name=name, move=w) for w in what if w in table]
                lost += [f"{name} can't {w} yet" for w in what if w not in table]
            else:
                g = [w for w in what if w in things.GEAR]
                g and out.append(dict(do="gear", name=name, **{"add" if k == "gear" else "drop": g}))
                lost += [f"{w} is not something people can hold yet" for w in what if w not in things.GEAR]
        elif k in ("object", "item", "effect", "menu"):
            table = dict(object=things.OBJECTS, item=things.ITEMS, effect=things.EFFECTS, menu=menus.MENUS)[k]
            mine = p.d.get("recipes", {})
            out += [dict(do=k, what=w) for w in what if w in table or w in mine]
            lost += [f"no {k} called {w}" for w in what if w not in table and w not in mine]
        elif k in ("scene", "tiles"):
            for w in what:
                if w not in stage.STAGES:
                    lost.append(f"no place called {w}")
                elif k == "tiles":
                    out.append(dict(do=k, place=w))
                else:
                    out.append(dict(do=k, place=w, stage=whole(j.get("stage"), 1, 3) - 1, time=j.get("time") if j.get("time") in stage.TIMES else None))
        elif k == "font":
            out.append(dict(do=k))
        elif k == "atlas":
            have = {a["what"] for a in out if a["do"] == "item"} | {a["id"][5:] for a in p.current() if a["kind"] == "item"}
            w = [q for q in what if q in have]
            w and out.append(dict(do=k, items=w))
        elif k == "sculpt":
            try:
                r = creatures.clean(dict(name=name or "Thing", kind=j.get("sculpt_kind"), flies=j.get("flies"), shapes=j.get("shapes")))
            except (creatures.Bad, TypeError, ValueError) as e:
                lost.append(f"the recipe for {name or 'that'} did not work out ({e})")
                continue
            if r["kind"] == "creature" and r["name"].lower() in known:
                lost.append(f"{r['name']} already exists")
                continue
            out.append(dict(do="sculpt", name=r["name"], recipe=r, described=plan.get("asked", "")))
            r["kind"] == "creature" and new.update({r["name"].lower(), "c:" + r["name"].lower()})
    asked = {(j["name"].lower()) for j in out if j["do"] == "move"}
    extra = [dict(do="move", name=j["name"], move=m) for j in out if j["do"] == "sculpt" and j["recipe"]["kind"] == "creature" and j["name"].lower() not in asked for m in ("idle", "move")]
    return ready_to_move(out) + extra, lost


def think(text, p, model="claude-haiku-5-5", claude=True):
    """(jobs, left out, sentence to show, dollars)."""
    k = key() if claude else ""
    if k:
        body = dict(model=model, max_tokens=16000, system=manual(p), messages=[dict(role="user", content=text)], output_config=dict(format=dict(type="json_schema", schema=SCHEMA), effort="low"))
        a = ask(body, k)
        u = a.get("usage", {})
        cost = (u.get("input_tokens", 0) * MODELS[model][1] + u.get("output_tokens", 0) * MODELS[model][2]) / 1e6
        if a.get("stop_reason") == "refusal":
            return [], [], "Claude would not plan that one. Try describing it differently.", cost
        t = "".join(b.get("text", "") for b in a.get("content", []) if b.get("type") == "text")
        try:
            plan = json.loads(t[t.index("{") : t.rindex("}") + 1])
        except ValueError:
            raise NoAnswer("Claude's plan was cut off. Ask for fewer things at once." if a.get("stop_reason") == "max_tokens" else "Claude's plan could not be read. Try again.")
        if not isinstance(plan, dict):
            raise NoAnswer("Claude's plan could not be read. Try again.")
        plan["asked"] = text.strip()[:500]
        jobs, lost = tidy(plan, p)
        return ground(jobs, p), lost, str(plan.get("say") or "")[:300], cost
    jobs, lost = words.understand(text, [p.who(c)["name"] for c in p.d["characters"]])
    jobs = ready_to_move(jobs)
    low = text.lower()
    for n, r in creatures.READY.items():  # the few creatures that need no AI
        if re.search(rf"\b{n}s?\b", low):
            m = re.search(r"\b(?:named|called|[Nn]ame (?:him|her|it))\s+([A-Z][\w']*)", text)
            name = m[1] if m else r["name"]
            jobs = [j for j in jobs if not (j["do"] in ("character", "move", "gear") and j.get("name") == name)]
            if not p.who(name):
                jobs.append(dict(do="sculpt", name=name, recipe=creatures.clean({**r, "name": name}), described=text.strip()))
            mv = [w for w, q in (("attack", r"attack|bite|fight"), ("hurt", r"hurt|hit")) if re.search(q, low)]
            jobs += [dict(do="move", name=name, move=w) for w in (["idle", "move"] if not p.who(name) else []) + mv]
            lost = [w for w in lost if words.one(w) != n]
    return ground(jobs, p), [f"I don't know the word \"{w}\"" for w in lost], "", 0.0
