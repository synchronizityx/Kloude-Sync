#!/usr/bin/env python3
"""Looks at Kloudray Studio in a real browser on a Mac and clicks through it, then plays Milo's slice to the end.
python3 tools/check_mac.py folder-for-pictures [safari or chrome]
Safari needs its remote control on first: sudo safaridriver --enable. Chrome needs chromedriver.
Runs in a throwaway folder. It uses only what comes with Python."""

import base64, json, os, re, shutil, signal, subprocess, sys, tempfile, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.abspath(sys.argv[1])
os.makedirs(OUT, exist_ok=True)
BOX = tempfile.mkdtemp(prefix="look-")
ENV = {**os.environ, "KLOUDRAY_PROJECTS": BOX + "/Kloudray", "KLOUDRAY_HOME": BOX + "/mine"}
ENV.pop("ANTHROPIC_API_KEY", None)
WHO = (sys.argv[2:] or ["safari"])[0]
bad = 0


def say(ok, what):
    global bad
    bad += not ok
    print(("ok    " if ok else "FAIL  ") + what, flush=True)


class Browser:
    def __init__(s):
        driver = "safaridriver" if WHO == "safari" else os.path.join(os.environ.get("CHROMEWEBDRIVER", ""), "chromedriver")
        s.p = subprocess.Popen([driver, "-p" if WHO == "safari" else "--port=4477", *["4477"] * (WHO == "safari")], stdout=subprocess.DEVNULL)
        for _ in range(60):
            time.sleep(0.5)
            try:
                a = s.call("", dict(capabilities=dict(alwaysMatch=dict(browserName=WHO))))
                break
            except (urllib.error.URLError, ConnectionError) as e:
                if isinstance(e, urllib.error.HTTPError):
                    raise SystemExit(f"FAIL  {WHO}: " + e.read().decode()[:300])
        s.id = a["sessionId"]
        print(WHO.capitalize(), a["capabilities"].get("browserVersion"), "on macOS", a["capabilities"].get("platformVersion") or subprocess.run(["sw_vers", "-productVersion"], capture_output=True, text=True).stdout.strip(), flush=True)

    def call(s, path, body=None, how=None):
        u = "http://127.0.0.1:4477/session" + (f"/{s.id}/{path}" if path else "")
        r = urllib.request.Request(u, json.dumps(body).encode() if body is not None else None, {"Content-Type": "application/json"}, method=how)
        try:
            with urllib.request.urlopen(r, timeout=120) as f:
                return json.load(f)["value"]
        except urllib.error.HTTPError as e:
            if not path:
                raise
            raise SystemExit(f"FAIL  {WHO} said: {e.read().decode()[:600]}\n      while doing {json.dumps(body)[:300]}")

    def go(s, url):
        s.call("url", dict(url=url))

    def js(s, code, *a):
        return s.call("execute/sync", dict(script=code, args=list(a)))

    def size(s, w, h):
        s.call("window/rect", dict(x=0, y=0, width=w, height=h))

    def shot(s, name):
        open(os.path.join(OUT, name + ".png"), "wb").write(base64.b64decode(s.call("screenshot")))

    def click(s, css, words=None):
        """A real click by the browser, on the first match that is on the page (and carries these words)."""
        e = s.js("return [...document.querySelectorAll(arguments[0])].find(e => e.offsetParent && (!arguments[1] || e.textContent.trim() === arguments[1]))", css, words)
        if not e:
            raise SystemExit(f"FAIL  nothing to click: {css} {words or ''}")
        s.js("arguments[0].scrollIntoView({block: 'center'})", e)
        s.call(f"element/{list(e.values())[0]}/click", {})

    def type(s, css, words):
        e = s.js("return document.querySelector(arguments[0])", css)
        s.call(f"element/{list(e.values())[0]}/value", dict(text=words))

    def until(s, code, most=240):
        t = time.time()
        while time.time() - t < most:
            if s.js("return !!(" + code + ")"):
                return True
            time.sleep(0.4)
        return False


