#!/usr/bin/env python3
"""The Kloudray look desk: a control page in your browser. Start it with start-gui.bat (Windows) or start-gui.sh.

It only answers this computer until you press "Open on phone", and every request needs the key in the page's address.
Scenes are Python files, so only files already in the scenes folder can be rendered."""

import ast, base64, hmac, json, os, re, secrets, socket, subprocess, sys, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import cv2
from kloudray2 import engine

DATA = os.path.join(engine.WORK, "gui")
PICTURES = os.path.join(ROOT, "pictures")
LOOKS = os.path.join(ROOT, "looks")
SCENES = os.path.join(ROOT, "scenes")
for d in (DATA, PICTURES, LOOKS):
    os.makedirs(d, exist_ok=True)


def read(path, other):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return other


def write(path, what):
    with open(path + ".new", "w", encoding="utf-8") as f:
        json.dump(what, f, indent=1)
    os.replace(path + ".new", path)


class Oops(Exception):
    """A problem to show on the page, in plain words."""


# ---- what there is ----
def lever(name, l, light):
    d = dict(default=l.default, help=l.help, light=light)
    if isinstance(l.default, bool):
        return {**d, "type": "switch"}
    if l.choices:
        return {**d, "type": "choice", "choices": list(l.choices)}
    span = l.hi - l.lo
    step = 1 if isinstance(l.default, int) else 0.05 if span > 4 else 0.01 if span > 0.4 else 0.001
    return {**d, "type": "number", "lo": l.lo, "hi": l.hi, "step": step}


ORDER = "pixel pixel-enhanced pixel-pro clay-basic clay-enhanced clay-pro photoreal photoreal-pro comic anime-basic abstract santa".split()
SHORT = {"comic": "Comic Book", "photoreal": "PhotoReal Basic", "photoreal-pro": "PhotoReal Pro"}


def styles():
    light = read(os.path.join(HERE, "light_levers.json"), {})
    return {
        n: dict(title=SHORT.get(n, p.title), about=p.about, default=p.default, presets={k: dict(v) for k, v in p.presets.items()}, picture=f"art/style-{n}.jpg",
                levers={k: lever(k, l, n not in light or k in light[n]) for k, l in p.levers.items()})
        for n, p in sorted(engine.styles().items(), key=lambda q: ORDER.index(q[0]) if q[0] in ORDER else 99) if n != "none"
    }


def scenes():
    out = []
    for f in sorted(os.listdir(SCENES)):
        if not f.endswith(".py") or f.startswith("_"):
            continue
        tree = ast.parse(open(os.path.join(SCENES, f), encoding="utf-8").read())
        doc = ast.get_docstring(tree) or ""
        look = {}
        for n in tree.body:
            if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "LOOK":
                look = ast.literal_eval(n.value)
        name = f[:-3]
        title = re.sub(r"^[a-z]\d\d_", "", name).replace("_", " ").capitalize()
        out.append(dict(id=name, title=title, about=re.sub(r"^[A-Z0-9 ,-]+TEST[^.]*\. ", "", doc).split("\n")[0], look=look, picture=f"art/scene-{name}.jpg"))
    return out


def looks():
    return [dict(name=q["name"], look=q["look"]) for f in sorted(os.listdir(LOOKS)) if f.endswith(".json") and "look" in (q := read(os.path.join(LOOKS, f), {})) and q["look"].get("style") in STYLES]


def look_file(name):
    return os.path.join(LOOKS, (re.sub(r"[^\w-]+", "-", name.lower()).strip("-") or "look") + ".json")


STYLES = styles()


def lines(f):
    try:
        for line in f:  # not "yield from", which would close the line to the worker after each picture
            yield line
    except (OSError, ValueError):  # the worker ended
        pass


