"""Renders what the look desk asks for, one line of JSON per picture. It stays running, so the styles are only loaded once.
When its line to the desk closes it stops at once and takes the renderer with it."""

import contextlib, glob, json, os, queue, socket, sys, threading, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import cv2
from kloudray2 import engine

port, word = os.environ.pop("KLOUDRAY_DESK").split()
line = socket.create_connection(("127.0.0.1", int(port)))
desk = line.makefile("rw", encoding="utf-8", newline="\n")
desk.write(word + "\n")
desk.flush()
KEEP = 3e9  # bytes of saved light to keep on disk


def tell(**m):
    desk.write(json.dumps(m) + "\n")
    desk.flush()


jobs = queue.Queue()


def listen():
    with contextlib.suppress(OSError):
        for q in line.makefile("r", encoding="utf-8"):
            jobs.put(json.loads(q))
    if engine.running:
        engine.running.kill()
    os._exit(0)


def tidy():
    """Each saved light can be over 100 MB, so the oldest go once they pass KEEP."""
    files = sorted(glob.glob(os.path.join(engine.WORK, "cache", "*.raw")), key=os.path.getmtime, reverse=True)
    total = 0
    for f in files:
        total += os.path.getsize(f)
        if total > KEEP and f != files[0]:
            with contextlib.suppress(OSError):
                os.remove(f)
    for f in glob.glob(os.path.join(engine.WORK, "cache", "*.part")):
        with contextlib.suppress(OSError):
            os.remove(f)


threading.Thread(target=listen, daemon=True).start()
while True:
    q = jobs.get()
    reused = [False]

    def report(stage, part=0.0):
        if stage == "reused":
            reused[0] = True
        say, a, b = {"scene": ("Setting up the scene", 2, 8), "light": ("Lighting the scene", 8, 78), "reused": ("Using the saved light", 78, 80), "style": ("Drawing the style", 80, 80)}[stage]
        tell(pct=round(a + (b - a) * part), say=say + (f", {part:.0%}" if stage == "light" else ""))

    engine.report = report
    tmp = q["full"] or q["view"] + ".png"
    try:
        tidy()
        engine.make(os.path.join(ROOT, "scenes", q["scene"] + ".py"), q["look"], q["quality"], tmp, q["seed"])
        img = cv2.imread(tmp)
        cv2.imwrite(q["view"], cv2.resize(img, (1920, 1080), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
        if not q["full"]:
            os.remove(tmp)
        tell(done=True, reused=reused[0])
    except SystemExit as e:
        tell(error=str(e) or "The render stopped early.")
    except Exception as e:
        traceback.print_exc()
        tell(error=f"The render failed: {type(e).__name__}: {e}")