app = subprocess.Popen([os.environ.get("STUDIO_APP", "./start-studio.command"), "--no-window"], cwd=HERE, env=ENV, stdout=subprocess.PIPE, text=True, start_new_session=True)
url = next(m[0] for m in (re.search(r"http://127\S+", l) for l in app.stdout) if m)
b = Browser()
try:
    b.size(1400, 900)
    b.go(url.split("?")[0])  # a page with one plain sentence, to see what this browser can paint at all
    time.sleep(1)
    b.shot("0-plain-text")
    b.go(url)
    say(b.until("typeof S !== 'undefined' && S && S.project && document.querySelectorAll('#shelf .card').length", 30), f"{WHO.capitalize()} opens the app with Milo's game in it")
    b.js("window.oops = []; addEventListener('error', e => oops.push(e.message)); addEventListener('unhandledrejection', e => oops.push(String(e.reason)))")
    time.sleep(2)
    print("      visible:", b.js("return [document.visibilityState, document.hasFocus(), S.project.assets.length, near.size, pics.size]"), "frames in a second:", b.js("return new Promise(r => { let n = 0; const f = () => { n++; requestAnimationFrame(f) }; requestAnimationFrame(f); setTimeout(() => r(n), 1000) })"), "one drawing step by hand:", b.js("try { big(1); for (const c of near) small(c, c.art, 1); return 'fine' } catch (e) { return String(e) + e.stack }"), "errors:", b.js("return oops"))
    print("      drawing with the graphics chip:", b.js("return !SOFT"), b.js("""const o = {}; for (const [n, w, h, k] of [['small', 96, 96], ['big', 1400, 900], ['small plain', 96, 96, {willReadFrequently: true}], ['big plain', 1400, 900, {willReadFrequently: true}]]) try { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', k); g.fillRect(0, 0, w, h); o[n] = g.getImageData(5, 5, 1, 1).data[3]; } catch (e) { o[n] = String(e); } const g = document.createElement('canvas').getContext('webgl'), x = g && g.getExtension('WEBGL_debug_renderer_info'); o.chip = g ? (x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : 'webgl') : 'no webgl'; return o"""))
    b.shot("1-app")
    subprocess.run(["screencapture", "-x", os.path.join(OUT, "0-screen.png")])
    print("      letters drawn in:", b.js("return getComputedStyle(document.body).fontFamily.split(',').map(f => f.trim().replaceAll('\"', '')).find(f => document.fonts.check('16px \"' + f + '\"'))"))
    blank = b.js("return [...document.querySelectorAll('#shelf .card')].length"), []
    for i in range(blank[0]):
        b.js("document.querySelectorAll('#shelf .card')[arguments[0]].scrollIntoView({block: 'center'})", i)
        time.sleep(0.12)
        if not b.js("const c = document.querySelectorAll('#shelf .card canvas')[arguments[0]], d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; for (let i = 3; i < d.length; i += 4) if (d[i]) return true; return false", i):
            blank[1].append(b.js("return document.querySelectorAll('#shelf .card')[arguments[0]].textContent", i))
    say(blank[0] > 50 and not blank[1], f"all {blank[0]} cards show their picture {blank[1] or ''}")
    for i in range(blank[0]):
        b.js("document.querySelectorAll('#shelf .card')[arguments[0]].click()", i)
    say(b.js("return document.querySelectorAll('#side h2').length === 1 && !oops.length"), "every card opens")
    b.js("choose({id: 'milo-run'}); scrollTo(0, 0)")
    b.click("#side .picks button", "Bold cartoon")
    say(b.until("tried && tried.style"), "tap a style: it is tried on")
    b.click("#side .picks button", "Comic dots")
    say(b.until("tried && tried.filter"), "tap a filter: it is added")
    time.sleep(1)
    b.js("scrollTo(0, 0)")
    b.shot("2-trying-a-look")
    b.click("#side #save button", "Save for this one")
    say(b.until("asset('milo-run').versions.length > 4 && asset('milo-run').filter === 'dots'"), "save: a new version, in use")
    b.click("#side [aria-label='Version 1']")
    say(b.until("asset('milo-run').version === 1"), "and back to the first version")
    b.js("choose({id: 'scene/forest-2'}); scrollTo(0, 0)")
    b.click("#side .picks button", "Dusk" if b.js("return S.times.includes('dusk')") else b.js("const t = S.times[1]; return t[0].toUpperCase() + t.slice(1)"))
    say(b.until("tried && tried.id === 'scene/forest-2'", 400), "another time of day on a place")
    time.sleep(1)
    b.shot("3-time-of-day")
    b.click("#new")
    b.type("#dnew [name=name]", "Troy's Game")
    b.click("#dnew .main")
    say(b.until("S.project.name === \"Troy's Game\" && !document.querySelector('#dnew').open", 20), "New game")
    b.js("const q = document.querySelector('#quality'); q.value = 'draft'; q.dispatchEvent(new Event('change'))")
    b.type("#words", "A robot named Bolt with a red scarf who can run and jump, snow stage 1, a chest and some coins")
    b.click("#say button")
    say(b.until("person('bolt') && asset('bolt-run') && asset('bolt-jump') && asset('scene/snow-1') && asset('item/coin') && document.querySelector('#busy').hidden", 900), "type a sentence, press Make it, get a robot, a place, a chest and coins")
    b.js("choose({id: 'bolt-run'}); scrollTo(0, 0)")
    time.sleep(2)
    b.shot("4-new-game")
    b.click("#claude")
    time.sleep(0.5)
    b.shot("5-connect-claude")
    b.type("#dkey input[type=password]", "sk-ant-this-is-not-a-real-key-000")
    b.click("#dkey .main")
    say(b.until("!document.querySelector('#dkey .wrong').hidden", 60) and "did not accept" in b.js("return document.querySelector('#dkey .wrong').textContent"), "the real Claude address is reached and turns down a made-up key")
    b.click("#dkey .shut")
    b.size(700, 800)
    time.sleep(0.6)
    say(b.js("return document.documentElement.scrollWidth <= innerWidth"), "fits a narrow window")
    b.size(1400, 900)
    b.js("document.querySelector('#games').value = 'milo-s-adventure'; document.querySelector('#games').dispatchEvent(new Event('change'))")
    say(b.until("S.project.id === 'milo-s-adventure'", 30), "back to Milo")
    say(not b.js("return oops"), "no errors on the page " + str(b.js("return oops") or ""))

    b.size(1280, 800)
    b.go(url.replace("/?", "/play?"))
    say(b.until("window.game && game.mode === 'title'", 40), "Play it opens the slice")
    b.js("window.oops = []; addEventListener('error', e => oops.push(e.message))")
    time.sleep(2)
    b.shot("6-play-title")
    b.js(open(os.path.join(HERE, "tools", "player.js"), encoding="utf-8").read())
    b.js("dispatchEvent(new KeyboardEvent('keydown', {code: 'Enter'})); dispatchEvent(new KeyboardEvent('keyup', {code: 'Enter'}))")
    t, n = time.time(), 0
    while time.time() - t < 200 and b.js("return game.mode") != "win":
        time.sleep(1)
        if n < 3 and b.js("return game.n") == n and b.js("return game.me && game.me.x > 12 && game.mode === 'play'"):
            n += 1
            b.shot(f"7-play-stage-{n}")
    won = b.js("return game.mode") == "win"
    fps = b.js("return new Promise(r => { let n = 0, t = performance.now(); (function f() { n++; performance.now() - t < 2000 ? requestAnimationFrame(f) : r(Math.round(n / 2)) })() })")
    time.sleep(1)
    b.shot("8-play-end")
    say(won and not b.js("return oops"), f"the slice plays from the title to the ending in {time.time() - t:.0f} s, {b.js('return game.coins')} coins, {fps} frames a second, moves used: {', '.join(sorted(b.js('return [...hist].filter(h => !h.includes(\":\"))')))}")
finally:
    try:
        urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:4477/session/{b.id}", method="DELETE"), timeout=20)
    except OSError:
        pass
    b.p.terminate()
    os.killpg(app.pid, signal.SIGINT)
    app.wait(20)
    shutil.rmtree(BOX, ignore_errors=True)
print("\nALL GOOD" if not bad else f"\n{bad} PROBLEMS")
sys.exit(bool(bad))
