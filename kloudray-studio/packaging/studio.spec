# pyinstaller packaging/studio.spec        packs Kloudray Studio into one app. Run it from the kloudray-studio folder.
import os, sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = os.path.dirname(SPECPATH)
sys.path.insert(0, ROOT)
MAC = sys.platform == "darwin"
at = lambda *p: os.path.join(ROOT, *p)
datas = [(at("app", "index.html"), "app"), (at("kloudray2", "studio", "play.html"), "kloudray2/studio"), (at("godot", "kloudray_pack.gd"), "godot"), (at("godot", "README.md"), "godot"), (at("game-assets"), "game-assets")] + collect_data_files("skimage", includes=["**/*.pyi"])
tools = [(at("bin", "mac", "render2"), "bin/mac")] if MAC else [(at("bin", "windows", n), "bin/windows") for n in ("render2.exe", "render2-avx2.exe")]
a = Analysis([at("packaging", "main.py")], pathex=[ROOT], datas=datas, binaries=tools, hiddenimports=["app.server", "app.worker", *collect_submodules("kloudray2"), *collect_submodules("numba.np.ufunc", filter=lambda n: "test" not in n)], excludes=["tkinter", "matplotlib", "IPython", "pytest", "PyQt5", "PySide6"])
if MAC:  # main.py loads the compiled part itself
    a.datas = [d for d in a.datas if not (d[0].startswith("cv2") and d[0].endswith(".py"))]
exe = EXE(PYZ(a.pure), a.scripts, exclude_binaries=True, name="Kloudray Studio", console=not MAC, icon=at("packaging", "icon.png"), contents_directory="files", target_arch="arm64" if MAC else None)
all_ = COLLECT(exe, a.binaries, a.datas, name="Kloudray Studio")
if MAC:
    BUNDLE(all_, name="Kloudray Studio.app", icon=at("packaging", "icon.png"), bundle_identifier="com.synchronizityx.kloudraystudio", version="1.0", info_plist={"LSMinimumSystemVersion": "13.0", "NSHighResolutionCapable": True, "NSDocumentsFolderUsageDescription": "Kloudray Studio saves your games in Documents, in a folder called Kloudray."})
