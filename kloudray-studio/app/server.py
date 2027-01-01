#!/usr/bin/env python3
"""KLOUDRAY STUDIO. Say what your game needs; it makes it, names it and saves it on this computer.
Start it with start-studio.bat on Windows, start-studio.command on a Mac with an Apple chip, or ./studio.sh on Linux.

It only answers this computer, and every request needs the key in the page's address. Your Claude key never reaches the page."""

import base64, hmac, json, os, re, secrets, shutil, signal, socket, subprocess, sys, tempfile, threading, time, urllib.request, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from kloudray2.factory import hero, project, shoot, stage, things
from kloudray2.factory.project import Problem, Project, read, write
from kloudray2.studio import brain, creatures, play, restyle

TMP = os.path.join(tempfile.gettempdir(), "kloudray-studio-tries")  # pictures of things you tried on, emptied every time
MINE = os.path.dirname(brain.house())
SET, OPEN = os.path.join(MINE, "settings.json"), os.path.join(MINE, "open.json")
try:
    os.makedirs(project.HOME, exist_ok=True)
    os.listdir(project.HOME)
except PermissionError:
    raise SystemExit(f"\n  This computer did not let Kloudray Studio use {project.HOME}.\n" + (f"  Open System Settings, Privacy & Security, Files and Folders, and switch on Documents for {'Kloudray Studio' if getattr(sys, 'frozen', False) else 'Terminal'}.\n  Then start Kloudray Studio again." if sys.platform == "darwin" else "  Allow it, then start Kloudray Studio again."))


def settings(**new):
    try:
        s = json.load(open(SET, encoding="utf-8"))
    except (OSError, ValueError):
        s = {}
    s = {"model": "claude-haiku-5-5", "quality": "standard", "spent": 0.0, **s, **new}
    if new:
        write(SET, s)
    return s


class Crew:
    """One worker process. Requests wait in a line, so you can keep typing while it works."""

    def __init__(s):
        s.lock, s.p, s.sock, s.talk = threading.RLock(), None, None, None
        s.now, s.line, s.log, s.tried, s.change = None, [], [], None, 0

    def note(s, text, kind="say"):
        s.log = (s.log + [dict(n=s.change + 1, text=text, kind=kind)])[-60:]
        s.change += 1

    def hire(s):
        word = secrets.token_hex(16)
        with socket.create_server(("127.0.0.1", 0)) as door:
            door.settimeout(240)
            s.p = subprocess.Popen([sys.executable] + [os.path.join(HERE, "worker.py")] * (not getattr(sys, "frozen", False)), stdin=subprocess.DEVNULL, cwd=ROOT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), env={**os.environ, "KLOUDRAY_DESK": f"{door.getsockname()[1]} {word}"})
            try:
                while True:
                    c, _ = door.accept()
                    c.settimeout(None)
                    f = c.makefile("rw", encoding="utf-8", newline="\n")
                    if hmac.compare_digest(f.readline().strip(), word):
                        break
                    c.close()
            except OSError:
                s.p.kill()
                raise Problem("The maker did not start. Close Kloudray Studio and open it again.")
        s.sock, s.talk = c, f

    def add(s, q, first=False):
        with s.lock:
            s.line.insert(0, q) if first else s.line.append(q)
            s.next()

    def next(s):
        with s.lock:
            if s.now or not s.line:
                return
            s.now = dict(s.line.pop(0), say="Getting ready", pct=1, step="")
            threading.Thread(target=s.work, args=(s.now,), daemon=True).start()

    def work(s, q):
        try:
            if q["ask"] == "think":
                s.think(q)
            else:
                if not s.p or s.p.poll() is not None:
                    s.hire()
                s.talk.write(json.dumps({k: v for k, v in q.items() if k not in ("say", "pct", "step")}) + "\n")
                s.talk.flush()
                while True:
                    line = s.talk.readline()
                    if not line:
                        s.note("Stopped.")
                        break
                    m = json.loads(line)
                    if "say" in m:
                        q.update(m)
                        s.change += 1
                    if "made" in m:
                        q["made"] = m["made"]
                        s.note(m["made"], m["kind"])
                    if "trouble" in m:
                        s.note(m["trouble"], "trouble")
                    if "error" in m:
                        s.note(m["error"], "trouble")
                        break
                    if m.get("done"):
                        if "try" in m:
                            s.tried = dict(m["try"], file=os.path.basename(q["to"]), id=q["id"], style=q.get("style"), filter=q.get("filter"), amount=q["amount"])
                        if "file" in m:
                            s.note(f"Game pack saved: {m['file']}", "pack")
                        break
        except (OSError, ValueError):
            s.note("Stopped.")
        except SystemExit as e:
            s.note(str(e), "trouble")
        except Exception as e:
            s.note(f"Something went wrong: {type(e).__name__}: {e}", "trouble")
        with s.lock:
            s.now = None
            s.change += 1
        s.next()

    def think(s, q):
        q.update(say="Claude is planning it" if brain.key() else "Reading your words", pct=5)
        s.change += 1
        p, st = Project(q["project"]), settings()
        try:
            jobs, lost, say, cost = brain.think(q["text"], p, st["model"])
        except brain.NoAnswer as e:
            s.note(str(e), "trouble")
            s.note("Using the built-in word list for this one.")
            jobs, lost, say, cost = brain.think(q["text"], p, claude=False)
        if cost:
            settings(spent=round(st["spent"] + cost, 6))
        say and s.note(say)
        for x in lost:
            s.note(x[0].upper() + x[1:] + ".", "trouble")
        if jobs:
            with s.lock:
                s.line.insert(0, dict(ask="make", project=q["project"], jobs=jobs, quality=q["quality"]))
        else:
            s.note("Nothing was made. " + ("Try saying it another way." if brain.key() else "Connect Claude and it will understand much more."), "trouble")

    def stop(s):
        with s.lock:
            s.line = []
            if s.p and s.p.poll() is None and s.now and s.now["ask"] != "think":
                s.sock.shutdown(socket.SHUT_RDWR)
                try:
                    s.p.wait(5)
                except subprocess.TimeoutExpired:
                    s.p.kill()
                s.p = None


