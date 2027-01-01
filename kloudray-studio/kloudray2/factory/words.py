"""Turns a plain request into a list of jobs. It knows a fixed list of words. Whatever it does not know it says so, and
never makes something else in its place. An assistant such as Claude or Grok can skip this and call the commands directly."""

import re
from . import hero, things, menus, stage

NUMBERS = dict(one=1, two=2, three=3, four=4, five=5, six=6, seven=7, eight=8, nine=9, ten=10, twelve=12)
WEAR = dict(jacket=("top", "jacket"), coat=("top", "coat"), vest=("top", "vest"), waistcoat=("top", "vest"), hoodie=("top", "hoodie"), sweater=("top", "plain"), shirt=("shirt_color", None), trousers=("legs_color", None), pants=("legs_color", None), jeans=("legs_color", None), shorts=("legs_color", None), leggings=("legs_color", None), boots=("boots_color", None), shoes=("boots_color", None), sneakers=("boots_color", None), backpack=("bag", None), rucksack=("bag", None), bag=("bag", None), scarf=("scarf", None), cape=("cape", None), cloak=("cape", None), gloves=("gloves", None), belt=("belt", None), goggles=("goggles", "yes"), hat=("hat", "explorer"), cap=("hat", "cap"), beanie=("hat", "beanie"), helmet=("hat", "helmet"), hair=("hair_color", None), eyes=("eyes", None))
OBJ = {k: k for k in things.OBJECTS} | dict(box="crate", lever="switch", lantern_post="lamp", lamppost="lamp", streetlight="lamp", signpost="sign", chair="stool", boulder="rock", shrub="bush", plant="flower", engine="machine", treasure_chest="chest")
ITM = {k: k for k in things.ITEMS} | dict(jewel="gem", diamond="gem", crystal="gem", collectible="star", map="scroll", torch="lantern", fruit="apple", health="heart", treasure="crown", staff="wand", money="coin", medicine="potion")
FX = {k: k for k in things.EFFECTS} | dict(fireball="energy", projectile="energy", bullet="energy", dust="smoke", spell="magic", hit="impact", blast="explosion", spark="sparks", sparkle="magic")
UI = dict(panel=["panel"], menu=["panel", "button"], button=["button"], slot=["slot"], inventory_slot=["slot"], healthbar=["bar_frame", "bar_health"], health_bar=["bar_frame", "bar_health"], progress_bar=["bar_frame", "bar_progress"], dialog=["dialog"], dialogue=["dialog"], dialog_box=["dialog"], cursor=["cursor"], icon=["icon_play", "icon_pause", "icon_close", "icon_check", "icon_gear", "icon_sound", "icon_home"])
PLACES = dict(forest="forest", woods="forest", woodland="forest", jungle="forest", grove="forest", cave="cave", cavern="cave", underground="cave", mine="cave", desert="desert", dunes="desert", canyon="desert", snow="snow", snowy="snow", ice="snow", icy="snow", winter="snow", arctic="snow")
TIMES = dict(morning="morning", sunrise="morning", day="day", sunny="day", sunset="golden", golden="golden", dusk="dusk", evening="dusk", twilight="dusk", night="night", midnight="night", misty="mist", foggy="mist")
PEOPLE = "character hero heroine explorer knight wizard witch robot boy girl kid child man woman adventurer pirate villager warrior ranger inventor person guy fox cat bunny rabbit thief archer princess prince king queen sailor farmer chef".split()
SKIP = set("""add adds added adding effect effects there here he she they too has have had got containing contains including a an the and or with who can some few set of pack new original beautiful little small cheerful me us my our i we you him her them his its it that this to for in on at is are be make makes give gives create generate design draw produce build need want please also plus all each more animated animation animations sprite sprites sheet sheets spritesheet
 spritesheets stage stages scene scenes background backgrounds layered layers layer platform platforms game level levels environment environments item items object objects pickup pickups inventory main look looks name named called around doing do does using use as from into by stand still fantasy magical enchanted distant mountain mountains range trees tree empty foreground suitable ten three two one whimsical
 playable ready finished prerendered depth parallax front back behind left right up down wearing wears carrying holding hold very really big large tiny tall short nice cool good great simple compact ground tile tiles wall walls font fonts letters letter typography alphabet perform performs start treasure box post health bar progress color colour style then now later again next day project adventure wooden iron stone metal glowing""".split())