# ---- rendering: one worker process, one job at a time ----
class Desk:
    def __init__(s):
        s.lock = threading.Lock()
        s.takes = [t for t in read(os.path.join(DATA, "takes.json"), []) if os.path.exists(os.path.join(DATA, os.path.basename(t["view"])))]
        s.times = read(os.path.join(DATA, "times.json"), {})
        s.p, s.talk, s.job = None, None, dict(state="idle", pct=0, say="")

    def worker(s):
        """Starts the worker and talks to it over a private local socket. (A pipe to its input can freeze Python on Windows
        while it loads libraries.)"""
        word = secrets.token_hex(16)
        with socket.create_server(("127.0.0.1", 0)) as door:
            door.settimeout(180)
            s.p = subprocess.Popen([sys.executable, os.path.join(HERE, "worker.py")], stdin=subprocess.DEVNULL, cwd=ROOT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), env={**os.environ, "KLOUDRAY_DESK": f"{door.getsockname()[1]} {word}"})
            try:
                while True:
                    line, _ = door.accept()
                    line.settimeout(None)
                    f = line.makefile("rw", encoding="utf-8", newline="\n")
                    if hmac.compare_digest(f.readline().strip(), word):
                        break
                    line.close()
            except OSError:
                s.p.kill()
                raise Oops("The render worker did not start. Close Kloudray and start it again.")
        s.talk, s.sock = f, line

    def start(s, q):
        scene, look, quality = str(q.get("scene")), q.get("look") or {}, q.get("quality")
        if scene not in {x["id"] for x in scenes()} or look.get("style") not in STYLES or quality not in ("draft", "good", "best"):
            raise Oops("That scene or style is not in this copy of Kloudray.")
        try:
            engine.styles()[look["style"]].values(look.get("preset"), look.get("levers") or {})
            seed = int(q.get("seed") or 1)
        except (SystemExit, TypeError, ValueError) as e:
            raise Oops(str(e))
        with s.lock:
            if s.job["state"] == "working":
                raise Oops("Kloudray is already working on a picture.")
            if not s.p or s.p.poll() is not None:
                s.worker()
            s.job = dict(state="working", pct=1, say="Setting up the scene")
            n = f"{int(time.time() * 1000):x}"
            full = None
            if quality != "draft":
                i = 1
                while os.path.exists(full := os.path.join(PICTURES, f"{scene}-{look['style']}-{i}.png")):
                    i += 1
            ask = dict(scene=scene, look=dict(style=look["style"], preset=look.get("preset") or "", levers=look.get("levers") or {}), quality=quality, seed=seed, view=os.path.join(DATA, n + ".jpg"), full=full)
            s.talk.write(json.dumps(ask) + "\n")
            s.talk.flush()
            threading.Thread(target=s.follow, args=(s.talk, ask, n, time.time()), daemon=True).start()

    def follow(s, talk, ask, n, t0):
        for line in lines(talk):
            try:
                m = json.loads(line)
            except ValueError:
                continue
            if "pct" in m:
                s.job = {**s.job, "pct": m["pct"], "say": m["say"]}
            elif "error" in m:
                s.job = dict(state="failed", pct=0, say=m["error"])
                return
            elif "done" in m:
                sec = round(time.time() - t0)
                say = f"Done in {sec} s" + (", using the saved light." if m["reused"] else ".")
                if ask["full"]:
                    say = f"Saved as {os.path.basename(ask['full'])} in the pictures folder. Took {sec} s."
                t = dict(id=n, scene=ask["scene"], look=ask["look"], quality=ask["quality"], seed=ask["seed"], view=f"take/{n}.jpg", say=say, full=ask["full"] and "pictures/" + os.path.basename(ask["full"]))
                s.takes = [t] + s.takes
                for old in s.takes[150:]:
                    try:
                        os.remove(os.path.join(DATA, os.path.basename(old["view"])))
                    except OSError:
                        pass
                s.takes = s.takes[:150]
                write(os.path.join(DATA, "takes.json"), s.takes)
                s.job = dict(state="done", pct=100, say=say, take=t)
                return
        if s.job["state"] == "working":
            s.job = dict(state="stopped", pct=0, say="Stopped.")

    def stop(s):
        with s.lock:
            if s.p and s.p.poll() is None and s.job["state"] == "working":
                p = s.p
                s.sock.shutdown(socket.SHUT_WR)  # the worker ends itself and the renderer when this closes
                try:
                    p.wait(6)
                except subprocess.TimeoutExpired:
                    p.kill()
                s.p = None
                for _ in range(50):
                    if s.job["state"] != "working":
                        break
                    time.sleep(0.02)


def lan_address():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as q:
        try:
            q.connect(("192.0.2.1", 9))  # nothing is sent: this only asks which network card would be used
            return q.getsockname()[0]
        except OSError:
            raise Oops("This computer is not on a network, so the phone cannot reach it.")


