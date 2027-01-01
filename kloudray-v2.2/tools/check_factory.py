#!/usr/bin/env python3
"""Self-test of the asset factory, in a throwaway folder. Every step that matters runs as a separate program, so nothing can be
"remembered" in memory.      python3 tools/check_factory.py"""
import glob, hashlib, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
tmp = tempfile.TemporaryDirectory()
os.environ["KLOUDRAY_PROJECTS"] = tmp.name
import numpy as np
from kloudray2.factory import hero, words
from kloudray2.factory.project import Project, load, read, same

bad = 0


def say(ok, what):
    global bad
    bad += not ok
    print(("ok    " if ok else "FAIL  ") + what, flush=True)


def run(*a):
    r = subprocess.run([sys.executable, os.path.join(HERE, "factory.py"), *a], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


D = os.path.join(tmp.name, "test-game")
files = lambda: {f: hashlib.md5(open(f, "rb").read()).hexdigest() for f in glob.glob(D + "/**/*.png", recursive=True)}

# ---- understanding
j, lost = words.understand("Create a little explorer named Milo who can run and jump. Give me a beautiful forest stage with layered backgrounds, some coins, a door, and a treasure chest.")
say([q["do"] for q in j] == ["character", "move", "move", "scene", "object", "object", "item"] and not lost, "understands the acceptance sentence")
j, _ = words.understand("Make Milo perform a backflip.", ["Milo"])
say(j == [dict(do="move", name="Milo", move="backflip")], "a known name means the saved character, not a new one")
say(words.understand("Draw a dragon")[1] == ["dragon"], "says which words it does not know")
j, _ = words.understand("Generate a fantasy inventory pack containing ten original items.")
say(sum(q["do"] == "item" for q in j) == 10 and j[-1]["do"] == "atlas", "ten items means ten items and an atlas")

# ---- the body never changes length
L = []
for m, (make, *_) in hero.MOVES.items():
    for p in make():
        J = hero.skeleton(hero.design("Milo"), p)
        L.append([np.linalg.norm(J["elL"] - J["shL"]), np.linalg.norm(J["wrR"] - J["elR"]), np.linalg.norm(J["knL"] - J["hpL"]), np.linalg.norm(J["anR"] - J["knR"])])
say(np.ptp(np.array(L), axis=0).max() < 1e-9, f"arms and legs keep their exact length in all {len(L)} poses of {len(hero.MOVES)} moves")

# ---- persistence: every line here is a new program
run("new", "Test Game")
c, t = run("Create an explorer named Milo with a red jacket, blue backpack and oversized boots who can run", "--quality", "draft")
say(c == 0 and os.path.exists(D + "/characters/milo/run/v1/milo-run-sheet.png"), "creates a character and a run")
before = files()
c, t = run("Make Milo perform a backflip", "--quality", "draft")
after = files()
say(c == 0 and all(after.get(k) == v for k, v in before.items()), "after a restart: new move added, every earlier picture untouched")
c, t = run("check", "Milo")
say(c == 0, "after a restart: " + t.strip())
m = read(D + "/characters/milo/backflip/v1/milo-backflip.json")
F = [load(f"{D}/characters/milo/backflip/v1/{f}") for f in m["frames"]]
r = [load(f"{D}/characters/milo/run/v1/{f}") for f in read(D + "/characters/milo/run/v1/milo-run.json")["frames"]]
say(len({f.shape for f in F + r}) == 1 and list(F[0].shape[1::-1]) == m["frame_size"], "old and new moves share one frame size and pivot")
say(all(f[0].max() == f[-1].max() == f[:, 0].max() == f[:, -1].max() == 0 and 0.03 < (f[..., 3] > 0.5).mean() < 0.5 for f in F + r), "every frame is see-through around the character and not cut off")
sheet = load(f"{D}/characters/milo/backflip/v1/{m['sheet']}")
w, h = m["frame_size"]
say(all(np.array_equal(sheet[i // m["columns"] * h :][:h, i % m["columns"] * w :][:, :w], f) for i, f in enumerate(F)), "the sheet holds exactly the single frames, in order")
def mix(f):  # share of each of Milo's own colours
    px = f[f[..., 3] > 0.9][:, :3]
    px = px / (px.max(1, keepdims=True) + 0.05)
    keys = np.array([[1, 0.16, 0.14], [0.16, 0.42, 1], [1, 0.62, 0.42]])
    return np.array([(np.abs(px - k).sum(1) < 0.45).mean() for k in keys])
say(all((mix(f) > 0.01).all() for f in [F[0], F[1], F[-1], *r]), "red jacket, blue backpack and skin are there in the standing and running frames")
run("move", "Milo", "run", "--quality", "draft")
a, b = (load(f"{D}/characters/milo/run/v{i}/milo-run-sheet.png") for i in (1, 2))
say(np.array_equal(a, b), "asking for the same move twice gives the same pixels, saved as version 2 beside version 1")
c, t = run("Give Milo a skateboard")
q = read(D + "/characters/milo/character.json")
say(c == 0 and q["gear"] == ["skateboard"] and q["revision"] == 2 and run("check", "Milo")[0] == 0, "gear is added as a new revision, the person stays the same")
c, t = run("character", "Milo")
say(c != 0 and "already exists" in t, "refuses to replace somebody who exists")

# ---- damage
p = D + "/characters/milo/character.json"
good = open(p).read()
n = len(glob.glob(D + "/characters/milo/*/v*"))
open(p, "w").write(good.replace('"boots": 1.45', '"boots": 1.0'))
c, t = run("move", "Milo", "jump", "--quality", "draft")
say(c != 0 and "design was changed" in t and len(glob.glob(D + "/characters/milo/*/v*")) == n, "a changed design is noticed and nothing is made")
open(p, "w").write(good[:200])
c, t = run("move", "Milo", "jump", "--quality", "draft")
say(c != 0 and "Damaged file" in t and "Traceback" not in t, "a damaged file gives a clear message")
open(p, "w").write(good)
os.rename(D + "/characters/milo/reference.png", D + "/r.png")
c, t = run("check", "Milo")
say(c != 0 and "Missing or damaged picture" in t and "Traceback" not in t, "a missing reference picture gives a clear message")
os.rename(D + "/r.png", D + "/characters/milo/reference.png")

# ---- things and stages
c, t = run("object", "door", "chest", "crate", "--quality", "draft")
c2, t2 = run("item", "coin", "gem", "--quality", "draft")
c3, t3 = run("menu", "panel", "button", "--quality", "draft")
say(c == c2 == c3 == 0, "objects, pickups and menu parts")
c, t = run("A three stage forest", "--quality", "draft")
S = [read(f"{D}/scenes/forest-{i}/v1/forest-{i}.json") for i in (1, 2, 3)] if c == 0 else []
say(len(S) == 3 and all(len(s["layers"]) == 5 for s in S), "three forest stages with five layers each")
for s in S[:1]:
    pics = [load(f"{D}/scenes/{s['asset']}/v1/{l['file']}") for l in s["layers"]]
    say(all([q.shape[1], q.shape[0]] == s["canvas"] for q in pics), f"layers are exactly {s['canvas'][0]} x {s['canvas'][1]}")
    say(pics[0][..., 3].min() == 1 and all(0.02 < (q[..., 3] < 0.05).mean() < 0.99 for q in pics[1:]), "the sky is solid, the other layers are see-through")
    say(all(l["repeats_sideways"] for l in s["layers"]), "layers repeat sideways (joint against normal columns: " + ", ".join(str(l["joint"]) for l in s["layers"]) + ")")
    say(pics[4][int(0.25 * len(pics[4])) : int(0.72 * len(pics[4])), :, 3].max() < 0.05, "the front layer keeps the play area clear")
P = [load(f"{D}/scenes/{s['asset']}/v1/{s['preview']}")[..., :3] for s in S]
say(len(P) == 3 and min(np.abs(P[a] - P[b]).mean() for a, b in ((0, 1), (1, 2), (0, 2))) > 0.05, "the three stages are really different pictures")

# ---- export
e1, e2 = (run("export")[0] for _ in range(2))
Z = [sorted(glob.glob(f"{D}/export/test-game-pack-{i}/**/*", recursive=True)) for i in (1, 2)]
rel = [{os.path.relpath(f, f"{D}/export/test-game-pack-{i + 1}"): hashlib.md5(open(f, "rb").read()).hexdigest() for f in z if os.path.isfile(f)} for i, z in enumerate(Z)]
say(e1 == e2 == 0 and rel[0] == rel[1] and len(rel[0]) > 40, f"two exports are identical ({len(rel[0])} files)")
M = read(f"{D}/export/test-game-pack-1/manifest.json")
say(all(os.path.exists(f"{D}/export/test-game-pack-1/{a['folder']}/{f}") for a in M["assets"] for f in a["data"].get("frames", []) + [l["file"] for l in a["data"].get("layers", [])]), "every file in the manifest is in the pack")
print("\nALL GOOD" if not bad else f"\n{bad} PROBLEM(S)")
sys.exit(bool(bad))
