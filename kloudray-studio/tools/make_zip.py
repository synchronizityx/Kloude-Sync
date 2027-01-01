#!/usr/bin/env python3
"""Packs Kloudray Studio for one kind of computer, from what is saved in git.   python3 tools/make_zip.py mac out-folder"""
import hashlib, io, os, subprocess, sys, tarfile, zipfile

kind, out = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = dict(mac=("bin/windows/", "tools/check_mac_download.sh", "start-studio.bat", "studio.sh", "build.sh", "qa/", "packaging/", "tools/apps.yml", "tools/check_mac_app.sh", "requirements.txt", "tools/windows-test.yml", "tools/mac-test.yml"), windows=("bin/mac/", "tools/check_mac_download.sh", "start-studio.command", "studio.sh", "build.sh", "qa/", "packaging/", "tools/apps.yml", "tools/check_mac_app.sh", "requirements-mac.txt", "tools/mac-python.txt", "tools/windows-test.yml", "tools/mac-test.yml"))[kind]
top = "Kloudray Studio"
name = os.path.join(out, f"kloudray-studio-{kind}.zip")
tar = tarfile.open(fileobj=io.BytesIO(subprocess.run(["git", "-C", HERE, "archive", "HEAD", "."], capture_output=True, check=True).stdout))
n, seal = 0, hashlib.sha256()
with zipfile.ZipFile(name, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for m in sorted((m for m in tar if m.isfile()), key=lambda m: m.name):
        p = m.name.removeprefix("./")
        if p.startswith(SKIP):
            continue
        i = zipfile.ZipInfo(f"{top}/{p}", (2027, 1, 1, 0, 0, 0))
        i.create_system, i.external_attr, i.compress_type = 3, (0o100755 if m.mode & 0o100 else 0o100644) << 16, zipfile.ZIP_DEFLATED  # keeps "can be started" on a Mac
        z.writestr(i, tar.extractfile(m).read())
        n += 1
        seal.update(f"{p} {m.mode & 0o100} {hashlib.sha256(tar.extractfile(m).read()).hexdigest()}\n".encode())
    if kind == "mac":
        i = zipfile.ZipInfo(f"{top}/START HERE.txt", (2027, 1, 1, 0, 0, 0))
        i.create_system, i.external_attr = 3, 0o100644 << 16
        z.writestr(i, tar.extractfile("docs/start-mac.txt" if "docs/start-mac.txt" in tar.getnames() else "./docs/start-mac.txt").read())
print(f"{name}: {n} files, {os.path.getsize(name) / 1e6:.1f} MB, contents {seal.hexdigest()[:16]}")