CREW = Crew()


def sheet(a, m):
    keep = ("frame_count", "frame_size", "columns", "rows", "fps", "loop", "pivot", "pixels_per_metre", "note", "states", "style", "filter", "amount", "quality", "animation", "character", "title", "time_of_day", "pixel_art", "ground_line")
    f = a["folder"]
    d = dict(id=a["id"], kind=a["kind"], version=a["version"], name=(m.get("title") or m.get("animation") or m["asset"]).replace("_", " ").replace("-", " ").capitalize(), **{k: m[k] for k in keep if k in m})
    d["picture"] = f"{f}/" + (m.get("preview") or m.get("sheet") or m["frames"][0])
    if "layers" in m:
        d["layers"] = [dict(file=f"{f}/{l['file']}", speed=l["scroll_speed"], front=l["in_front_of_player"]) for l in m["layers"]]
    return d


def state(p):
    s = settings()
    k = brain.key()
    out = dict(projects=[dict(id=n, name=read(os.path.join(project.HOME, n, "project.json"))["name"]) for n in Project.names()], claude=dict(connected=bool(k), model=s["model"], models={m: v[0] for m, v in brain.MODELS.items()}, spent=s["spent"]), quality=s["quality"], styles=[dict(id=n, title=t, about=a, quick=q) for n, (t, a, q) in restyle.styles().items()], filters=[dict(id=n, title=f.title, about=f.about) for n, f in restyle.filters().items()], times=list(stage.TIMES), themes=list(things.THEMES), home=project.HOME)
    if p:
        v = {}
        for a in p.d["assets"]:
            v.setdefault(a["id"], []).append(a["version"])
        A = [dict(sheet(a, read(p.path(a["meta"]))), versions=v[a["id"]]) for a in p.current()]
        C = []
        for c in p.d["characters"]:
            q = p.who(c)
            C.append(dict(id=c, name=q["name"], picture=f"characters/{c}/" + (f"reference-rev{q['revision']}.png" if q["gear"] else "reference.png"), size=q["proportions"]["frame"], creature=bool(q.get("recipe")), gear=q["gear"], moves=q["animations"], can=[m for m in p.moves(q) if m not in q["animations"]], about=q.get("described", "")))
        out["project"] = dict(id=p.slug, name=p.d["name"], theme=p.d["look"]["theme"], look=p.d["look"]["art_style"], characters=C, assets=A)
    return out


