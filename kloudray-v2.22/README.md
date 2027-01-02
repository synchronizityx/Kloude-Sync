# KLOUDRAY V2.22

**A quiet patch on V2.2.** V2.2 is locked and stays exactly as it was; this is its own copy with the work that went into the January 2027 showcase pictures, so every one of them can be made again.

What is new:

- **Better light in scenes with many lamps.** Each spot now weighs up several lamps and follows the one that matters most to it, so night scenes, fire and city windows come out cleaner. Measured on two older scenes at 12 samples per pixel against a clean 96-sample version: about a third less error (14.6 to 9.8 on `n01`, 5.8 to 3.7 on `y03`), for 30 to 40% more render time.
- **Anime Ultra (`anime-ultra`), a preview.** Finer lines, softer light on faces, warm skin, painted distance. Presets `film`, `dusk`, `sweet`.
- **Twelve saved looks from the showcase**, as presets on the styles you already know: `frontline`, `portrait`, `breach`, `kingdom`, `speedway`, `tomb` and `arena` (PhotoReal Pro), `skycourt`, `nightcourt` and `drowned` (Pixel Art Pro), `longnight` (Claymation Pro), `lanterns` (Comic).
- **Eleven filters**, the same ones as in Kloudray Studio: arcade screen, sepia, screen print, film grain and more, on top of any style.
- **The showcase scenes themselves**, in [scenes/showcase](scenes/showcase): soldiers under a black sun, living chess, fantasy basketball, two races, a father carrying his sleeping child home, and four fantasy scenes.

```bash
kloudray-v2.22/build.sh && cd kloudray-v2.22
python3 render.py scenes/showcase/h2_taken.py                      # as it was made
python3 render.py scenes/showcase/b1_sky_dunk.py --style photoreal-pro --preset arena
CUTE=1 python3 render.py scenes/showcase/r2_whale_jump.py          # the same race, cute
XMAS=1 python3 render.py scenes/showcase/h1_kings_table.py --style santa   # the chess kings on Christmas Eve
python3 render.py scenes/showcase/r2_whale_jump.py --style abstract         # any scene in any style
```

Milo's saved project and pictures live in [V2.2](../kloudray-v2.2) and are not copied here. Everything else from V2.2 works the same way and is described below.

One 3D scene, many art styles. You describe a scene in Python, a C++ path tracer lights it, and a **style plugin** turns the result into pixel art, claymation, comic ink, a film still and so on. **Filters** can then sit on top of any style.

```
scene file  ->  core (light, shapes, shadows)  ->  style plugin  ->  filter, filter...  ->  picture
```

**V1, V2, V2.1 and V2.2 are locked.** [Kloudray V1, the "OG Version"](../kloudray), [Kloudray V2](../kloudray-v2), [Kloudray V2.1](../kloudray-v2.1) and [Kloudray V2.2](../kloudray-v2.2) stay exactly as they were. V2.22 is its own copy and never imports or changes them; the self-test compares every one of their files with a recorded fingerprint. Backup branches: `kloudray-v1-og`, `kloudray-v2-og` and `kloudray-v2.1-og`.

It makes still images on the CPU. It is not a game engine, a video generator or an AI image model, and no picture is ever fed in as a reference: shapes, textures, palettes and brush strokes all come from the code here.

## Status

