#!/usr/bin/env python3
"""Uses Kloudray Studio the way people do, and the way they should not, and checks what happens. About 5 minutes.
python3 tools/check_studio.py [the start file]      for example   tools\\check_studio.py start-studio.bat
It works in a throwaway folder and talks to a stand-in for Claude, so it costs nothing and touches none of your games."""

import glob, hashlib, io, json, os, re, shutil, signal, subprocess, sys, tempfile, threading, time, urllib.error, urllib.request, zipfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tools", "claude"))
import stand_in

BOX = os.path.join(tempfile.mkdtemp(prefix="qa-"), "Zoë's games")  # a folder with an accent, a space and an apostrophe
os.makedirs(BOX)
api = stand_in.ThreadingHTTPServer(("127.0.0.1", 0), stand_in.Api)
threading.Thread(target=api.serve_forever, daemon=True).start()
ENV = {**os.environ, "KLOUDRAY_PROJECTS": os.path.join(BOX, "Kloudray"), "KLOUDRAY_HOME": os.path.join(BOX, "mine"), "KLOUDRAY_CLAUDE_URL": f"http://127.0.0.1:{api.server_port}/v1/messages", "TMPDIR": BOX, "TEMP": BOX, "TMP": BOX}
ENV.pop("ANTHROPIC_API_KEY", None)
GAMES, KEY = ENV["KLOUDRAY_PROJECTS"], "sk-ant-good-" + "q" * 30
cmd = sys.argv[1:] or [sys.executable, os.path.join("app", "server.py")]
APP = bool(sys.argv[1:]) and not cmd[0].endswith((".bat", ".command", ".sh"))  # the packed app, without any Python of its own to borrow
bad, seen = 0, 0
sys.stdout.reconfigure(errors="replace")


def give_up():
    time.sleep(1800)
    print("FAIL  the whole test took over 30 minutes", flush=True)
    os._exit(1)


threading.Thread(target=give_up, daemon=True).start()


def say(ok, what):
    global bad
    bad += not ok
    print(("ok    " if ok else "FAIL  ") + what, flush=True)
    return ok


