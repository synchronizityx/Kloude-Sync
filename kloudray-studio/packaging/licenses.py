"""Collects the licence texts of everything packed inside the app.   python packaging/licenses.py out.txt"""
import importlib.metadata as md, os, sys, sysconfig

skip = {"pip", "setuptools", "wheel", "altgraph", "macholib", "pefile", "pywin32-ctypes", "pyinstaller-hooks-contrib"}
out = ["Kloudray Studio contains these free programs. Their licences follow.\n"]
py = next((f for f in (os.path.join(d, n) for d in (sys.base_prefix, sysconfig.get_path("stdlib")) for n in ("LICENSE.txt", "LICENSE")) if os.path.exists(f)), None)
out.append("=" * 78 + f"\nPython {sys.version.split()[0]}\n" + "=" * 78 + "\n" + (open(py, encoding="utf-8", errors="replace").read() if py else "https://docs.python.org/3/license.html"))
for d in sorted(md.distributions(), key=lambda d: d.metadata["Name"].lower()):
    if d.metadata["Name"].lower() in skip:
        continue
    t = [f.locate().read_text(encoding="utf-8", errors="replace") for f in d.files or [] if any(w in f.name.lower() for w in ("licen", "copying", "notice")) and not f.name.endswith((".py", ".pyc"))]
    print(d.metadata["Name"], d.version, len(t))
    out.append("=" * 78 + f"\n{d.metadata['Name']} {d.version}\n" + "=" * 78 + "\n" + ("\n\n".join(t) or d.metadata.get("License-Expression") or d.metadata.get("License") or d.metadata.get("Home-page") or ""))
open(sys.argv[1], "w", encoding="utf-8").write("\n\n".join(out))