def text(v, n=2000):
    v = str(v or "").strip()
    if not v:
        raise Problem("Type something first.")
    return v[:n]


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

    def do_GET(s):
        try:
            s.get()
        except (ConnectionError, TimeoutError):
            pass
        except Exception as e:
            s.send(f"<meta charset=utf-8><p style='font:18px sans-serif;margin:3em'>That did not work. A file may be missing from the game's folder. ({type(e).__name__})".encode(), "text/html; charset=utf-8", 500)

    def get(s):
        u = urlparse(s.path)
        q = parse_qs(u.query)
        if not hmac.compare_digest((s.headers.get("X-Key") or q.get("key", [""])[0]).encode(), s.server.key.encode()):
            return s.send(b"<meta charset=utf-8><p style='font:18px sans-serif;margin:3em'>Open Kloudray Studio with its start file. It adds the key this page needs.", "text/html; charset=utf-8", 403)
        if u.path == "/":
            return s.send(open(os.path.join(HERE, "index.html"), "rb").read(), "text/html; charset=utf-8")
        if u.path == "/play":
            try:
                p = Project.last()
                if not p:
                    raise Problem("Start a game first.")
                return s.send(play.build(p).encode(), "text/html; charset=utf-8")
            except SystemExit as e:
                return s.send(f"<meta charset=utf-8><p style='font:18px sans-serif;margin:3em'>{e}".encode(), "text/html; charset=utf-8")
        if u.path == "/api/state":
            try:
                return s.send(state(Project.last()))
            except SystemExit as e:
                return s.send(dict(error=str(e)), code=400)
        if u.path == "/api/now":
            n = CREW.now
            return s.send(dict(change=CREW.change, now=n and {k: n.get(k) for k in ("ask", "say", "pct", "step", "text")}, waiting=[q.get("text") or {"make": "making it", "try": "trying a look", "apply": "saving a look", "export": "the game pack"}[q["ask"]] for q in CREW.line], log=[l for l in CREW.log if l["n"] > int(q.get("since", ["0"])[0])], tried=CREW.tried))
        path = unquote(u.path)
        for top, where in (("/game/", project.HOME), ("/try/", TMP)):
            if path.startswith(top) and path.endswith(".png"):
                f = os.path.realpath(os.path.join(where, *path[len(top) :].split("/")))
                if f.startswith(os.path.realpath(where) + os.sep) and os.path.isfile(f):
                    return s.send(open(f, "rb").read(), "image/png", keep=True)
        s.send(dict(error="Not found"), code=404)

    def do_POST(s):
        raw = s.rfile.read(min(int(s.headers.get("Content-Length") or 0), 100000))
        if not hmac.compare_digest((s.headers.get("X-Key") or "").encode(), s.server.key.encode()):
            return s.send(dict(error="Open Kloudray Studio with its start file."), code=403)
        try:
            s.send(s.act(urlparse(s.path).path[5:], json.loads(raw or b"{}")) or dict(ok=True))
        except SystemExit as e:
            s.send(dict(error=str(e)), code=400)
        except (ValueError, KeyError, TypeError, AttributeError):
            s.send(dict(error="Kloudray did not understand that request."), code=400)
        except OSError as e:
            s.send(dict(error=f"A file could not be read or saved: {e.strerror or e}"), code=500)

    def act(s, do, q):
        if do == "key":
            k = text(q.get("key"), 300)
            if not re.fullmatch(r"[\x21-\x7e]{20,300}", k):
                raise Problem("That does not look like a Claude API key. It starts with sk-ant-.")
            try:
                brain.ask(dict(model=settings()["model"], max_tokens=1, messages=[dict(role="user", content="hi")]), k, 30)
            except brain.NoAnswer as e:
                raise Problem(str(e))
            brain.keep(k)
            return
        if do == "forget":
            return brain.forget()
        if do == "set":
            new = {}
            if q.get("model") in brain.MODELS:
                new["model"] = q["model"]
            if q.get("quality") in project.QUALITY:
                new["quality"] = q["quality"]
            return settings(**new) and None
        if do == "new":
            p = Project.new(text(q.get("name"), 60), q.get("theme", "storybook"), q.get("look", "storybook"), str(q.get("about") or "")[:500])
            return dict(id=p.slug)
        if do == "open":
            return Project(text(q.get("id"), 80)).remember()
        if do == "stop":
            return CREW.stop()
        if do == "folder":
            p = Project.last()
            where = p.dir if p else project.HOME
            if os.name == "nt":
                os.startfile(where)
            else:
                subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", where], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
        p = Project.last()
        if not p:
            raise Problem("Start a game first.")
        if do == "say":
            return CREW.add(dict(ask="think", project=p.slug, text=text(q.get("text")), quality=settings()["quality"]))
        if do == "move":
            c = p.who(str(q["id"]))
            if not c or q.get("move") not in p.moves(c):
                raise Problem("That move does not exist.")
            return CREW.add(dict(ask="make", project=p.slug, jobs=[dict(do="move", name=c["name"], move=q["move"])], quality=settings()["quality"]))
        if do == "use":
            return p.use(str(q["id"]), int(q["version"]))
        if do == "hide":
            return p.hide(str(q["id"]))
        if do == "export":
            return CREW.add(dict(ask="export", project=p.slug))
        if do in ("try", "apply"):
            a = p.find(str(q["id"]))
            style, flt, amount = q.get("style") or None, q.get("filter") or None, min(max(float(q.get("amount", 1)), 0), 1)
            if style and style not in (stage.TIMES if a["kind"] == "scene" else restyle.styles()) or flt and flt not in restyle.filters() or not (style or flt):
                raise Problem("Pick a style or a filter first.")
            j = dict(ask=do, project=p.slug, id=a["id"], style=style, filter=flt, amount=amount)
            if do == "try":
                if CREW.now and CREW.now["ask"] == "try":
                    CREW.line = [x for x in CREW.line if x["ask"] != "try"]
                return CREW.add(dict(j, to=os.path.join(TMP, secrets.token_hex(8) + ".png")), True)
            if q.get("scope") not in ("one", "person", "all"):
                raise Problem("Say what to save it for.")
            return CREW.add(dict(j, scope=q["scope"], stage=a["kind"] == "scene"))
        raise Problem("Not found")


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"

    def handle_error(s, request, client_address):
        if not isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):  # a browser that hangs up early is normal
            super().handle_error(request, client_address)