class Page(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(s, *a):
        pass

    def send(s, body, kind="application/json", code=200, keep=False):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        s.send_response(code)
        for k, v in (("Content-Type", kind), ("Content-Length", str(len(body))), ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "no-referrer"), ("Cache-Control", "private, max-age=86400" if keep else "no-store")):
            s.send_header(k, v)
        s.end_headers()
        s.wfile.write(body)

    def allowed(s, q):
        given = s.headers.get("X-Key") or parse_qs(q.query).get("key", [""])[0]
        return hmac.compare_digest(given.encode(), s.server.key.encode())

    def do_GET(s):
        q = urlparse(s.path)
        if not s.allowed(q):
            return s.send(b"<meta charset=utf-8><p style='font:18px sans-serif;margin:3em'>Open the look desk with start-gui. It adds the key this page needs.", "text/html; charset=utf-8", 403)
        if q.path == "/":
            return s.send(open(os.path.join(HERE, "index.html"), "rb").read(), "text/html; charset=utf-8")
        if q.path == "/api/state":
            return s.send(dict(scenes=scenes(), styles=STYLES, looks=looks(), takes=s.server.desk.takes, start="p02_kite_town", phone=True))
        if q.path == "/api/job":
            return s.send(s.server.desk.job)
        m = re.fullmatch(r"/(art|take|pictures)/([\w-]+\.(jpg|png))", q.path)
        if m:
            path = os.path.join(dict(art=os.path.join(HERE, "art"), take=DATA, pictures=PICTURES)[m[1]], m[2])
            if os.path.isfile(path):
                return s.send(open(path, "rb").read(), "image/png" if m[3] == "png" else "image/jpeg", keep=True)
        s.send(dict(error="Not found"), code=404)

    def do_POST(s):
        n = int(s.headers.get("Content-Length") or 0)
        raw = s.rfile.read(min(n, 100000))
        if not hmac.compare_digest((s.headers.get("X-Key") or "").encode(), s.server.key.encode()):
            return s.send(dict(error="Open the look desk with start-gui."), code=403)
        try:
            q = json.loads(raw or b"{}")
            s.send(s.act(urlparse(s.path).path, q))
        except (Oops, ValueError) as e:
            s.send(dict(error=str(e)), code=400)

    def act(s, path, q):
        desk = s.server.desk
        if path == "/api/render":
            desk.start(q)
            return dict(ok=True)
        if path == "/api/stop":
            desk.stop()
            return dict(ok=True)
        if path == "/api/looks/save":
            name, look = str(q.get("name", "")).strip()[:40], q.get("look") or {}
            if not name or look.get("style") not in STYLES:
                raise Oops("Give the look a name first.")
            f = look_file(name)
            if os.path.exists(f) and read(f, {}).get("name") != name:
                raise Oops("A saved look already has a name very close to that one.")
            write(f, dict(name=name, look=look))
            return dict(looks=looks())
        if path == "/api/looks/delete":
            f = look_file(str(q.get("name", "")))
            if os.path.exists(f):
                os.remove(f)
            return dict(looks=looks())
        if path == "/api/phone":
            return s.server.phone()
        raise Oops("Not found")


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"

    def phone(s):
        ip, port = lan_address(), s.server_address[1]
        if not getattr(s, "lan", None) or s.lan.server_address[0] != ip:
            try:
                s.lan = Server((ip, port), Page)
            except OSError:
                raise Oops("The phone address could not be opened. A firewall may be blocking it.")
            s.lan.key, s.lan.desk, s.lan.phone = s.key, s.desk, s.phone
            threading.Thread(target=s.lan.serve_forever, daemon=True).start()
        url = f"http://{ip}:{port}/?key={s.key}"
        code = cv2.copyMakeBorder(cv2.QRCodeEncoder_create().encode(url), 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=255)
        png = cv2.imencode(".png", cv2.resize(code, None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST))[1].tobytes()
        return dict(url=url, qr="data:image/png;base64," + base64.b64encode(png).decode())


def main():
    kf = os.path.join(DATA, "key.txt")
    key = open(kf).read().strip() if os.path.exists(kf) else ""
    if len(key) < 16:
        key = secrets.token_urlsafe(12)
        open(kf, "w").write(key)
    engine.renderer()  # stops here with a clear message if it has not been built
    for port in range(8420, 8440):
        try:
            srv = Server(("127.0.0.1", port), Page)
            break
        except OSError:
            continue
    else:
        raise SystemExit("No free port between 8420 and 8439.")
    srv.key, srv.desk = key, Desk()
    url = f"http://127.0.0.1:{port}/?key={key}"
    print(f"\n  Kloudray look desk is running.\n\n  {url}\n\n  Keep this window open while you use it. Close it to stop.\n", flush=True)
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    srv.desk.stop()


if __name__ == "__main__":
    main()
