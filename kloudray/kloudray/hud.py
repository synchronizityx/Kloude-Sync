"""Vector overlay for mockups and diagrams: build SVG, rasterise with rsvg-convert, composite."""
import base64, os, subprocess
import numpy as np, cv2
from .engine import work

BONE, AMBER, TEAL, RED, INK = "#e9dfc8", "#f2a93b", "#5fd3c8", "#ee5a45", "#0b1216"


def raster(svg, W, H, name):
    a, b = work(name + ".svg"), work(name + "_hud.png")
    open(a, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 2560 1440" width="{W}" height="{H}">{svg}</svg>')
    subprocess.run(["rsvg-convert", "--unlimited", "-w", str(W), "-h", str(H), a, "-o", b], check=True)
    return cv2.imread(b, cv2.IMREAD_UNCHANGED)


def overlay(path, svg, name, out=None):
    im = cv2.imread(path)
    h, w = im.shape[:2]
    o = raster(svg, w, h, name).astype(np.float32)
    a = o[..., 3:] / 255
    cv2.imwrite(out or path, (im * (1 - a) + o[..., :3] * a + 0.5).clip(0, 255).astype(np.uint8))


def embed(path, w):
    im = cv2.imread(path)
    im = cv2.resize(im, (w, int(im.shape[0] * w / im.shape[1])), interpolation=cv2.INTER_AREA)
    return "data:image/jpeg;base64," + base64.b64encode(cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 93])[1]).decode(), im.shape[1], im.shape[0]


def g(x, y, k, body, extra=""):
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({k})" {extra}>{body}</g>'


# icons on a 100 x 100 grid centred on 0,0
def icon(n, c=BONE, w=6):
    S = f'fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    F = f'fill="{c}"'
    return {
        "crate": f'<path {S} d="M-34,-18 L0,-36 L34,-18 L34,20 L0,38 L-34,20 Z M-34,-18 L0,0 L34,-18 M0,0 L0,38"/>',
        "wrench": f'<path {F} d="M30,-36 a20,20 0 0 0 -25,24 L-34,17 a10,10 0 0 0 15,15 L10,3 a20,20 0 0 0 25,-24 L22,-9 L12,-19 Z"/>',
        "talk": f'<path {S} d="M-36,-28 H36 V14 H4 L-14,34 V14 H-36 Z M6,-28 L-6,-10 L8,-4 L-3,14"/>',
        "routes": f'<path {S} d="M-34,-30 C-10,-30 -10,0 14,0 M-34,0 H14 M-34,30 C-10,30 -10,0 14,0 M14,0 H34 M22,-12 L36,0 L22,12"/>',
        "beacon": f'<path {S} d="M0,-8 L-20,36 M0,-8 L20,36 M-11,16 H11 M0,-8 V-22"/><circle cx="0" cy="-26" r="6" {F}/><path {S} d="M-16,-38 a20,20 0 0 0 0,24 M16,-38 a20,20 0 0 1 0,24 M-28,-46 a34,34 0 0 0 0,40 M28,-46 a34,34 0 0 1 0,40"/>',
        "hull": f'<path {S} d="M0,-36 L30,-24 V2 C30,20 14,31 0,38 C-14,31 -30,20 -30,2 V-24 Z"/>',
        "bolt": f'<path {F} d="M8,-38 L-22,6 H-3 L-9,38 L22,-8 H3 Z"/>',
        "person": f'<circle cx="0" cy="-16" r="15" {F}/><path {F} d="M-28,34 C-28,8 -14,4 0,4 C14,4 28,8 28,34 Z"/>',
        "warn": f'<path {S} d="M0,-32 L36,30 H-36 Z M0,-8 V10 M0,20 V21"/>',
        "med": f'<path {F} d="M-11,-34 H11 V-11 H34 V11 H11 V34 H-11 V11 H-34 V-11 H-11 Z"/>',
        "hand": f'<path {S} d="M-30,14 H-6 L14,6 C24,2 30,12 20,17 L-2,30 H-30 M-6,-8 L10,-16 L26,-8 V4 M10,-16 V-2 M-6,-8 L10,-2 L26,-8"/>',
    }[n]


def bar(x, y, w, h, v, c=AMBER, n=0, bg="#0b1216"):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h*0.25}" fill="{bg}" fill-opacity=".72" stroke="{BONE}" stroke-opacity=".55" stroke-width="2.5"/>'
    p = h * 0.2
    if n:
        q = (w - 2 * p) / n
        for i in range(n):
            s += f'<rect x="{x+p+i*q+1.5:.1f}" y="{y+p}" width="{q-3:.1f}" height="{h-2*p}" rx="2" fill="{c if i < v*n else BONE}" fill-opacity="{1 if i < v*n else .13}"/>'
    else:
        s += f'<rect x="{x+p}" y="{y+p}" width="{(w-2*p)*v:.1f}" height="{h-2*p}" rx="{h*0.15}" fill="{c}"/>'
    return s


def plate(x, y, w, h, cut=22, op=0.78, stroke=BONE, so=0.5, sw=2.5):
    return f'<path d="M{x+cut},{y} H{x+w} V{y+h-cut} L{x+w-cut},{y+h} H{x} V{y+cut} Z" fill="{INK}" fill-opacity="{op}" stroke="{stroke}" stroke-opacity="{so}" stroke-width="{sw}"/>'