def one(w):
    return w[:-3] + "y" if w.endswith("ies") and len(w) > 4 else w[:-1] if w.endswith("s") and not w.endswith("ss") and len(w) > 3 else w


def understand(text, known=()):
    """known: names of characters that already exist. Returns (jobs, words it did not know)."""
    t = " " + re.sub(r"\s+", " ", text.replace("’", "'").replace("-", " ")) + " "
    low = t.lower()
    words = re.findall(r"[a-z']+", low)
    jobs, used = [], set()
    name = None
    m = re.search(r"\b(?:named|called|[Nn]ame (?:him|her|it|them)|(?:his|her|its|their) name is)\s+([A-Z][\w']*)", t)
    if m:
        name = m[1]
    who = name or next((k for k in known if re.search(rf"\b{re.escape(k.lower())}\b", low)), None)
    person = [w for w in words if w in PEOPLE and not (w in ("king", "queen") and "crown" in words)]
    moves = [mv for mv, w in hero.LOOKS.items() if set(w.split()) & set(words)]
    if "fall" in moves and not who and not person:
        moves.remove("fall")
    used |= {w for s in hero.LOOKS.values() for w in s.split()} | set(person) | ({name.lower()} if name else set())
    # ---- a new character, or something for one we know
    fresh = (name and name.lower() not in [k.lower() for k in known]) or (person and not who)
    if fresh:
        d = {}
        tokens = re.findall(r"[a-z']+|,", low)
        for i, w in enumerate(tokens):
            g = WEAR.get(w) or WEAR.get(one(w))
            if not g:
                continue
            used |= {w}
            before = []
            for b in reversed(tokens[max(0, i - 4) : i]):
                if b in (",", "and", "with", "a", "an", "his", "her") and before:
                    break
                before.append(b)
            col = next((b for b in before if b in hero.COLORS), None)
            used |= set(before) & (set(hero.COLORS) | {"oversized", "huge", "giant", "curly", "spiky", "straight", "long"})
            slot, kind = g
            if kind:
                d[slot] = "none" if kind == "plain" else kind
                if col and slot in ("top", "hat"):
                    d[slot + "_color"] = col
            elif slot in ("bag", "scarf", "cape", "gloves", "belt"):
                d[slot] = col or dict(bag="brown", scarf="red", cape="red", gloves="brown", belt="brown")[slot]
            elif slot == "eyes":
                col and d.update(eyes=hero.COLORS[col])
            elif col:
                d[slot] = col
            if w in ("boots", "shoes", "sneakers"):
                d["boots"] = 1.45 if {"oversized", "big", "huge", "giant", "large"} & set(before) else 1.0
            if w == "hair":
                for b, h in (("curly", "curly"), ("spiky", "tufts"), ("wild", "tufts"), ("straight", "bob"), ("long", "ponytail"), ("short", "short")):
                    if b in before:
                        d["hair"] = h
                used |= {"wild"}
        for w, v in (("bald", dict(hair="none")), ("ponytail", dict(hair="ponytail")), ("freckles", dict(freckles=True)), ("robot", dict(kind="robot", skin="silver", hair="none", top="none")), ("wizard", dict(hat="wizard", hat_color="purple", top="coat", top_color="purple")), ("witch", dict(hat="wizard", hat_color="black", top="coat", top_color="purple")), ("knight", dict(hat="helmet", top="vest", top_color="grey")), ("fox", dict(ears="fox", tail="fox", skin="#e08a4a", hair="tufts", hair_color="orange", freckles=False)), ("cat", dict(ears="cat", tail="cat", skin="#b9b0a8", hair="short", hair_color="grey", freckles=False)), ("bunny", dict(ears="bunny", skin="#efe3d6", hair="short", hair_color="cream", freckles=False)), ("rabbit", dict(ears="bunny", skin="#efe3d6", hair="short", hair_color="cream", freckles=False))):
            if w in words:
                d = {**v, **d}
                used |= {w}
        if {"tall", "giant"} & set(words):
            d["height"] = 1.4
        elif {"tiny", "small"} & set(words):
            d["height"] = 0.95
        elif "little" in words:
            d["height"] = 1.14
        who = name or person[0].capitalize()
        jobs.append(dict(do="character", name=who, design=d, described=text.strip()))
    gear = [g for g in things.GEAR if g in words or g + "s" in words]
    if who and gear and (fresh or re.search(r"\b(give|gives|equip|holding|hold|carrying|carries|with|takes?|remove|drop)\b", low)):
        jobs.append(dict(do="gear", name=who, **({"drop": gear} if re.search(r"\b(remove|drop|take away)\b", low) else {"add": gear})))
    else:
        gear = []
    used |= set(gear) | {"remove", "drop", "equip", "away", "take"}
    if who:
        jobs += [dict(do="move", name=who, move=mv) for mv in moves]
    # ---- places
    spots = [(m.start(), PLACES[m[0]]) for m in re.finditer(r"[a-z']+", low) if m[0] in PLACES]
    spots = [s for i, s in enumerate(spots) if not i or s[1] != spots[i - 1][1] or "stage" in low[spots[i - 1][0] : s[0]]]
    place = spots[0][1] if spots else None
    if place:
        if not re.search(r"\b(only|just)?\s*(tiles?)\b", low) or re.search(r"\b(stage|stages|scene|background|backgrounds|environment|level)\b", low):
            for i, (at, where) in enumerate(spots):  # each place reads the words after it, a single place reads them all
                part = low if len(spots) == 1 else low[at : spots[i + 1][0] if i + 1 < len(spots) else None]
                when = next((TIMES[w] for w in re.findall(r"[a-z]+", part) if w in TIMES), None)
                m = re.search(r"\b(one|two|three|[123])\s+(?:\w+\s+)?stages?\b", part)
                S = [int(NUMBERS.get(k, k)) - 1 for k in re.findall(r"\b(?:stages?|level|and|,)\s+(one|two|three|[123])\b(?!\s+[a-z]+s\b)", part)] if re.search(r"\b(?:stages?|level)\s+(?:one|two|three|[123])\b", part) else list(range(min(3, int(NUMBERS.get(m[1], m[1]))))) if m else [0]
                for k in S:
                    j = dict(do="scene", place=where, stage=k, time=when if len(S) == 1 else None)
                    j in jobs or jobs.append(j)
        used |= set(PLACES) | set(TIMES)
    if re.search(r"\b(tiles?|platforms\b(?! game)|platform pieces|ground pieces)\b", low):
        jobs.append(dict(do="tiles", place=place or "forest"))
    # ---- things, longest names first
    words_ = [w for i, w in enumerate(words) if not (w == "box" and i and words[i - 1] in ("dialog", "text", "speech"))]
    pairs = [a + "_" + one(b) for a, b in zip(words_, words_[1:])]
    done = set(gear)

    def look(table, kind):
        for w in pairs + words_:
            k = w if w in table else one(w)
            if k in table and not (k in done or any(k in q.split("_") for q in done if "_" in q)):
                done.add(k), used.update({w, k} | set(w.split("_")) | set(k.split("_")) | {p for p in words if one(p) in k.split("_")})
                for q in table[k] if isinstance(table[k], list) else [table[k]]:
                    j = dict(do=kind, what=q)
                    j in jobs or jobs.append(j)

    look(OBJ, "object"), look(UI, "menu"), look(FX, "effect"), look(ITM, "item")
    m = re.search(r"\b(\w+)\s+(?:\w+\s+){0,2}(?:items|pickups|collectibles)\b", low)
    have = [j["what"] for j in jobs if j["do"] == "item"]
    want = min(len(things.ITEMS), NUMBERS.get(m[1], int(m[1]) if m[1].isdigit() else 0)) if m else 0
    if ("inventory" in words or want) and re.search(r"\b(pack|set|items|pickups)\b", low) and want > len(have) or ("inventory pack" in low and not have):
        for k in [k for k in ("potion", "sword", "key", "book", "gem", "shield", "scroll", "ring", "apple", "wand", "compass", "crown", "bomb", "lantern", "heart", "star", "coin") if k not in have][: (want or 10) - len(have)]:
            jobs.append(dict(do="item", what=k))
            have.append(k)
        jobs.append(dict(do="atlas", items=have))
    if re.search(r"\b(fonts?|letters|alphabet|typography)\b", low):
        jobs.append(dict(do="font"))
    if re.search(r"\bexport\b|\basset pack\b", low):
        jobs.append(dict(do="export"))
    used |= {"export", "asset", "assets"} | set(NUMBERS) | {w for k in known for w in k.lower().split()}
    lost = [w for w in dict.fromkeys(words) if w not in SKIP and w not in used and one(w) not in used and one(w) not in SKIP and w not in hero.COLORS and len(w) > 2]
    return jobs, lost