| Part | State |
|---|---|
| Core renderer, plugin loader, command line, saved looks | Working |
| Filters | New in V2.22: the eleven from Kloudray Studio (`blocks`, `crt`, `dots`, `dream`, `film`, `mono`, `night`, `popout`, `poster`, `sepia`, `sunset`). Stack as many as you like on any style |
| **Pixel Art** (`pixel`) | Working. Presets `8bit`, `16bit`, `hybrid`, `chunky` |
| **Comic Book, Hand Drawn** (`comic`) | Working. Presets `color`, `noir`, `newsprint`, `sketch`, new: `lanterns` |
| **Photorealistic, Basic** (`photoreal`) | Working. Presets `indie`, `ps3`, `ps2` |
| **Pixel Art Enhanced** (`pixel-enhanced`) | New. 16-bit style with no palette or tile limits. Presets `vivid`, `moody`, `clean` |
| **Pixel Art Pro** (`pixel-pro`) | New. Pixel surfaces in a lit 3D scene. Presets `showcase`, `night`, `crisp`, `hd`, new: `skycourt`, `nightcourt`, `drowned` |
| **Claymation Basic** (`clay-basic`) | New. The V1 look. On the test scene 99.7% of pixels match V1 exactly. Presets `clay`, `painted` |
| **Claymation Enhanced** (`clay-enhanced`) | New. Presets `studio`, `rough`, `smooth` |
| **Claymation Pro** (`clay-pro`) | New. Presets `feature`, `midnight`, `daylight`, `deep_focus`, new: `longnight` |
| **PhotoReal Pro** (`photoreal-pro`) | New. Presets `cinema`, `golden`, `overcast`, `spotless`, new: `frontline`, `portrait`, `breach`, `kingdom`, `speedway`, `tomb`, `arena` |
| **Abstract** (`abstract`) | New. Presets `surreal`, `quantum`, `spirit`, `fever` |
| **Santa** (`santa`) | New. Presets `village`, `snowed_in`, `shop_window`, `old_photo` |
| **Anime Basic** (`anime-basic`) | New. Presets `film`, `tv`, `sunset`, `night` |
| **Sprite** (`sprite`) | New in V2.2. Cut-out game art. Presets `storybook`, `ink`, `soft`, `pixel16` |
| **Scene** (`scene`) | New in V2.2. Empty layered stages. Presets `stage`, `crisp`, `dreamy` |
| **Anime Ultra** (`anime-ultra`) | New in V2.22, **a preview**: used on three showcase pictures, not yet on the older scenes. Presets `film`, `dusk`, `sweet` |
| Other Max and Ultra versions | **Not built.** Held back on purpose |

## Set up and run

You need a C++17 compiler (g++ or clang++) and Python 3.

```bash
pip install -r kloudray-v2.22/requirements.txt
kloudray-v2.22/build.sh                    # once per machine
cd kloudray-v2.22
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

Changing only the look is quick: V2.22 keeps the light of the last render and reuses it while the scene, camera and size stay the same. The heavier styles change the surfaces too, so switching to one of those, or moving a surface lever, renders again. On two CPU cores a "good" picture takes about 2 to 15 minutes, and a draft usually under 2.

**Plain-language list of things to ask for:** [docs/COMMANDS.md](docs/COMMANDS.md), for every version. **How it works and how to add a style or filter:** [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md).

## Layout

| Path | What it is |
|---|---|
| `render.py` | The command line |
| `src/render.cpp` | Path tracer: light, texture maps, straight-on (orthographic) camera, guide layers, and new in V2.1: rounded edges, clear coat, light soaking into clay and wax, glass, settled snow, dirt and wear |
| `kloudray2/plugins/` | One file per art style |
| `kloudray2/filters/` | One file per filter |
| `kloudray2/plugin.py` | What a plugin, filter and lever are, and how they are found |
| `kloudray2/engine.py`, `look.py` | Runs everything; shared colour tools |
| `kloudray2/kit/` | Building blocks for scenes, started as copies of the V1 modules |
| `scenes/` | Scene files |
| `kloudray2/fx.py`, `sculpt.py`, `v1post.py` | New: lens blur and light beams, hand-modelled lumps, V1's finishing steps |
| `factory.py`, `kloudray2/factory/` | New: characters, objects, effects, menus, letters, stages, projects |
| `scenes/showcase/` | New in V2.22: the January 2027 showcase scenes and the people, props and worlds they are built from |
| `godot/` | New: the small helper that goes into every exported pack |
| `tools/check_factory.py`, `tools/check_godot.py` | New: tests for the factory and for real Godot 4 |
| `tools/check.py` | Self-test: V1, V2, V2.1 and V2.2 unchanged, commands list complete, everything loads and renders |
| `tools/compare_with_v1.py` | Compares Claymation Basic with the real V1 |

Renders go to `build/` and stay out of git, like the rest of this repo.

No license has been chosen, so normal copyright rules apply. Nothing here was made from another artist's picture, but that is not a guarantee of copyright safety; have art reviewed before commercial use.
