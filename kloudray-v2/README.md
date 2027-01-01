# KLOUDRAY V2

One 3D scene, many art styles. You describe a scene in Python, a C++ path tracer lights it, and a **style plugin** turns the result into pixel art, comic ink and so on. **Filters** can then sit on top of any style.

```
scene file  ->  V2 core (light, shapes, shadows)  ->  style plugin  ->  filter, filter...  ->  picture
```

**The original engine is [Kloudray V1, the "OG Version"](../kloudray).** It makes the claymation and painted look and it is frozen: V2 is a separate copy that never imports it or changes it. Use V1 for claymation.

It makes still images on the CPU. It is not a game engine, a video generator or an AI image model, and no picture is ever fed in as a reference: shapes, textures, palettes and brush strokes all come from the code here.

## Status

| Part | State |
|---|---|
| Core renderer, plugin loader, command line, saved looks | Working |
| Filter slot | Working, **no filters built yet** (monochrome, sepia, film grain and so on come later) |
| **Pixel Art** (`pixel`) | Working. Presets `8bit`, `16bit`, `hybrid`, `chunky` |
| **Comic Book, Hand Drawn** (`comic`) | Working. Presets `color`, `noir`, `newsprint`, `sketch` |
| **Photorealistic, Basic** (`photoreal`) | Working. Presets `indie`, `ps3`, `ps2`. Plus, Max and Ultra versions are not built |

## Set up and run

You need a C++17 compiler (g++ or clang++) and Python 3.

```bash
pip install -r kloudray-v2/requirements.txt
kloudray-v2/build.sh                      # once per machine
cd kloudray-v2
python3 render.py --list                  # every style, preset and lever
python3 render.py scenes/t00_test_shapes.py --quality draft
```

| Option | Meaning |
|---|---|
| `--style`, `--preset` | Which plugin and which of its ready-made looks |
| `--set lever=value ...` | Change single levers |
| `--filter name/preset:lever=value,...` | Add a filter. Repeat it to stack several, in order |
| `--quality` | `draft`, `good`, `best` |
| `--save-look my.json`, `--look my.json` | Save a look and use it on any scene |
| `--spp` | Light samples per pixel, if you want cleaner or faster than the quality setting |
| `--seed` | Another roll of the same picture |
| `--out` | Output file. The picture is always 2560x1440 |

Changing only the look is quick: V2 keeps the light of the last render and reuses it while the scene, camera and size stay the same.

**Plain-language list of things to ask for:** [docs/COMMANDS.md](docs/COMMANDS.md), for V1 and V2. **How it works and how to add a style or filter:** [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md).

## Layout

| Path | What it is |
|---|---|
| `render.py` | The command line |
| `src/render.cpp` | Path tracer: light, texture maps, straight-on (orthographic) camera, guide layers |
| `kloudray2/plugins/` | One file per art style |
| `kloudray2/filters/` | One file per filter |
| `kloudray2/plugin.py` | What a plugin, filter and lever are, and how they are found |
| `kloudray2/engine.py`, `look.py` | Runs everything; shared colour tools |
| `kloudray2/kit/` | Building blocks for scenes, started as copies of the V1 modules |
| `scenes/` | Scene files |
| `tools/check.py` | Self-test: V1 unchanged, everything loads and renders |

Renders go to `build/` and stay out of git, like the rest of this repo.

No license has been chosen, so normal copyright rules apply. Nothing here was made from another artist's picture, but that is not a guarantee of copyright safety; have art reviewed before commercial use.
