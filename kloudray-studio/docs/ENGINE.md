# The engine inside Kloudray Studio

This is the V2.2 engine. Everything below also works without the app, from the command line. Commands that say `kloudray-v2.2` work the same in `kloudray-studio`.

**New: the asset factory.** Ask for a character, and get sprite sheets. Come back next week, ask for a new move, and it is the same character. Plus objects, pickups, effects, menus, letters and empty stages in layers, all sculpted from the same clay and ready for Godot 4. **Start here: [docs/FACTORY.md](FACTORY.md).**

```bash
kloudray-v2.2/build.sh && cd kloudray-v2.2
python3 factory.py new "Milo's Adventure"
python3 factory.py "Create a little explorer named Milo who can run and jump, and a forest stage with coins and a door"
python3 factory.py "Make Milo perform a backflip"
python3 factory.py export
```

Everything from V2.1 is still here and unchanged, described below.

One 3D scene, many art styles. You describe a scene in Python, a C++ path tracer lights it, and a **style plugin** turns the result into pixel art, claymation, comic ink, a film still and so on. **Filters** can then sit on top of any style.

```
scene file  ->  core (light, shapes, shadows)  ->  style plugin  ->  filter, filter...  ->  picture
```

**V1, V2 and V2.1 are locked.** [Kloudray V1, the "OG Version"](../../kloudray), [Kloudray V2](../../kloudray-v2) and [Kloudray V2.1](../../kloudray-v2.1) stay exactly as they were. V2.2 is its own copy and never imports or changes them; the self-test compares every one of their files with a recorded fingerprint. Backup branches: `kloudray-v1-og`, `kloudray-v2-og` and `kloudray-v2.1-og`.

It makes still images on the CPU. It is not a game engine, a video generator or an AI image model, and no picture is ever fed in as a reference: shapes, textures, palettes and brush strokes all come from the code here.

## Status

| Part | State |
|---|---|
| Core renderer, plugin loader, command line, saved looks | Working |
| Filter slot | Working, 11 filters, listed in [COMMANDS.md](COMMANDS.md) |
| **Pixel Art** (`pixel`) | Working. Presets `8bit`, `16bit`, `hybrid`, `chunky` |
| **Comic Book, Hand Drawn** (`comic`) | Working. Presets `color`, `noir`, `newsprint`, `sketch` |
| **Photorealistic, Basic** (`photoreal`) | Working. Presets `indie`, `ps3`, `ps2` |
| **Pixel Art Enhanced** (`pixel-enhanced`) | New. 16-bit style with no palette or tile limits. Presets `vivid`, `moody`, `clean` |
| **Pixel Art Pro** (`pixel-pro`) | New. Pixel surfaces in a lit 3D scene. Presets `showcase`, `night`, `crisp`, `hd` |
| **Claymation Basic** (`clay-basic`) | New. The V1 look. On the test scene 99.7% of pixels match V1 exactly. Presets `clay`, `painted` |
| **Claymation Enhanced** (`clay-enhanced`) | New. Presets `studio`, `rough`, `smooth` |
| **Claymation Pro** (`clay-pro`) | New. Presets `feature`, `midnight`, `daylight`, `deep_focus` |
| **PhotoReal Pro** (`photoreal-pro`) | New. Presets `cinema`, `golden`, `overcast`, `spotless` |
| **Abstract** (`abstract`) | New. Presets `surreal`, `quantum`, `spirit`, `fever` |
| **Santa** (`santa`) | New. Presets `village`, `snowed_in`, `shop_window`, `old_photo` |
| **Anime Basic** (`anime-basic`) | New. Presets `film`, `tv`, `sunset`, `night` |
| **Sprite** (`sprite`) | New in V2.2. Cut-out game art. Presets `storybook`, `ink`, `soft`, `pixel16` |
| **Scene** (`scene`) | New in V2.2. Empty layered stages. Presets `stage`, `crisp`, `dreamy` |
| Max and Ultra versions | **Not built.** Held back on purpose |

## Set up and run

You need a C++17 compiler (g++ or clang++) and Python 3.

```bash
pip install -r kloudray-v2.2/requirements.txt
kloudray-v2.2/build.sh                    # once per machine
cd kloudray-v2.2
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

Changing only the look is quick: V2.2 keeps the light of the last render and reuses it while the scene, camera and size stay the same. The heavier styles change the surfaces too, so switching to one of those, or moving a surface lever, renders again. On two CPU cores a "good" picture takes about 2 to 15 minutes, and a draft usually under 2.

**Plain-language list of things to ask for:** [docs/COMMANDS.md](COMMANDS.md), for V1, V2 and V2.1. **How it works and how to add a style or filter:** [docs/HOW_IT_WORKS.md](HOW_IT_WORKS.md).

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
| `game-assets/` | New: saved projects. Milo, the demo character, lives here |
| `godot/` | New: the small helper that goes into every exported pack |
| `tools/check_factory.py`, `tools/check_godot.py` | New: tests for the factory and for real Godot 4 |
| `tools/check.py` | Self-test: V1, V2 and V2.1 unchanged, commands list complete, everything loads and renders |
| `tools/compare_with_v1.py` | Compares Claymation Basic with the real V1 |

Renders go to `build/` and stay out of git, like the rest of this repo.

No license has been chosen, so normal copyright rules apply. Nothing here was made from another artist's picture, but that is not a guarantee of copyright safety; have art reviewed before commercial use.
