# How Kloudray V2 works

## Three layers

1. **Core** renders one scene once and hands over a `Frame`.
2. **A style plugin** gets the `Frame` and draws the picture. One plugin per render.
3. **Filters** change the finished picture. Any number, in the order given, on any style.

Styles and filters are kept apart because they answer different questions. A style decides *how things are drawn* and needs to know about shapes, shadows and parts. A filter decides *what happens to the finished picture*, like film grain or sepia. That way one filter works on every style.

## What is in a Frame

| Name | Contents |
|---|---|
| `color` | Finished light, HDR |
| `depth` | Distance in metres, 0 for sky |
| `normal` | Which way each surface faces |
| `base` | Paint colour with no light on it |
| `mat`, `obj` | Material number and part number, -1 for sky |
| `sun` | Direct sunlight, 0 in shadow |
| `open` | 1 in the open, darker in corners |
| `glow` | True on lights and screens |

`color` is averaged over many rays. The other layers use one ray through each pixel centre, so edges stay sharp for outlines.

## A scene file

```python
from kloudray2 import *
LOOK = {"style": "pixel", "preset": "16bit"}      # optional: the look used when none is asked for

def build(s):
    s.mat("wall", (.6, .3, .2), tex="brick", tscale=2)   # tex is only used by styles that want textures
    s.box((0, 1, 0), (1, 1, 1), "wall")
    E, _ = sky((.9, .8, .7), (.2, .45, .9), (.5, .8, .4))
    return dict(cam=(0, 2, 8), tgt=(0, 1, 0), fov=35, env=E, sun=(.5, .8, .4), sunc=(5, 4.4, 3.6))
```

Add `ortho=12` for a straight-on camera 12 metres tall, which is what side-view and isometric game art uses. When the camera looks toward -z, +x is on the right.

## Add a style or filter

Copy `kloudray2/plugins/_template.py` or `kloudray2/filters/_template.py` to a new name in the same folder and edit it. It appears in `render.py --list` without touching any other file. Declare every setting as a `Lever` with limits and a help line, so the command line, the command list and a future GUI can all read them. `render.py --list --json` prints the same list for programs.

Bigger versions of a style (Photoreal Plus and so on) should be new files that inherit from the basic one, so the basic look never changes.

## The three styles, briefly

- **Pixel Art** renders 4 x 4 samples per art pixel, gives each pixel the colour of whichever material fills most of it, darkens silhouettes, picks a palette, limits colours per tile if asked, dithers, then enlarges by a whole number so every pixel stays square.
- **Comic Book** finds edges from depth, parts and surface direction, thins them to one-pixel paths, walks each path into a stroke, adds wobble and pen pressure, and draws it. Hatching lines follow the way each surface faces. Flat colours are averaged per material and light step.
- **Photorealistic** swaps in texture maps with bumps, roughness and rust, renders with full light, then sets exposure, bloom and a colour grade. Textures come from `kit/textures.py` and are computed from noise, so nothing is scanned or downloaded.

## Good to know

- Give a group of overlapping shapes `s.add(group, whole=True)` to stop styles outlining each piece. Use it for smoke, clouds and bushes.
- Set `s.smooth = True` at the top of a scene so round parts shade smoothly. Photoreal scenes want it.
- A scene can render in any style, but each scene is lit for one. Expect to adjust `bright` when switching.
- Comic lines get crowded on very fine detail seen from far away. Lower `detail` or move closer.
- Photoreal fog and many small lights need more samples. Raise `--spp` if it looks grainy.
