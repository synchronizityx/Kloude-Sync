#!/usr/bin/env python3
"""Exports the open project (or --project NAME), imports the pack into a brand-new Godot project and uses it like a game.
python3 tools/check_godot.py path/to/godot [--pack folder] [--pictures folder]      needs Godot 4.3 or newer and, without a screen, xvfb"""
import argparse, glob, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
a = argparse.ArgumentParser()
a.add_argument("godot"), a.add_argument("--project"), a.add_argument("--pack"), a.add_argument("--pictures")
o = a.parse_args()
if not o.pack:
    from kloudray2.factory.project import Project

    o.pack = (Project(o.project) if o.project else Project.last()).export()
with tempfile.TemporaryDirectory() as d:
    g = os.path.join(d, "game")
    shutil.copytree(os.path.join(HERE, "tools", "godot_test"), g)
    shutil.copytree(o.pack, os.path.join(g, "pack"))
    env = {**os.environ, "HOME": d, "XDG_DATA_HOME": os.path.join(d, "data"), "LIBGL_ALWAYS_SOFTWARE": "1"}
    r = subprocess.run([o.godot, "--headless", "--path", g, "--import"], env=env, capture_output=True, text=True, timeout=600)
    wrong = [l for l in (r.stdout + r.stderr).splitlines() if "ERROR" in l]
    print("ok    clean import without errors" if not wrong else "FAIL  import: " + wrong[0])
    screen = [] if os.environ.get("DISPLAY") else ["xvfb-run", "-a", "-s", "-screen 0 1920x1080x24"]
    r = subprocess.run([*screen, o.godot, "--path", g, "--rendering-driver", "opengl3", "--audio-driver", "Dummy"], env=env, capture_output=True, text=True, timeout=900)
    lines = [l for l in r.stdout.splitlines() if l.startswith(("ok", "FAIL", "ALL", "SCRIPT ERROR")) or "PROBLEM" in l]
    print("\n".join(lines))
    errs = [l for l in r.stderr.splitlines() if "ERROR" in l][:5]
    errs and print("messages from Godot:\n" + "\n".join(errs))
    if o.pictures:
        os.makedirs(o.pictures, exist_ok=True)
        for f in glob.glob(os.path.join(d, "data", "**", "*.png"), recursive=True):
            if os.path.basename(f) in ("game.png", "joint.png"):
                shutil.copy(f, o.pictures)
    sys.exit(r.returncode or bool(wrong) or not any(l == "ALL GOOD" for l in lines))