def start(quiet=False):
    global p, home, key, seen
    seen = 0
    p = subprocess.Popen([*cmd, "--no-window"], cwd=HERE, stdout=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", env=ENV, shell=os.name == "nt" and cmd[0].endswith(".bat"), start_new_session=os.name != "nt")
    for line in p.stdout:
        quiet or print("      |", line.rstrip())
        if m := re.search(r"(http://127\S+)/\?key=(\S+)", line):
            home, key = m[1], m[2]
            threading.Thread(target=lambda f=p.stdout: f.read(), daemon=True).start()
            return
    raise SystemExit("FAIL  Kloudray Studio did not start")


def end():
    if os.name == "nt":
        subprocess.run(["taskkill", "/f", "/t", "/pid", str(p.pid)], capture_output=True)
    else:
        os.killpg(p.pid, signal.SIGINT)
    p.wait(20)


def ask(path, body=None, key_=None, raw=None):
    r = urllib.request.Request(home + path, raw if raw is not None else json.dumps(body).encode() if body is not None else None, {"X-Key": key if key_ is None else key_})
    try:
        with urllib.request.urlopen(r, timeout=90) as f:
            b = f.read()
            return f.status, json.loads(b) if "json" in f.headers["Content-Type"] else b
    except urllib.error.HTTPError as e:
        b = e.read()
        return e.code, json.loads(b) if b[:1] == b"{" else b


act = lambda path, **b: ask("/api/" + path, b)[1]
state = lambda: ask("/api/state")[1]
game = lambda: state()["project"]
find = lambda id: next((a for a in game()["assets"] if a["id"] == id), None)


def wait(most=900):
    """Until everything in line is done. Returns what was said, in words."""
    global seen
    out, t = [], time.time()
    while True:
        n = ask(f"/api/now?since={seen}")[1]
        for l in n["log"]:
            seen = max(seen, l["n"])
            out.append(f"{l['kind']}: {l['text']}")
        if not n["now"] and not n["waiting"]:
            return out
        if time.time() - t > most:
            say(False, f"took too long: {n['now']}")
            return out
        time.sleep(0.15)


def tell(text):
    r = act("say", text=text)
    return [r["error"]] if "error" in r else wait()


def looks(id):
    """The exact picture of an asset right now."""
    return hashlib.sha256(ask(f"/game/{game()['id']}/{find(id)['picture']}")[1]).hexdigest()


def tree(d):
    return {os.path.relpath(f, d): hashlib.sha256(open(f, "rb").read()).hexdigest() for f in glob.glob(d + "/**", recursive=True) if os.path.isfile(f)}


def tried(**q):
    act("try", **q)
    wait()
    return ask("/api/now")[1]["tried"]


has = lambda out, *w: any(all(x.lower() in l.lower() for x in w) for l in out)

try:
    # ---- opening
    start()
    st = state()
    say(st["project"] and st["project"]["name"] == "Milo's Adventure", "first start opens with the example game")
    milo = tree(os.path.join(GAMES, st["project"]["id"]))
    say(len(st["styles"]) >= 16 and len(st["filters"]) >= 11 and not st["claude"]["connected"], f"lists {len(st['styles'])} styles and {len(st['filters'])} filters, and says Claude is not connected")
    pics = [c["picture"] for c in game()["characters"]] + [a["picture"] for a in game()["assets"]] + [l["file"] for a in game()["assets"] for l in a.get("layers", [])]
    miss = [f for f in pics if not (r := ask(f"/game/{st['project']['id']}/{f}"))[0] == 200 or r[1][:4] != b"\x89PNG"]
    say(not miss, f"all {len(pics)} pictures of the example load" + str(miss or ""))
    code, page = ask("/play")
    d = json.loads(re.search(rb"const D = (\{.*?\});\n", page)[1])
    say(code == 200 and d["you"]["name"] == "Milo" and len(d["stages"]) >= 3 and len(d["beasts"]) >= 4, f"the example is playable: {len(d['stages'])} stages, {len(d['beasts'])} creatures, {len(d['friends'])} friend, {len(page) / 1e6:.1f} MB")
    mine = next((f for f in (os.path.join(HERE, ".venv", "Scripts", "python.exe"), os.path.join(HERE, "python.nosync", "bin", "python3")) if os.path.exists(f)), sys.executable)
    two = subprocess.run([*(cmd if APP else [mine, os.path.join("app", "server.py")]), "--no-window"], cwd=HERE, env=ENV, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
    say("already open" in two.stdout and home in two.stdout, "starting it twice shows the one that is open")

    probe = "import sys; sys.path.insert(0, '.')\nfrom kloudray2.factory.project import Project\np = Project('milo-s-adventure')\nfor c in p.d['characters']:\n    r = p.check(p.who(c)); print(c, r['shape'], r['colour'], r['same'])"
    r = [l.split() for l in subprocess.run([mine, "-c", probe], cwd=HERE, env=ENV, capture_output=True, text=True).stdout.splitlines()]
    say(len(r) == len(game()["characters"]) and all(q[3] == "True" for q in r), "everybody in the example, drawn again on this computer, matches the saved picture: " + ", ".join(f"{a} {b}% ({c})" for a, b, c, _ in r))

    # ---- locked doors
    say(all(ask(q, key_="wrong")[0] == 403 for q in ("/", "/api/state", "/play", f"/game/{st['project']['id']}/{pics[0]}")) and ask("/api/say", dict(text="hi"), key_="")[0] == 403, "refuses anyone without the page key")
    say(all(ask(q)[0] == 404 for q in ("/game/../mine/settings.json", "/game/..%2Fmine%2Fclaude.key", "/game/milo-s-adventure/project.json", "/try/../x.png", "/app/server.py")), "hands out game pictures and nothing else")
    odd = [ask("/api/" + w, raw=b) for w, b in (("say", b"{"), ("say", b"[]"), ("say", b'{"text": ""}'), ("use", b'{"id": "milo-run", "version": 99}'), ("use", b"{}"), ("try", b'{"id": "milo-run", "style": "nope"}'), ("try", b'{"id": "nope", "style": "ink"}'), ("apply", b'{"id": "milo-run", "style": "ink", "scope": "everyone"}'), ("apply", b'{"id": "milo-run", "filter": "sepia", "amount": "lots", "scope": "one"}'), ("move", b'{"id": "milo", "move": "fly"}'), ("open", b'{"id": "../.."}'), ("new", b'{"name": "  "}'), ("new", b'{"name": "Milo\'s Adventure"}'), ("key", b'{"key": "hello"}'), ("nonsense", b"{}"))]
    say(all(c == 400 and a["error"] for c, a in odd), "15 broken requests each get a clear no, and nothing breaks" + str([a for c, a in odd if c != 400] or ""))

    # ---- making and naming, without Claude
    out = tell("qwerty zxcvb")
    say(has(out, "nothing was made", "connect claude"), "does not pretend to understand nonsense")
    qa = act("new", name="QA <b>Game</b> \u5fcd", theme="storybook").get("id")
    say(qa, "a new game can have any name")
    say(game()["characters"] == [] and game()["assets"] == [], "and starts empty")
    say(b"needs somebody" in ask("/play")[1], "Play it explains what an empty game is missing")
    act("set", quality="draft")
    out = tell("A girl named Pip in a mustard coat who can run")
    pip = game()["characters"]
    say(len(pip) == 1 and pip[0]["name"] == "Pip" and set(pip[0]["moves"]) == {"idle", "run"}, f"makes and names a person: {pip and pip[0]['name']} with {pip and pip[0]['moves']}")
    act("move", id="pip", move="jump"), wait()
    say(find("pip-jump") is not None, "adds a move with one tap")
    out = tell("Pip with a blue hat")
    say(len(game()["characters"]) == 1, "asking about Pip again does not make a second Pip")
    tell("A dragon named Ember who attacks"), tell("A door, a chest and some coins")
    say({"ember-idle", "ember-move", "ember-attack", "object/door", "object/chest", "item/coin"} <= {a["id"] for a in game()["assets"]}, "makes a creature with moves, objects and items")
    tell("Cave stage 2 at night")
    c = find("scene/cave-2")
    say(c and c["time_of_day"] == "night" and len(c["layers"]) >= 4, "makes the exact place and time asked for")
    say(ask("/play")[0] == 200 and b'"name":"Pip"' in ask("/play")[1], "the new game is playable too")

    # ---- Milo himself, from nothing, out of the sentence he was first made with
    act("new", name="Milo again"), act("set", quality="standard")
    old = os.path.join(GAMES, "milo-s-adventure")
    words = json.load(open(os.path.join(old, "characters", "milo", "character.json"), encoding="utf-8"))["described"]
    t = time.time()
    tell(words.split(". Give me")[0] + "."), tell("Give me a door and some coins"), tell("Make Milo perform a backflip")
    new = os.path.join(GAMES, game()["id"])
    sys.path.insert(0, HERE)
    probe = "import sys; sys.path.insert(0, sys.argv[1])\nfrom kloudray2.factory.project import load, same\nprint(*['%s %s' % (100 * r[0], r[1]) for a, b in zip(sys.argv[2::2], sys.argv[3::2]) for r in [same(load(a), load(b))]], sep=',')"
    pairs = [os.path.join(d, *f.split("/")) for f in ("characters/milo/reference.png", "characters/milo/run/v1/milo-run-sheet.png", "characters/milo/jump/v1/milo-jump-sheet.png", "characters/milo/backflip/v1/milo-backflip-sheet.png", "items/coin/v1/coin-sheet.png") for d in (old, new)]
    lost = [f for f in pairs if not os.path.exists(f)]
    r = [] if lost else [[float(v) for v in q.split()] for q in subprocess.run([mine, "-c", probe, HERE, *pairs], capture_output=True, text=True).stdout.strip().split(",")]
    say(not lost and len(r) == 5 and all(a >= 99.5 and b < 1.5 for a, b in r), f"Milo made again from his first sentence in {time.time() - t:.0f} s, against the saved Milo: shape match {min((a for a, b in r), default=0):.2f}%, colour difference {max((b for a, b in r), default=255):.2f} of 255, over {len(r)} pictures (standing, running, jumping, backflip, coin)" + str(lost or ""))
    act("set", quality="draft"), act("open", id=qa)

    # ---- styles and filters
    was, files = looks("pip-run"), tree(GAMES)
    shown = {}
    for q in st["styles"]:
        t = tried(id="pip-run", style=q["id"])
        if t and t["style"] == q["id"] and (r := ask("/try/" + t["file"]))[0] == 200:
            shown[q["id"]] = hashlib.sha256(r[1]).hexdigest()
    say(len(shown) == len(set(shown.values())) == len(st["styles"]), f"all {len(shown)} styles can be tried on Pip and each looks different")
    flt = {}
    for id in ("pip-run", "scene/cave-2", "item/coin"):
        for q in st["filters"]:
            t = tried(id=id, filter=q["id"], amount=1)
            if t and t["filter"] == q["id"] and (r := ask("/try/" + t["file"]))[0] == 200:
                flt[id, q["id"]] = hashlib.sha256(r[1]).hexdigest()
    say(len(set(flt.values())) == 3 * len(st["filters"]), f"all {len(st['filters'])} filters work on people, places and items, each different")
    say(tree(GAMES) == files and looks("pip-run") == was, "trying things on saves and changes nothing")
    a, b = tried(id="pip-run", filter="sepia", amount=0), tried(id="pip-run", filter="sepia", amount=0.5)
    say(ask("/try/" + a["file"])[1] != ask("/try/" + b["file"])[1], "the strength slider changes the picture")
    act("apply", id="pip-run", style="ink", scope="one", amount=1), wait()
    ink = looks("pip-run")
    say(ink != was and find("pip-run")["version"] == 2 and find("pip-run")["style"] == "ink", "saving a style makes version 2")
    act("apply", id="pip-run", filter="mono", scope="one", amount=1), wait()
    act("apply", id="pip-run", filter="sepia", scope="one", amount=1), wait()
    both = looks("pip-run")
    act("use", id="pip-run", version=2), act("apply", id="pip-run", filter="sepia", scope="one", amount=1), wait()
    say(looks("pip-run") == both, "a new filter replaces the old one, it does not pile up")
    act("use", id="pip-run", version=1)
    say(looks("pip-run") == was, "going back to version 1 gives exactly the first picture")
    act("apply", id="pip-idle", style="soft", filter="popout", scope="person", amount=0.6), wait()
    say(all(find("pip-" + m)["style"] == "soft" and find("pip-" + m)["filter"] == "popout" for m in ("idle", "run", "jump")) and "style" not in find("ember-idle"), "save for all of Pip changes all of Pip and nobody else")
    act("move", id="pip", move="walk"), wait()
    say(find("pip-walk").get("style") == "soft" and find("pip-walk").get("filter") == "popout", "a move added later comes out in Pip's saved look")
    act("apply", id="scene/cave-2", filter="crt", scope="one", amount=1), wait()
    act("apply", id="scene/cave-2", style="golden", scope="one", amount=1), wait()
    say(find("scene/cave-2")["time_of_day"] == "golden" and find("scene/cave-2")["version"] == 3, "places take filters and another time of day")
    act("apply", id="item/coin", filter="film", scope="all", amount=0.5)
    time.sleep(0.5)
    act("hide", id="object/door")
    wait()
    G = game()["assets"]
    say(all(a["filter"] == "film" for a in G if a["kind"] not in ("font", "atlas") and a["id"] != "object/door"), "save for the whole game reaches everything")

    # ---- Claude
    act("set", quality="draft")
    r = act("key", key="sk-ant-wrong-" + "x" * 30)
    say("did not accept" in r.get("error", "") and not state()["claude"]["connected"] and not os.path.exists(os.path.join(BOX, "mine", "claude.key")), "a wrong key is refused and not kept")
    say(act("key", key=KEY).get("ok") and state()["claude"]["connected"], "a good key connects")
    f = os.path.join(BOX, "mine", "claude.key")
    say((KEY.encode() not in open(f, "rb").read()) if os.name == "nt" else oct(os.stat(f).st_mode)[-3:] == "600", "the key file is " + ("encrypted for this Windows user" if os.name == "nt" else "private to this user"))
    out = tell(stand_in.SAVED["prompt"])
    say("bolete" in [c["id"] for c in game()["characters"]] and find("object/stump-house") and find("bolete-attack"), "a plan from Claude becomes a new sculpted creature with moves, and an object")
    b = stand_in.LOG[-1]
    say(b["model"] == "claude-haiku-5-5" and "Pip" in b["system"] and b["output_config"]["format"]["type"] == "json_schema" and state()["claude"]["spent"] > 0, f"Claude is told who already exists, and the cost is counted (${state()['claude']['spent']:.4f})")
    for mood, words in (("broke", "out of credit"), ("busy", "busy"), ("cut", "cut off"), ("refuses", "would not plan")):
        stand_in.Api.mood = mood
        out = tell("some coins")
        say(has(out, words) and (mood == "refuses" or has(out, "asset: item/coin")), f"Claude trouble ({mood}): says so" + ("" if mood == "refuses" else ", and the word list does the job"))
    stand_in.Api.mood = "odd"
    out = tell("something odd")
    say(has(out, "asset: object/door") and has(out, "asset: scene/forest-1") and not has(out, "went wrong") and ask("/api/state")[0] == 200 and not glob.glob(os.path.join(BOX, "x*")), "strange answers from Claude are checked: only the sensible part is made")
    stand_in.Api.mood = "fine"
    act("export")
    out = wait()
    z = next(l for l in out if "saved:" in l).split("saved: ")[1]
    say(os.path.exists(z) and {"play.html", "manifest.json", "kloudray_pack.gd"} <= {n.split("/")[1] for n in zipfile.ZipFile(z).namelist()}, f"the game pack is a working ZIP with the playable page inside ({os.path.getsize(z) / 1e6:.1f} MB)")
    leaks = [f for f in glob.glob(BOX + "/**", recursive=True) if os.path.isfile(f) and not f.endswith("claude.key") and KEY.encode() in open(f, "rb").read()] + [n for n in zipfile.ZipFile(z).namelist() if KEY.encode() in zipfile.ZipFile(z).read(n)]
    say(not leaks and KEY not in json.dumps(state()) and KEY.encode() not in ask("/play")[1] and KEY not in json.dumps(ask("/api/now")[1]), "the Claude key is in no game file, pack, log or page" + str(leaks or ""))

    for d in [d for d, _, _ in os.walk(GAMES)]:  # a Mac leaves these in every folder somebody looks at
        open(os.path.join(d, ".DS_Store"), "wb").write(b"\0\0\0\1Bud1")
    stand_in.Api.mood = "busy"  # so plain words are read by the word list
    tell("a star")
    say(ask("/api/state")[0] == 200 and find("item/star") and ask("/play")[0] == 200, "hidden Finder files in the game folders do no harm")
    for f in glob.glob(GAMES + "/**/.DS_Store", recursive=True) + [os.path.join(d, ".DS_Store") for d, _, _ in os.walk(GAMES)]:
        os.path.exists(f) and os.remove(f)

    # ---- interrupting
    act("set", quality="high")
    stand_in.Api.mood = "busy"  # so plain words are read by the word list
    act("apply", id="pip-run", style="photoreal-pro", scope="one", amount=1)
    time.sleep(5)
    t = time.time()
    act("say", text="a sword"), act("stop")
    wait()
    say(time.time() - t < 8 and not find("item/sword"), f"Stop stops in {time.time() - t:.1f} s and clears the line")
    act("set", quality="draft")
    tell("a sword")
    say(find("item/sword") is not None, "and it works again right after")
    act("say", text="a shield"), act("say", text="a crown"), act("use", id="pip-run", version=1), wait()
    say(find("item/shield") and find("item/crown") and find("pip-run")["version"] == 1, "things asked for while it is busy all happen")

    # ---- tomorrow
    before = {a["id"]: (a["version"], looks(a["id"])) for a in game()["assets"]}
    gid = game()["id"]
    end()
    start(True)
    say(game()["id"] == gid and {a["id"]: (a["version"], looks(a["id"])) for a in game()["assets"]} == before and state()["claude"]["connected"], f"after closing and opening, all {len(before)} things are exactly as they were")
    act("move", id="bolete", move="hurt"), wait()
    act("move", id="pip", move="celebrate")
    out = wait()
    say(find("pip-celebrate") and not has(out, "trouble"), "and the same Pip and Bolete learn new moves (their saved pictures are checked first)")
    f = os.path.join(GAMES, gid, "characters", "pip", "character.json")
    good = open(f, encoding="utf-8").read()
    open(f, "w", encoding="utf-8").write(good.replace('"mustard"', '"red"').replace(json.loads(good)["design"].get("top_color", "?") if isinstance(json.loads(good)["design"].get("top_color"), str) else "????", "red"))
    act("move", id="pip", move="hurt")
    out = wait()
    say(has(out, "changed by hand") or open(f, encoding="utf-8").read() == good, "if somebody edits Pip's file, it says so and draws nothing wrong")
    open(f, "w", encoding="utf-8").write(good)
    act("forget")
    say(not state()["claude"]["connected"] and not os.path.exists(os.path.join(BOX, "mine", "claude.key")), "disconnecting deletes the key")
    act("open", id="milo-s-adventure")
    say(tree(os.path.join(GAMES, "milo-s-adventure")) == milo, f"Milo's game was never touched ({len(milo)} files)")
    os.remove(os.path.join(GAMES, "milo-s-adventure", find("object/chest")["picture"]))
    say(ask("/api/state")[0] == 200 and ask("/play")[0] in (200, 500) and ask("/api/state")[0] == 200, "a deleted picture does not take the program down")
    shutil.rmtree(os.path.join(GAMES, "milo-s-adventure"))
    say(ask("/api/state")[0] == 200, "neither does a deleted game")
    if os.name != "nt":  # closing the small window instead of pressing Ctrl+C
        act("new", name="Last one"), act("say", text="a robot named Bolt who can run")
        time.sleep(3)
        os.killpg(p.pid, signal.SIGHUP)
        p.wait(20)
        time.sleep(1)
        left = subprocess.run(["pgrep", "-f", "^" + re.escape(cmd[0]) if APP else os.path.join(HERE, "app", "worker.py")], capture_output=True, text=True).stdout.split()
        say(not left and not os.path.exists(os.path.join(BOX, "mine", "open.json")), "closing its window while it draws leaves nothing running")
    else:
        end()
    time.sleep(1)
    say(not glob.glob(os.path.join(BOX, "kloudray-*")) or os.name == "nt", "closing cleans up its temporary pictures")
finally:
    if p.poll() is None:
        end()
    shutil.rmtree(os.path.dirname(BOX), ignore_errors=True)
print("\nALL GOOD" if not bad else f"\n{bad} PROBLEMS")
sys.exit(bool(bad))
