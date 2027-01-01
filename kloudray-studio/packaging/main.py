"""Where the packed Kloudray Studio starts. The same program is the app, its server and its worker, told apart by how it is called.

On a Mac it is a normal app with a Dock icon: the part below keeps the server running and ends it when you quit."""

import os, signal, subprocess, sys, threading, time

VERSION = "1"
home = os.environ.get("KLOUDRAY_HOME") or os.path.join(os.path.expanduser("~"), ".kloudray")
os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(home, "cache-" + VERSION))  # never inside the app itself
os.environ.setdefault("KLOUDRAY2_WORK", os.path.join(home, "work"))


def opencv():
    """Loads OpenCV's compiled part directly. Its own loader gets lost between the folders of a Mac app."""
    import glob
    from importlib.machinery import ExtensionFileLoader
    from importlib.util import module_from_spec, spec_from_file_location

    so = glob.glob(os.path.join(sys._MEIPASS, "cv2", "**", "cv2*.so"), recursive=True)[0]
    spec = spec_from_file_location("cv2", so, loader=ExtensionFileLoader("cv2", so))
    sys.modules["cv2"] = m = module_from_spec(spec)
    spec.loader.exec_module(m)


def stay_with(parent):
    """Ends when the app that started it is gone, even if that one was forced to quit."""
    while os.getppid() == parent:
        time.sleep(1)
    os.kill(os.getpid(), signal.SIGTERM)


def mac():
    import objc
    from AppKit import NSAlert, NSApp, NSApplication, NSApplicationActivationPolicyRegular, NSMenu, NSMenuItem
    from Foundation import NSObject
    from PyObjCTools import AppHelper

    class Studio(NSObject):
        def applicationDidFinishLaunching_(s, _):
            s.said, s.open, s.leaving = [], False, False
            s.server = subprocess.Popen([sys.executable], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", env={**os.environ, "KLOUDRAY_INSIDE": str(os.getpid())})
            threading.Thread(target=s.listen, daemon=True).start()

        @objc.python_method
        def listen(s):
            for l in s.server.stdout:
                s.said = (s.said + [l.strip()])[-12:]
                s.open = s.open or "http://127" in l
            code = s.server.wait()
            if not s.leaving:
                AppHelper.callAfter(s.ended, code)

        @objc.python_method
        def ended(s, code):
            if code:
                a = NSAlert.alloc().init()
                a.setMessageText_("Kloudray Studio stopped" if s.open else "Kloudray Studio could not start")
                a.setInformativeText_("\n".join(l for l in s.said if l) or "Open it again. If this keeps happening, download it again.")
                NSApp.activateIgnoringOtherApps_(True)
                a.runModal()
            NSApp.terminate_(None)

        def show_(s, _):
            if s.open:  # a second copy finds the first one, shows its window and ends
                subprocess.Popen([sys.executable], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, env={**os.environ, "KLOUDRAY_INSIDE": str(os.getpid())})

        def applicationShouldHandleReopen_hasVisibleWindows_(s, _, seen):
            s.show_(None)
            return False

        def applicationWillTerminate_(s, _):
            s.leaving = True
            if s.server.poll() is None:
                s.server.terminate()
                try:
                    s.server.wait(12)
                except subprocess.TimeoutExpired:
                    s.server.kill()

    app = NSApplication.sharedApplication()
    app.setActivationPolicy_(NSApplicationActivationPolicyRegular)
    studio = Studio.alloc().init()
    app.setDelegate_(studio)
    bar, item, menu = NSMenu.alloc().init(), NSMenuItem.alloc().init(), NSMenu.alloc().init()
    show = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_("Show Kloudray Studio", "show:", "n")
    show.setTarget_(studio)
    menu.addItem_(show)
    menu.addItem_(NSMenuItem.separatorItem())
    menu.addItem_(NSMenuItem.alloc().initWithTitle_action_keyEquivalent_("Quit Kloudray Studio", "terminate:", "q"))
    bar.addItem_(item)
    item.setSubmenu_(menu)
    app.setMainMenu_(bar)
    AppHelper.runEventLoop(installInterrupt=False)


SERVING = sys.platform != "darwin" or len(sys.argv) > 1 or "KLOUDRAY_INSIDE" in os.environ or "KLOUDRAY_DESK" in os.environ
if sys.platform == "darwin" and SERVING and getattr(sys, "frozen", False):
    opencv()
if "KLOUDRAY_DESK" in os.environ:
    import app.worker  # works until the app closes its line
elif not SERVING:
    mac()
else:
    if parent := os.environ.pop("KLOUDRAY_INSIDE", None):
        threading.Thread(target=stay_with, args=(int(parent),), daemon=True).start()
    try:
        from app import server

        server.main()
    except SystemExit as e:
        if e.code and os.name == "nt":  # the small window would vanish before anybody could read it
            print(e.code)
            "CI" in os.environ or input("\n  Press Enter to close.")
            sys.exit(1)
        raise