def window(url):
    """Opens its own window when Edge or Chrome is there, otherwise a browser tab."""
    if sys.platform == "darwin":
        for name in ("Google Chrome", "Microsoft Edge"):
            if any(os.path.isdir(os.path.join(d, name + ".app")) for d in ("/Applications", os.path.expanduser("~/Applications"))):
                if subprocess.run(["open", "-na", name, "--args", "--app=" + url, "--window-size=1400,920"], capture_output=True).returncode == 0:
                    return
        if subprocess.run(["open", url], capture_output=True).returncode == 0:
            return
    if os.name == "nt":
        for base in (os.environ.get("ProgramFiles(x86)", ""), os.environ.get("ProgramFiles", ""), os.environ.get("LocalAppData", "")):
            for exe in (r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe"):
                f = os.path.join(base, exe)
                if base and os.path.exists(f):
                    return subprocess.Popen([f, "--app=" + url, "--window-size=1400,920"])
    webbrowser.open(url)


def already():
    """If Kloudray Studio is open already, use that one: two at once would write to the same files."""
    try:
        url = json.load(open(OPEN, encoding="utf-8"))["url"]
        with urllib.request.urlopen(url.replace("/?", "/api/now?"), timeout=2) as f:
            return url if f.status == 200 else None
    except (OSError, ValueError, KeyError):
        return None


def main():
    for f in (sys.stdout, sys.stderr):  # a folder name this window cannot show must not stop the program
        f and hasattr(f, "reconfigure") and f.reconfigure(errors="replace")
    if url := already():
        print("\n  Kloudray Studio is already open. Showing that one.\n\n  " + url + "\n", flush=True)
        return None if "--no-window" in sys.argv else window(url)
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP, exist_ok=True)
    shoot.renderer()  # stops here with a clear message if it is missing
    sample = os.path.join(ROOT, "game-assets")
    if not Project.names() and os.path.isdir(sample):  # first start: Milo says hello
        shutil.copytree(sample, project.HOME, dirs_exist_ok=True)
    for port in range(8440, 8460):
        try:
            srv = Server(("127.0.0.1", port), Page)
            break
        except OSError:
            continue
    else:
        raise SystemExit("No free port between 8440 and 8459.")
    srv.key = secrets.token_urlsafe(16)
    url = f"http://127.0.0.1:{port}/?key={srv.key}"
    write(OPEN, dict(url=url))
    os.name == "nt" or os.chmod(OPEN, 0o600)
    print(f"\n  Kloudray Studio is open.\n  Your games are saved in {project.HOME}\n\n  {url}\n\n  Keep this small window open while you use it. Close it to stop.\n", flush=True)
    for name in ("SIGTERM", "SIGHUP"):  # closing the small window ends it as tidily as Ctrl+C
        hasattr(signal, name) and signal.signal(getattr(signal, name), signal.default_int_handler)
    if "--no-window" not in sys.argv:  # on the side: a browser that asks something first must not keep the app waiting
        threading.Thread(target=window, args=(url,), daemon=True).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    CREW.stop()
    os.path.exists(OPEN) and os.remove(OPEN)
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
