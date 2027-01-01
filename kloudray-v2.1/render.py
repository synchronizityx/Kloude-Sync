#!/usr/bin/env python3
"""KLOUDRAY V2.1: render a scene in any style.

  python3 render.py --list                                      styles, presets and levers
  python3 render.py scenes/p02_kite_town.py                     the look the scene asks for
  python3 render.py scenes/p02_kite_town.py  --style comic --preset noir --set ink=1.4 hatch=0.8
  python3 render.py scenes/x.py --style pixel --quality draft   fast preview
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kloudray2 import engine


def pairs(items, where):
    out = {}
    for q in items or []:
        if "=" not in q:
            raise SystemExit(f"{where}: write lever=value, not '{q}'")
        k, v = q.split("=", 1)
        out[k] = v
    return out


def one_filter(q):
    """grain   or   grain/heavy   or   grain/heavy:amount=0.4,size=2"""
    head, _, rest = q.partition(":")
    name, _, preset = head.partition("/")
    return {"name": name, "preset": preset or None, "levers": pairs([x for x in rest.split(",") if x], name)}


def describe():
    for kind, group in (("styles", engine.styles()), ("filters", engine.filters())):
        yield kind, {
            n: {
                "title": p.title, "about": p.about, "default_preset": p.default,
                "presets": {k: dict(v) for k, v in p.presets.items()},
                "levers": {k: {"default": l.default, "range": l.range(), "help": l.help} for k, l in p.levers.items()},
            }
            for n, p in group.items()
        }


def show():
    for kind, group in describe():
        print(f"\n{kind.upper()}" + ("" if group else "\n  none built yet (the slot is ready, see kloudray2/filters/_template.py)"))
        for n, p in group.items():
            print(f"\n  {n}  -  {p['title']}: {p['about']}")
            if p["presets"]:
                print(f"    presets: {', '.join(k + (' (default)' if k == p['default_preset'] else '') for k in p['presets'])}")
            for k, l in p["levers"].items():
                print(f"    {k:<11} {l['range']:<28} {l['help']}")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("scene", nargs="?")
    a.add_argument("--style"), a.add_argument("--preset")
    a.add_argument("--set", nargs="+", metavar="LEVER=VALUE")
    a.add_argument("--filter", action="append", metavar="NAME[/PRESET][:LEVER=VALUE,...]")
    a.add_argument("--quality", choices=["draft", "good", "best"], default="good")
    a.add_argument("--spp", type=int, help="light samples per pixel, instead of the quality's own number")
    a.add_argument("--look", help="use a saved look (.json)"), a.add_argument("--save-look", help="save this look to a .json file")
    a.add_argument("--seed", type=int, default=1), a.add_argument("--out")
    a.add_argument("--list", action="store_true"), a.add_argument("--json", action="store_true", help="with --list: machine-readable, for a future GUI")
    o = a.parse_args()
    if o.list:
        print(json.dumps(dict(describe()), indent=1)) if o.json else show()
        return
    if not o.scene:
        a.error("give a scene file, or use --list")
    look = {}
    if o.look:
        look = json.load(open(o.look, encoding="utf-8"))
    elif not o.style:
        look = dict(getattr(engine.load_scene(o.scene), "LOOK", {}))
    if o.style:
        look = {"style": o.style}
    look.setdefault("style", "none")
    if o.preset:
        look["preset"] = o.preset
    look["levers"] = {**look.get("levers", {}), **pairs(o.set, "--set")}
    if o.filter:
        look["filters"] = [one_filter(q) for q in o.filter]
    if o.save_look:
        json.dump(look, open(o.save_look, "w", encoding="utf-8"), indent=1)
        print("saved look:", o.save_look)
    engine.make(o.scene, look, o.quality, o.out, o.seed, o.spp)


if __name__ == "__main__":
    main()
