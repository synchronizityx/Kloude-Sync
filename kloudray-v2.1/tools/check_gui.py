#!/usr/bin/env python3
"""Starts the look desk the way a person would and uses it: state, a draft, the saved light, a final, stop, looks, the key.
python3 tools/check_gui.py [command that starts it]      for example   tools\\check_gui.py start-gui.bat"""
import json, os, re, subprocess, sys, threading, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cmd = sys.argv[1:] or [sys.executable, os.path.join("gui", "server.py")]
p = subprocess.Popen([*cmd, "--no-browser"], cwd=HERE, stdout=subprocess.PIPE, text=True, shell=os.name == "nt" and cmd[0].endswith(".bat"))
bad = 0


def give_up():  # never leave a test hanging
    time.sleep(1500)
    print("FAIL  the whole test took over 25 minutes", flush=True)
    os._exit(1)


threading.Thread(target=give_up, daemon=True).start()


def say(ok, what):
    global bad
    bad += not ok
    print(("ok    " if ok else "FAIL  ") + what, flush=True)


for line in p.stdout:
    print("      |", line.rstrip())
    if m := re.search(r"(http://127\S+)/\?key=(\S+)", line):
        home, key = m[1], m[2]
        break
else:
    raise SystemExit("the look desk did not start")


def ask(path, body=None, key=key):
    r = urllib.request.Request(home + path, body is not None and json.dumps(body).encode() or None, {"X-Key": key})
    try:
        with urllib.request.urlopen(r, timeout=60) as f:
            b = f.read()
            return f.status, json.loads(b) if "json" in f.headers["Content-Type"] else b
    except urllib.error.HTTPError as e:
        return e.code, json.loads(b) if (b := e.read()).startswith(b"{") else b


def render(**q):
    code, a = ask("/api/render", dict(scene="t00_test_shapes", seed=1, quality="draft") | q)
    if code != 200:
        return a
    seen, t0 = set(), time.time()
    while (j := ask("/api/job")[1])["state"] == "working":
        seen.add(j["pct"])
        if time.time() - t0 > 400:
            print("      | still at:", j, flush=True)
            return {**j, "say": "took too long", "seen": seen}
        time.sleep(0.15)
    return {**j, "seen": seen}


try:
    st = ask("/api/state")[1]
    say(len(st["styles"]) >= 12 and len(st["scenes"]) >= 25, f"lists {len(st['styles'])} styles and {len(st['scenes'])} scenes")
    say(all(ask("/" + x["picture"])[0] == 200 for x in [*st["scenes"], *st["styles"].values()]), "every scene and style has its small picture")
    say(ask("/api/state", key="wrong")[0] == 403 and ask("/", key="wrong")[0] == 403, "refuses anyone without the key")
    say(ask("/art/..%2Fserver.py")[0] == 404 and ask("/art/../server.py")[0] == 404, "does not hand out other files")
    a = render(look=dict(style="comic", preset="noir", levers={}))
    say(a["state"] == "done" and len(ask("/" + a["take"]["view"])[1]) > 20000, f"draft: {a['say']}")
    say(len(a["seen"]) > 3, f"shows progress ({len(a['seen'])} steps)")
    b = render(look=dict(style="comic", preset="noir", levers={"ink": 2.0}))
    say("saved light" in b["say"], f"moving a quick slider: {b['say']}")
    say(ask("/" + a["take"]["view"])[1] != ask("/" + b["take"]["view"])[1], "and the picture changed")
    say("error" in render(look=dict(style="comic", levers={"ink": 99})), "refuses a slider value outside its limits")
    say("error" in render(scene="../gui/server", look=dict(style="comic")), "refuses a scene that is not in the scenes folder")
    ask("/api/render", dict(scene="p02_kite_town", quality="good", seed=1, look=dict(style="pixel")))
    time.sleep(6)
    t = time.time()
    ask("/api/stop", {})
    say(ask("/api/job")[1]["state"] == "stopped" and time.time() - t < 8, f"stops a long render in {time.time() - t:.1f} s")
    c = render(look=dict(style="pixel", preset="chunky", levers={}), quality="good")
    f = os.path.join(HERE, c["take"]["full"]) if c["state"] == "done" else ""
    say(c["state"] == "done" and os.path.getsize(f) > 10000, f"works again after stopping, final: {c['say']}")
    if f:
        os.remove(f)
    n = "Self-test look"
    say(any(k["name"] == n for k in ask("/api/looks/save", dict(name=n, look=dict(style="pixel", preset="8bit", levers={})))[1]["looks"]), "saves a look")
    say(not any(k["name"] == n for k in ask("/api/looks/delete", dict(name=n))[1]["looks"]), "deletes a look")
    code, ph = ask("/api/phone", {})
    if code == 200:
        with urllib.request.urlopen(ph["url"], timeout=10) as r:
            say(r.status == 200 and ph["qr"].startswith("data:image/png"), "the phone address answers")
    else:
        print("skip  phone address:", ph["error"])
finally:
    p.terminate() if os.name != "nt" else subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], stdout=subprocess.DEVNULL)
print("\nALL GOOD" if not bad else f"\n{bad} PROBLEM(S)")
sys.exit(bool(bad))
